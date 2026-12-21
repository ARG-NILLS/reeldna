"""ReelDNA local narrator: generate speech lines with Chatterbox Multilingual, with a quality gate.

Usage:
  python gen_voice.py lines.json out_dir [--ref ref.wav] [--lang es] [--exaggeration 0.5] [--cfg 0.5]
                      [--temperature 0.7] [--seed 7] [--max-tries 6] [--wps 2.8]

lines.json: [{"id": "s1", "text": "...", "say": "optional spoken form", "check": "optional text the transcript must contain"}, ...]
Writes out_dir/<id>.wav and out_dir/report.json.

Quality gate (Chatterbox can keep generating invented speech after the text):
  1. Expected duration = words / wps + 0.6 s. A take longer than 1.5x expected is rejected and
     regenerated with the next seed (up to --max-tries).
  2. Trailing and leading silence is trimmed (energy gate, -45 dBFS), keeping 120 ms of tail.
  3. Transcript gate: Whisper large-v3 (language-specific) transcribes the take; word coverage of the
     on-screen text must be >= --min-coverage (0.95), and any invented words after the last matched word
     are cut. Failing takes are regenerated with the next seed.
"""
import argparse, difflib, json, os, re, subprocess, tempfile, time, unicodedata
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "skills/reeldna/scripts"))
from timeline import wav_metadata

import torch
import torchaudio as ta
from chatterbox.mtl_tts import ChatterboxMultilingualTTS

SPOKEN = {
    "es": {"ADN": "a de ene", "IA": "i a", "MP4": "eme pe cuatro", "JSON": "yeison", "reels": "rils", "reel": "ril"},
    "en": {"DNA": "D. N. A.", "AI": "A. I.", "MP4": "M. P. four", "JSON": "jason"},
}

def spoken(text, lang):
    for k, v in SPOKEN.get(lang, {}).items():
        text = re.sub(rf"\b{k}\b", v, text)
    return text

def trim(wav, sr, thresh_db=-45.0, tail_s=0.12, win_s=0.02):
    x = wav[0]
    win = max(1, int(sr * win_s))
    n = x.shape[0] // win
    if n == 0:
        return wav
    frames = x[: n * win].reshape(n, win)
    rms = frames.pow(2).mean(dim=1).sqrt().clamp_min(1e-9)
    db = 20 * torch.log10(rms)
    idx = (db > thresh_db).nonzero().flatten()
    if idx.numel() == 0:
        return wav
    start = max(0, int(idx[0]) * win - int(0.03 * sr))
    end = min(x.shape[0], (int(idx[-1]) + 1) * win + int(tail_s * sr))
    return wav[:, start:end]

def norm_words(t):
    t = unicodedata.normalize("NFKD", t.lower())
    t = "".join(c for c in t if not unicodedata.combining(c))
    return re.findall(r"[a-z0-9]+", t)

def transcribe(path, lang):
    """Word timestamps via HyperFrames' Whisper large-v3 (multilingual). Returns [(word, start, end)]."""
    d = tempfile.mkdtemp(prefix="rdq")
    tmp = os.path.join(d, "a.wav")
    import shutil; shutil.copy(path, tmp)
    subprocess.run(f'npx hyperframes transcribe a.wav -e whisper -m large-v3 -l {lang} --json',
                   cwd=d, shell=True, capture_output=True, timeout=600)
    j = json.load(open(os.path.join(d, "transcript.json"), encoding="utf-8"))
    w = j if isinstance(j, list) else (j.get("words") or j.get("segments") or [])
    return [(x["text"], float(x["start"]), float(x["end"])) for x in w]

def transcript_gate(path, target_text, lang, sr, wav):
    """Match transcript to the on-screen text; cut invented tails; return (wav, coverage, heard)."""
    words = transcribe(path, lang)
    heard = " ".join(w for w, _, _ in words)
    tgt = norm_words(target_text)
    got = []  # (token, start, end): tokens glued in one Whisper word get proportional sub-spans
    for w, st, en in words:
        toks = norm_words(w)
        total = sum(len(t) for t in toks) or 1
        pos = st
        for tok in toks:
            span = (en - st) * len(tok) / total
            got.append((tok, pos, pos + span))
            pos += span
    def canon(tok):  # fuzzy: "dnaa" -> "dna", "instalalo" ~ "instalalo"
        best = max(tgt, key=lambda t: difflib.SequenceMatcher(a=t, b=tok).ratio(), default=tok)
        return best if difflib.SequenceMatcher(a=best, b=tok).ratio() >= 0.75 else tok
    got = [(canon(t), st, en) for t, st, en in got]
    sm = difflib.SequenceMatcher(a=tgt, b=[g[0] for g in got], autojunk=False)
    matched = sum(b.size for b in sm.get_matching_blocks())
    coverage = matched / max(1, len(tgt))
    blocks = [b for b in sm.get_matching_blocks() if b.size]
    last_b = blocks[-1].b + blocks[-1].size - 1 if blocks else -1
    text_done = bool(blocks) and blocks[-1].a + blocks[-1].size == len(tgt)  # last target word was heard
    if text_done and last_b < len(got) - 1:  # extra words after the complete text -> cut them
        cut = int((got[last_b][2] + 0.15) * sr)
        wav = wav[:, :cut]
    return wav, round(coverage, 3), heard

ap = argparse.ArgumentParser()
ap.add_argument("lines")
ap.add_argument("out")
ap.add_argument("--ref", default=None)
ap.add_argument("--lang", default="es")
ap.add_argument("--exaggeration", type=float, default=0.5)
ap.add_argument("--cfg", type=float, default=0.5)
ap.add_argument("--temperature", type=float, default=0.7)
ap.add_argument("--seed", type=int, default=7)
ap.add_argument("--max-tries", type=int, default=6)
ap.add_argument("--wps", type=float, default=2.8)
ap.add_argument("--min-coverage", type=float, default=0.95)
ap.add_argument("--merge", action="store_true", help="update an existing report.json instead of replacing it")
ap.add_argument("--no-transcript", action="store_true")
ap.add_argument("--permission", choices=("own", "authorized", "pending"), default="pending")
a = ap.parse_args()

os.makedirs(a.out, exist_ok=True)
device = "cuda" if torch.cuda.is_available() else "cpu"
t0 = time.time()
model = ChatterboxMultilingualTTS.from_pretrained(device=device)
load_s = time.time() - t0

lines = json.load(open(a.lines, encoding="utf-8"))
report = {"device": device, "gpu": torch.cuda.get_device_name(0) if device == "cuda" else None,
          "model_load_s": round(load_s, 1), "sample_rate": model.sr,
          "settings": {"lang": a.lang, "ref": os.path.basename(a.ref) if a.ref else None,
                       "exaggeration": a.exaggeration, "cfg_weight": a.cfg, "temperature": a.temperature,
                       "seed": a.seed, "max_tries": a.max_tries, "wps": a.wps},
          "lines": []}
for ln in lines:
    say = ln.get("say") or spoken(ln["text"], a.lang)
    words = len(ln["text"].split())
    expected = words / a.wps + 0.6
    best, tries = None, []
    for k in range(a.max_tries):
        seed = a.seed + k
        torch.manual_seed(seed)
        t1 = time.time()
        kw = dict(language_id=a.lang, exaggeration=a.exaggeration, cfg_weight=a.cfg, temperature=a.temperature)
        if a.ref:
            kw["audio_prompt_path"] = a.ref
        wav = trim(model.generate(say, **kw), model.sr)
        dur = wav.shape[-1] / model.sr
        cov, heard = None, None
        if not a.no_transcript:  # transcript first: cut invented tails, then judge duration
            tmpw = os.path.join(a.out, f'_{ln["id"]}_take.wav')
            ta.save(tmpw, wav, model.sr)
            wav, cov, heard = transcript_gate(tmpw, ln.get("check", ln["text"]), a.lang, model.sr, wav)
            os.remove(tmpw)
            dur = wav.shape[-1] / model.sr
            ok = cov >= a.min_coverage and dur <= max(expected * 1.5, 2.5)
        else:
            ok = dur <= max(expected * 1.5, 2.5)
        tries.append({"seed": seed, "duration_s": round(dur, 2), "accepted": ok, "coverage": cov, "heard": heard,
                      "gen_s": round(time.time() - t1, 1)})
        if best is None or ok or dur < best[1]:
            best = (wav, dur, seed)
            selected = tries[-1]
        if ok:
            break
    # If none passed, keep the shortest take, flagged, without regenerating a different waveform.
    wav, dur, seed = best
    path = os.path.join(a.out, f'{ln["id"]}.wav')
    ta.save(path, wav, model.sr)
    saved = wav_metadata(path)
    dur = saved["duration_s"]
    passed = selected["accepted"] and not a.no_transcript
    if passed:
        actual, sr = ta.load(path)
        verified, cov, heard = transcript_gate(path, ln.get("check", ln["text"]), a.lang, sr, actual)
        passed = cov >= a.min_coverage and verified.shape[-1] == actual.shape[-1] and dur <= max(expected * 1.5, 2.5)
    else:
        cov, heard = selected["coverage"], selected["heard"]
    report["lines"].append({"id": ln["id"], "text": ln["text"], "spoken_as": say, "file": os.path.basename(path),
                            **saved, "expected_s": round(expected, 2), "seed": seed, "lang": a.lang,
                            "permission": a.permission, "passed": passed, "coverage": cov, "heard": heard, "tries": tries,
                            "words_per_s": round(words / dur, 2)})
    print(f'{ln["id"]}: {dur:.2f}s seed {seed} tries {len(tries)} coverage {cov} | heard: {heard}')

rp = os.path.join(a.out, "report.json")
if a.merge and os.path.exists(rp):
    old = json.load(open(rp, encoding="utf-8"))
    new_ids = {x["id"] for x in report["lines"]}
    report["lines"] = [x for x in old["lines"] if x["id"] not in new_ids] + report["lines"]
    report["lines"].sort(key=lambda x: x["id"])
json.dump(report, open(rp, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
print("model load", round(load_s, 1), "s on", device)
if any(not line.get("passed") for line in report["lines"]):
    sys.exit("Rejected or unverified narration. Inspect report.json before using these files.")
