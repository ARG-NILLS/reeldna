"""Studio theme. An original 30-beat score, effects, dialogue bus and stereo masters."""

import argparse
from pathlib import Path

import numpy as np
import soundfile as sf
from dialogue import SR, N, filter_band, rms_level
from scipy import ndimage as ndi

TAU = 2 * np.pi
BEAT = 0.5


def times(seconds):
    return np.arange(round(seconds * SR)) / SR


def hz(midi):
    return 440 * 2 ** ((midi - 69) / 12)


def envelope(t, attack, decay, release=0.012):
    return np.minimum(t / attack, 1) * np.exp(-t / decay) * np.minimum((t[-1] - t) / release, 1)


def place(bus, start, x, gain, pan=0):
    i = int(start * SR)
    end = min(i + len(x), len(bus))
    if x.ndim == 1:
        x = x[:, None]
    stereo = np.sqrt([1 - pan, 1 + pan])
    bus[i:end] += x[: end - i] * gain * stereo


def motif(midi, duration, bright=False):
    # Two slightly detuned tines and a damped FM sideband for the logo signature.
    t = times(duration)
    a = t * hz(midi) * TAU
    fm = 0.91 * np.sin(a * 2.003) * np.exp(-t * 18)
    bell = 0.51 * np.sin(a + fm) + 0.49 * np.sin(a * 1.003 + fm)
    bell += 0.24 * np.sin(2 * a) * np.exp(-t * 8)
    if bright:
        bell += 0.21 * np.sin(a * 3.008) * np.exp(-t * 12)
    return envelope(t, 0.004, 0.13 if bright else 0.205, 0.045) * bell


def keys(midi, duration):
    t = times(duration)
    a = TAU * hz(midi) * t
    vibrato = 0.04 * np.sin(t * TAU * 4.9)
    rhodes = np.sin(a + vibrato + np.sin(2 * a) * 0.64 * np.exp(-t * 8))
    rhodes += 0.33 * np.sin(a * 0.996) + 0.22 * np.sin(2 * a * 1.003) + 0.10 * np.sin(4.01 * a)
    return rhodes * envelope(t, 0.008, 0.35, 0.073)


def bass(midi, duration, glide=0):
    t = times(duration)
    f = hz(midi)
    a = TAU * f * (t + 0.004 * (1 - np.exp(-80 * t)))
    if glide:
        target = hz(midi + glide)
        a += TAU * (target - f) * np.maximum(t - duration + 0.105, 0) ** 2 / 0.21
    x = np.sin(a) + 0.41 * np.sin(2 * a + 0.13) + 0.22 * np.sin(3 * a + 0.6) * np.exp(-4 * t)
    x += 0.15 * np.sin(5 * a - 0.71) * np.exp(-17 * t)
    return np.tanh(1.45 * x) * envelope(t, 0.004, 0.63, 0.033)


def kick():
    t = times(0.324)
    body = np.sin(TAU * (49 * t + 2.18 * (1 - np.exp(-t * 37)) + 0.40 * (1 - np.exp(-t * 329))))
    body *= envelope(t, 0.00085, 0.086)
    return np.tanh(body * 1.53) + 0.08 * np.sin(t * 3100 * TAU) * envelope(t, 0.0004, 0.003)


def snap(rng):
    t = times(0.216)
    white = rng.normal(size=len(t))
    noise = filter_band(white, "bandpass", (900, 7300), 3)
    snaps = np.sum(
        [
            np.where(t >= d, np.exp(-(t - d) / k), 0)
            for d, k in [(0, 0.005), (0.008, 0.006), (0.014, 0.008), (0.023, 0.021)]
        ],
        axis=0,
    )
    clap = noise * (0.82 * snaps + 0.34 * np.exp(-17 * t))
    skin = np.sin(TAU * (200 * t + 0.17 * (1 - np.exp(-240 * t))))
    return clap + 0.49 * skin * envelope(t, 0.001, 0.032)


def hat(rng, long=False):
    t = times(0.15 if long else 0.076)
    fizz = filter_band(rng.normal(size=len(t)), "bandpass", (7270, 15700), 3)
    return fizz * envelope(t, 0.001, 0.048 if long else 0.012)


def sweep(rng, length):
    t = times(length)
    noise = rng.standard_normal(len(t))
    low = filter_band(noise, "bandpass", (460, 2200), 2)
    high = filter_band(noise, "bandpass", (3200, 9600), 2)
    p = t / length
    return (low * (1 - p) + high * p) * np.sin(np.pi * p) ** 3


def compose():
    rng = np.random.default_rng(913152)
    drums, harmony, foley, lead = [np.zeros((N, 2)) for _ in range(4)]
    # G minor 9, E-flat major 9, B-flat major 9, F6/9, B-flat 6/9.
    chords = [
        (31, [58, 62, 65, 69]),
        (27, [55, 58, 62, 65]),
        (34, [57, 62, 65, 72]),
        (29, [57, 60, 62, 67]),
        (34, [55, 60, 62, 65]),
    ]
    side = np.ones(N)
    for section, (root, chord) in enumerate(chords):
        start = section * 3
        opening = section == 0
        # Six-beat phrases. Beat 6 drops out for the cut.
        kicks = [
            [0, 2, 3.5],
            [0, 1.5, 2.75, 4, 4.75],
            [0, 1.5, 2.5, 4],
            [0, 2, 3.5, 4.75],
            [0, 1.5, 2.75, 4, 5],
        ][section]
        for beat in kicks:
            moment = start + beat * BEAT
            place(drums, moment, kick(), 0.72 if beat % 2 == 0 else 0.55)
            lift = times(0.32)
            n = int(moment * SR)
            side[n : n + len(lift)] *= 1 - 0.70 * np.exp(-lift * 13)
        for j in [1, 3, 5]:
            if opening and j == 1:
                continue
            if section == 4 and j == 5:
                break
            place(drums, start + j * BEAT + 0.008, snap(rng), 0.23 if opening else 0.30, -0.17)
            place(drums, start + j * BEAT + 0.019, snap(rng), 0.14, 0.36)
        for j in range(0 if not opening else 5, 21):
            if j % 2 == 0 or (section in (1, 2, 3) and j in (7, 15, 17, 19)):
                even = j % 4 == 2
                place(
                    drums,
                    start + j * 0.125 + 0.013 * (j % 2),
                    hat(rng, j in (10, 18)),
                    0.12 if even else (0.053 if j % 2 == 0 else 0.039),
                    0.47 * np.sin(j * 1.73),
                )
        bassline = [
            (0, 0.51, 0),
            (1.5, 0.216, 0),
            (2, 0.145, 12),
            (2.75, 0.401, 7),
            (4, 0.33, 0),
            (4.75, 0.269, 12),
        ]
        if opening:
            bassline = [(0, 0.462, 0), (2, 0.38, 0), (3.5, 0.46, 7)]
        if section == 4:
            bassline[-1] = (5, 0.486, 0)
        for j, length, shift in bassline:
            place(
                harmony,
                start + j * BEAT,
                bass(root + shift, length, -7 if shift == 12 and j > 4 else 0),
                0.35 if not opening else 0.24,
            )
        stabs = [
            (0, 0.8, 0.14),
            (1.5, 0.213, 0.073),
            (2.5, 0.42, 0.116),
            (3.75, 0.252, 0.082),
            (4.5, 0.45, 0.102),
        ]
        if opening:
            stabs = [(0, 0.95, 0.184), (3.5, 0.53, 0.13)]
        if section == 4:
            stabs = [(0, 0.96, 0.14), (2.75, 0.6, 0.103), (4, 0.268, 0.06), (5, 0.47, 0.185)]
        for beat, length, level in stabs:
            for k, note in enumerate(chord):
                place(
                    harmony,
                    start + beat * BEAT + 0.009 * k,
                    keys(note, length),
                    level,
                    [0.18, -0.61, 0.69, -0.36][k],
                )
        if section:
            length = [0, 0.435, 0.190, 0.322, 0.514][section]
            energy = [0, 0.177, 0.081, 0.11, 0.118][section]
            sound = sweep(rng, length)
            place(
                foley,
                start - 0.54 * length,
                sound[:: (-1) ** section],
                energy,
                0.18 * (-1) ** section,
            )
            # Subtle pitched edit tick.
            t = times(0.107)
            place(
                foley,
                start,
                np.sin(TAU * (527 * t + 4 * (1 - np.exp(-120 * t)))) * envelope(t, 0.001, 0.019),
                0.18,
            )
    # Three-note call, descending reply and final resolution.
    for start, melody in [
        (0.018, [74, 77]),
        (2.37, [74, 77, 81, 79]),
        (5.48, [74, 70, 67]),
        (8.49, [77, 81, 82]),
        (11.39, [72, 74, 77, 79]),
        (14.26, [74, 77, 82]),
    ]:
        for j, midi in enumerate(melody):
            moment = start + j * (0.134 if start < 12 else 0.139)
            place(
                lead, moment, motif(midi, 0.51, True), 0.194 if j == 0 else 0.143, 0.25 * (-1) ** j
            )
    # Syncopated soft percussion subtly marks the three demonstrations.
    for j, s in enumerate([6.54, 7.32, 8.18]):
        t = times(0.079)
        place(
            foley,
            s,
            np.sin(TAU * (485 * t + 2.4 * (1 - np.exp(-142 * t)))) * envelope(t, 0.001, 0.018),
            0.162,
            [-0.56, 0, 0.56][j],
        )
    for d, level in [(0.1875, 0.27), (0.375, 0.14), (0.5625, 0.077)]:
        i = int(d * SR)
        foley[i:] += lead[:-i, ::-1] * level
    music = 0.53 * drums + 0.50 * harmony * side[:, None] + 0.52 * lead + 0.48 * foley
    music *= np.minimum(1, np.arange(N)[::-1] / (SR * 0.085))[:, None]
    return music


def mixdown(voice, music):
    # Keep consonants centered. Early reflections stay inside their 3s beat.
    room = np.zeros_like(music)
    for delay, gain, pan in [
        (0.017, 0.047, -0.68),
        (0.029, 0.049, 0.67),
        (0.044, 0.025, -0.75),
        (0.067, 0.019, 0.7),
        (0.101, 0.011, -0.32),
    ]:
        n = int(delay * SR)
        room[n:] += (voice[:-n] * gain)[:, None] * np.sqrt([1 - pan, 1 + pan])
    room[: SR * 3] *= 0.38
    dry = np.tanh(1.29 * voice) / 1.14
    attack = np.clip(rms_level(dry.reshape(5, 3 * SR), 66) * 14, 0, 1)
    duck = ndi.uniform_filter1d(attack, int(SR * 0.100), axis=1).ravel()
    bed = music * (0.90 - 0.31 * duck[:, None])
    # Soft knee, leave headroom for downstream AAC.
    return 0.795 * np.tanh(1.36 * (bed + dry[:, None] + room))


def render(root):
    music = compose()
    sf.write(root / "music.wav", music, SR, subtype="PCM_24")
    results = []
    for version in ("A", "B"):
        voice, sr = sf.read(root / f"{version}-voice.wav")
        if sr != SR or voice.shape != (N,):
            raise ValueError("Expected 15 seconds of mono 48k dialogue")
        result = mixdown(voice, music)
        results.append(result)
    if not np.array_equal(results[0][3 * SR :], results[1][3 * SR :]):
        raise ValueError("Unexpected change to the shared answer")
    for version, result in zip(("A", "B"), results):
        sf.write(root / f"{version}.wav", result, SR, subtype="PCM_24")
    print("Stereo masters rendered")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    render(parser.parse_args().root)
