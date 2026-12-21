"""ReelDNA narrator, 'pro' selection: many takes per line, ranked by speech quality, verified by transcript.

Usage: python gen_voice_pro.py lines.json out_dir --lang es|en [--exaggeration .. --cfg .. --temperature ..] [--takes 8] [--verify-top 4]

lines.json: [{"id": "v1", "text": "on-screen/script text", "say": ["spoken variant", ...], "check": "words the transcript must contain"}]

Per line:
  1. Generate --takes takes (seed k, spoken variants rotated), trim silence.
  2. Score each with torchaudio SQUIM_OBJECTIVE (reference-free PESQ estimate + SI-SDR): higher = cleaner, fewer artifacts.
  3. Transcribe the best --verify-top takes (Whisper large-v3, per language). A take passes only if every 'check' word
     is heard in order (fuzzy >= 0.75) and nothing extra is heard inside the line; invented words after the line are cut.
  4. Keep the best-scoring passing take. Report every take's scores and transcript.
"""
import argparse, difflib, json, os, re, shutil, subprocess, tempfile, time, unicodedata
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "skills/reeldna/scripts"))
from timeline import wav_metadata

import librosa, torch, torchaudio as ta
from chatterbox.mtl_tts import ChatterboxMultilingualTTS

ap = argparse.ArgumentParser()
ap.add_argument("lines"); ap.add_argument("out")
ap.add_argument("--lang", required=True)
ap.add_argument("--exaggeration", type=float, default=0.5)
ap.add_argument("--cfg", type=float, default=0.5)
ap.add_argument("--temperature", type=float, default=0.7)
ap.add_argument("--takes", type=int, default=8)
ap.add_argument("--verify-top", type=int, default=4)
ap.add_argument("--permission", choices=("own", "authorized", "pending"), default="pending")
a = ap.parse_args()
os.makedirs(a.out, exist_ok=True)

def trim(wav, sr, thresh_db=-45.0, tail_s=0.14, win_s=0.02):
    x = wav[0]; win = max(1, int(sr * win_s)); n = x.shape[0] // win
    if n == 0: return wav
    db = 20 * torch.log10(x[: n * win].reshape(n, win).pow(2).mean(1).sqrt().clamp_min(1e-9))
    idx = (db > thresh_db).nonzero().flatten()
    if idx.numel() == 0: return wav
    return wav[:, max(0, int(idx[0]) * win - int(0.03 * sr)): min(x.shape[0], (int(idx[-1]) + 1) * win + int(tail_s * sr))]

def norm_words(t):
    t = unicodedata.normalize("NFKD", t.lower())
    t = "".join(c for c in t if not unicodedata.combining(c))
    return re.findall(r"[a-z0-9]+", t)

def transcribe(path):
    d = tempfile.mkdtemp(prefix="rdp"); shutil.copy(path, os.path.join(d, "a.wav"))
    subprocess.run(f"npx hyperframes transcribe a.wav -e whisper -m large-v3 -l {a.lang} --json", cwd=d, shell=True,
                   capture_output=True, timeout=600)
    j = json.load(open(os.path.join(d, "transcript.json"), encoding="utf-8"))
    w = j if isinstance(j, list) else (j.get("words") or j.get("segments") or [])
    got = []
    for x in w:
        toks = norm_words(x["text"]); total = sum(len(t) for t in toks) or 1; pos = float(x["start"])
        for t in toks:
            span = (float(x["end"]) - float(x["start"])) * len(t) / total
            got.append((t, pos, pos + span)); pos += span
    return got, " ".join(x["text"] for x in w)

def verify(path, check, sr, wav):
    tgt = norm_words(check)
    got, heard = transcribe(path)
    def canon(tok):
        best = max(tgt, key=lambda t: difflib.SequenceMatcher(a=t, b=tok).ratio(), default=tok)
        return best if difflib.SequenceMatcher(a=best, b=tok).ratio() >= 0.75 else tok
    got = [(canon(t), s, e) for t, s, e in got]
    sm = difflib.SequenceMatcher(a=tgt, b=[g[0] for g in got], autojunk=False)
    blocks = [b for b in sm.get_matching_blocks() if b.size]
    matched = sum(b.size for b in blocks)
    if not blocks or matched < len(tgt):
        return None, heard, "missing words"
    first_b, last_b = blocks[0].b, blocks[-1].b + blocks[-1].size - 1
    inside = last_b - first_b + 1
    if first_b != 0 or inside > len(tgt):  # something extra spoken inside the line
        return None, heard, "extra words inside"
    if last_b < len(got) - 1:  # invented tail after the line -> cut
        wav = wav[:, : int((got[last_b][2] + 0.16) * sr)]
    return wav, heard, "ok"

dev = "cuda"
model = ChatterboxMultilingualTTS.from_pretrained(device=dev)
squim = ta.pipelines.SQUIM_OBJECTIVE.get_model().to(dev).eval()

def quality(wav, sr):
    y = librosa.resample(wav[0].cpu().numpy(), orig_sr=sr, target_sr=16000)
    with torch.no_grad():
        stoi, pesq, sisdr = squim(torch.from_numpy(y).unsqueeze(0).to(dev))
    return float(pesq), float(stoi), float(sisdr)

lines = json.load(open(a.lines, encoding="utf-8"))
report = {"lang": a.lang, "settings": vars(a), "lines": []}
for ln in lines:
    variants = ln.get("say") or [ln["text"]]
    takes = []
    for k in range(a.takes):
        say = variants[k % len(variants)]
        torch.manual_seed(1000 + k)
        wav = trim(model.generate(say, language_id=a.lang, exaggeration=a.exaggeration, cfg_weight=a.cfg,
                                  temperature=a.temperature), model.sr)
        pesq, stoi, sisdr = quality(wav, model.sr)
        takes.append({"k": k, "say": say, "wav": wav, "pesq": round(pesq, 3), "stoi": round(stoi, 3), "sisdr": round(sisdr, 1),
                      "score": round(pesq + sisdr / 30.0, 3), "dur": round(wav.shape[-1] / model.sr, 2)})
    takes.sort(key=lambda t: -t["score"])
    chosen = None
    for t in takes[: a.verify_top]:
        tmp = os.path.join(a.out, f'_{ln["id"]}_{t["k"]}.wav'); ta.save(tmp, t["wav"], model.sr)
        wav2, heard, why = verify(tmp, ln.get("check", ln["text"]), model.sr, t["wav"])
        os.remove(tmp)
        t["heard"], t["verdict"] = heard, why
        if wav2 is not None:
            t["wav"] = wav2; t["dur"] = round(wav2.shape[-1] / model.sr, 2); chosen = t; break
    if chosen is None:
        chosen = takes[0]; chosen["verdict"] = "FAILED: no take passed; best-scoring kept"
    path = os.path.join(a.out, f'{ln["id"]}.wav'); ta.save(path, chosen["wav"], model.sr)
    saved = wav_metadata(path)
    if chosen["verdict"] == "ok":
        actual, sr = ta.load(path)
        verified, heard, why = verify(path, ln.get("check", ln["text"]), sr, actual)
        if verified is None or verified.shape[-1] != actual.shape[-1]:
            chosen["verdict"] = "FAILED: saved audio did not pass verification"
        chosen["heard"] = heard
    report["lines"].append({"id": ln["id"], "text": ln["text"], "file": os.path.basename(path), **saved,
                            "lang": a.lang, "permission": a.permission, "passed": chosen["verdict"] == "ok",
                            "chosen": {k: v for k, v in chosen.items() if k != "wav"},
                            "takes": [{k: v for k, v in t.items() if k != "wav"} for t in takes]})
    print(f'{ln["id"]}: {chosen["verdict"]} | PESQ {chosen["pesq"]} SI-SDR {chosen["sisdr"]} | {chosen["dur"]}s | say: {chosen["say"]} | heard: {chosen.get("heard")}', flush=True)
json.dump(report, open(os.path.join(a.out, "report.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
if any(not line["passed"] for line in report["lines"]):
    sys.exit("Rejected narration. Inspect report.json before using these files.")
