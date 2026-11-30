"""Local background music with MusicGen (transformers). Weights: CC-BY-NC 4.0 (non-commercial).

Usage: python gen_music.py out.wav --seconds 16 --model facebook/musicgen-medium --prompt "..." [--seed 1] [--takes 3]
Writes out.wav (and out_take{n}.wav when --takes > 1) at the model's sample rate.
"""
import argparse, time
import numpy as np, torch, soundfile as sf
from transformers import AutoProcessor, MusicgenForConditionalGeneration

ap = argparse.ArgumentParser()
ap.add_argument("out")
ap.add_argument("--seconds", type=float, default=16)
ap.add_argument("--model", default="facebook/musicgen-medium")
ap.add_argument("--prompt", default="minimal fast-paced editorial electronic, crisp percussive clicks, deep pulsing bass, bright plucked synth arpeggio, 120 bpm, modern, clean, confident, no vocals")
ap.add_argument("--seed", type=int, default=1)
ap.add_argument("--takes", type=int, default=1)
ap.add_argument("--guidance", type=float, default=3.5)
a = ap.parse_args()

dev = "cuda" if torch.cuda.is_available() else "cpu"
t0 = time.time()
proc = AutoProcessor.from_pretrained(a.model)
model = MusicgenForConditionalGeneration.from_pretrained(a.model, torch_dtype=torch.float16 if dev == "cuda" else torch.float32).to(dev)
print("load", round(time.time() - t0, 1), "s on", dev)
sr = model.config.audio_encoder.sampling_rate
tokens = int(a.seconds * model.config.audio_encoder.frame_rate)
for k in range(a.takes):
    torch.manual_seed(a.seed + k)
    t1 = time.time()
    inp = proc(text=[a.prompt], padding=True, return_tensors="pt").to(dev)
    out = model.generate(**inp, do_sample=True, guidance_scale=a.guidance, max_new_tokens=tokens)
    wav = out[0, 0].float().cpu().numpy()
    wav = wav / max(1e-6, np.abs(wav).max()) * 0.89
    path = a.out if a.takes == 1 else a.out.replace(".wav", f"_take{k + 1}.wav")
    sf.write(path, wav, sr)
    print(f"take {k + 1}: {len(wav) / sr:.2f}s in {time.time() - t1:.1f}s -> {path}")
