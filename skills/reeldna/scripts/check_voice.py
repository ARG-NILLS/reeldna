"""Validate SRT timing and optionally flag wording to review by ear."""

import argparse
import difflib
import json
import math
import os
from pathlib import Path
import re
import sys
import unicodedata

from direction import write_file
from timeline import require, sha256


STAMP = r"([0-9]{2,}:[0-5][0-9]:[0-5][0-9],[0-9]{3})"


def seconds(stamp):
    h, m, s, ms = map(int, re.split("[:,]", stamp))
    return (h * 3600000 + m * 60000 + s * 1000 + ms) / 1000


def parse_srt(raw, duration=None):
    """Accept plain, sequential SubRip cues. Touching intervals are valid."""
    if duration is not None:
        require(type(duration) in (int, float) and math.isfinite(duration) and duration > 0,
                "duration must be a finite positive number of seconds")
    text = raw.lstrip("\ufeff").replace("\r\n", "\n").replace("\r", "\n").strip()
    require(text, "empty SRT")
    cues = []
    for i, block in enumerate(re.split(r"\n(?:[ \t]*\n)+", text), 1):
        lines = block.splitlines()
        require(len(lines) >= 3 and lines[0].strip() == str(i), f"invalid number or empty cue {i}")
        match = re.fullmatch(STAMP + r"[ \t]+-->[ \t]+" + STAMP, lines[1].strip())
        require(match, f"invalid timestamp in cue {i}")
        start, end = map(seconds, match.groups())
        require(end > start, f"nonpositive length in cue {i}")
        require(not cues or start >= cues[-1]["end"], f"overlap or out-of-order cue {i}")
        require(duration is None or end <= duration, f"cue {i} exceeds duration")
        body = " ".join(lines[2:]).strip()
        require(body and "-->" not in body, f"empty cue or missing separator at cue {i}")
        cues.append(dict(index=i, start=start, end=end, text=body))
    return cues


SMALL = {
    "es": ("cero uno dos tres cuatro cinco seis siete ocho nueve diez once doce trece catorce "
           "quince dieciséis diecisiete dieciocho diecinueve veinte veintiuno veintidós "
           "veintitrés veinticuatro veinticinco veintiséis veintisiete veintiocho veintinueve").split(),
    "en": ("zero one two three four five six seven eight nine ten eleven twelve thirteen "
           "fourteen fifteen sixteen seventeen eighteen nineteen").split(),
}
TENS = {
    "es": "veinte treinta cuarenta cincuenta sesenta setenta ochenta noventa".split(),
    "en": "twenty thirty forty fifty sixty seventy eighty ninety".split(),
}


def cardinal(token, lang):
    """Expand small counts, keeping decimals and leading zeroes distinct."""
    if not re.fullmatch(r"0|[1-9][0-9]?|[1-9][0-9]?,?000", token):
        return [token]
    number = int(token.replace(",", ""))
    if number >= 1000:
        if number == 1000 and lang == "es":
            return ["mil"]
        return cardinal(str(number // 1000), lang) + ["mil" if lang == "es" else "thousand"]
    if number < len(SMALL[lang]):
        return [SMALL[lang][number]]
    tens, units = divmod(number, 10)
    result = [TENS[lang][tens - 2]]
    if units:
        if lang == "es":
            result.append("y")
        result.append(SMALL[lang][units])
    return result


def tokens(text, lang):
    folded = unicodedata.normalize("NFC", text.casefold()).replace("−", "-")
    parts = re.findall(r"[+-](?=\d)|\d+(?:[.,]\d+)+|\w+|[%$€£]", folded)
    return [word for part in parts for word in cardinal(part, lang)]


def compare(cues, transcript, lang):
    """Locate lexical differences by SRT cue, without guessing phoneme times."""
    expected, origins = [], []
    for cue in cues:
        words = tokens(cue["text"], lang)
        expected.extend(words)
        origins.extend([cue] * len(words))
    require(expected, "no words in captions")
    require(isinstance(transcript, str) and transcript.strip(), "missing transcript text")
    actual = tokens(transcript, lang)
    require(actual, "no words in transcript")
    flags = []
    for op, left, right, a, b in difflib.SequenceMatcher(None, expected, actual, autojunk=False).get_opcodes():
        if op == "equal":
            continue
        cue = origins[min(left, len(origins) - 1)]
        flags.append(dict(cue=cue["index"], from_srt=cue["start"], type=op,
                          expected=" ".join(expected[left:right]), heard=" ".join(actual[a:b])))
    return flags


def read_transcript(path):
    text = path.read_text(encoding="utf-8-sig")
    if path.suffix.lower() != ".json":
        return text, None
    data = json.loads(text)
    require(isinstance(data, dict), "expected an object containing transcript or text")
    return data.get("transcript", data.get("text")), data.get("duration")


def transcribe(audio, model_dir, lang):
    """Use local CTranslate2 weights and decoded PCM. Never resolve a model ID."""
    require(audio.suffix.lower() == ".wav" and audio.is_file(), "expected a local WAV")
    require(model_dir.is_dir() and all((model_dir / part).is_file()
            for part in ("model.bin", "config.json", "tokenizer.json")),
            "expected a local model directory with model.bin, config.json and tokenizer.json")
    for key in ("HF_HUB_OFFLINE", "TRANSFORMERS_OFFLINE", "HF_HUB_DISABLE_TELEMETRY", "DO_NOT_TRACK"):
        os.environ[key] = "1"
    try:
        import soundfile as sf
        from scipy.signal import resample_poly
        from faster_whisper import WhisperModel
    except ImportError as exc:
        raise ValueError("local recognition requires faster-whisper, SoundFile and SciPy") from exc
    pcm, rate = sf.read(str(audio), dtype="float32", always_2d=True)
    require(len(pcm) and rate > 0, "empty audio")
    mono = pcm.mean(axis=1)
    if rate != 16000:
        mono = resample_poly(mono, 16000, rate).astype("float32")
    model = WhisperModel(str(model_dir.resolve()), device="cpu", compute_type="int8",
                         cpu_threads=4, num_workers=1, local_files_only=True)
    segments, _ = model.transcribe(mono, language=lang, task="transcribe", temperature=0.0,
                                   beam_size=5, condition_on_previous_text=False, vad_filter=False)
    return " ".join(segment.text.strip() for segment in segments), len(pcm) / rate


def check(captions, *, duration=None, lang="es", transcript=None, audio=None, model_dir=None, out=None):
    require(lang in SMALL, "expected es or en")
    require((audio is None) == (model_dir is None), "supply --audio and --model-dir together")
    require(not (audio and transcript), "choose either --audio or --transcript")
    for path in (captions, transcript, audio, model_dir, out):
        if path:
            require(not str(path).replace("\\", "/").startswith("//"), "local files only")
    if out:
        inputs = [p.resolve() for p in (captions, transcript, audio) if p]
        require(out.resolve() not in inputs, "report would overwrite an input")
        if model_dir:
            require(not out.resolve().is_relative_to(model_dir.resolve()), "report inside model directory")
    raw = captions.read_text(encoding="utf-8-sig")
    cues = parse_srt(raw, duration)
    report = dict(schema_version=1, lang=lang, status="timing_checked", srt_cues=len(cues),
                  captions_sha256=sha256(captions), duration_s=duration, last_end_s=cues[-1]["end"],
                  source="captions_only", flags=[])
    if transcript or audio:
        if transcript:
            observed, limit = read_transcript(transcript)
            report.update(source="transcript", transcript_sha256=sha256(transcript))
        else:
            observed, limit = transcribe(audio, model_dir, lang)
            report.update(source="faster-whisper", audio_sha256=sha256(audio))
        if limit is not None:
            parse_srt(raw, limit)
            report["source_duration_s"] = limit
        flags = compare(cues, observed, lang)
        report.update(status="review" if flags else "matched", flags=flags)
    if out:
        write_file(out, report)
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("captions", type=Path)
    parser.add_argument("--duration", type=float, help="upper bound in seconds")
    parser.add_argument("--lang", choices=("es", "en"), default="es")
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--transcript", type=Path, help="UTF-8 text or JSON")
    group.add_argument("--audio", type=Path, help="local WAV for optional offline recognition")
    parser.add_argument("--model-dir", type=Path, help="existing faster-whisper model directory")
    parser.add_argument("--out", type=Path, help="write a JSON report instead of stdout")
    args = parser.parse_args()
    report = check(**vars(args))
    if not args.out:
        print(json.dumps(report, indent=2, allow_nan=False))


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, RuntimeError, OverflowError) as error:
        sys.exit(f"ReelDNA voice check failed: {error}")
