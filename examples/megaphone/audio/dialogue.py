"""Build the dry dialogue and speech envelope used by the animated character."""

import argparse
import json
from pathlib import Path

import numpy as np
import soundfile as sf
from scipy import ndimage as ndi
from scipy import signal

SR = 48000
DURATION = 15
N = SR * DURATION


def filter_band(x, kind, f, order=2):
    sos = signal.butter(order, f, btype=kind, output="sos", fs=SR)
    return signal.sosfilt(sos, x)


def rms_level(x, ms=25):
    return np.sqrt(np.maximum(0, ndi.uniform_filter1d(x * x, size=round(SR * ms / 1000))))


def shape_take(path, question):
    x, sr = sf.read(path)
    if x.ndim != 1 or sr != 24000:
        raise ValueError(f"Expected mono Kokoro output at 24 kHz. Check {path}")
    x = signal.resample_poly(x, 2, 1)
    # Increase inflection gently on the final stressed vowel in each opening.
    t = np.arange(len(x)) / SR
    d = t[-1] - t
    if question:
        speed = 0.973 + 0.045 * np.sin(t * 5) + 0.159 * np.exp(-(((d - 0.125) / 0.13) ** 2))
    else:
        speed = 0.951 + 0.027 * np.sin(t * 7.2) + 0.051 * np.exp(-(((d - 0.72) / 0.13) ** 2))
    stretch = np.cumsum(1 / speed)
    x = np.interp(np.arange(int(stretch[-1])), stretch, x)
    x *= np.minimum(1, np.arange(len(x)) / 144) * np.minimum(1, np.arange(len(x))[::-1] / 720)
    x = filter_band(x, "highpass", 75 if question else 98, 3)
    x += 0.135 * filter_band(x, "bandpass", (1900, 4100))
    x += 0.097 * filter_band(x, "bandpass", (170, 345))
    hiss = filter_band(x, "highpass", 6100)
    x -= hiss * np.clip((rms_level(hiss, 10) - 0.012) * 13, 0, 0.47)
    envelope = rms_level(x, 36)
    gain = np.clip((0.069 / (envelope + 0.002)) ** 0.53, 0.55, 2.1)
    x *= ndi.uniform_filter1d(gain, 960)
    active = rms_level(x) > 0.012
    return x * (0.141 / np.sqrt(np.mean(x[active] ** 2)))


def build(root, variant):
    track = np.zeros(N)
    marks = []
    for i, key in enumerate([variant, "reply", "proof", "benefit", "close"]):
        lead = [0.234, 0.093, 0.078, 0.135, 0.090][i]
        start = int((3 * i + lead) * SR)
        take = shape_take(root / f"take-{key}.wav", i == 0)
        if start + len(take) > SR * 3 * (i + 1) - 4800:
            raise ValueError(f"Reduce duration of {key}.")
        track[start : start + len(take)] = take
        marks.append(
            {
                "beat": key,
                "start_sample": start,
                "end_sample": start + len(take),
                "speaker": "question" if i == 0 else "host",
            }
        )
    # Estimate jaw opening from lower speech bands, with a one-frame anticipatory movement.
    low = filter_band(track, "bandpass", (105, 1220))
    jaw = np.sqrt(np.mean(low.reshape(450, 1600) ** 2, axis=1))
    jaw = np.clip((jaw - 0.009) / 0.146, 0, 1) ** 0.77
    jaw = np.convolve(jaw, [0.24, 0.68, 0.08], "same")
    (root / f"{variant}-mouth.json").write_text(json.dumps(jaw.round(4).tolist()))
    (root / f"{variant}-cues.json").write_text(json.dumps(marks, indent=2))
    sf.write(root / f"{variant}-voice.wav", track, SR, subtype="PCM_24")
    print(
        variant, [tuple(round(m[k] / SR, 3) for k in ["start_sample", "end_sample"]) for m in marks]
    )
    return track


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    root = parser.parse_args().root
    for variant in ("A", "B"):
        build(root, variant)
