"""PULSO • a self-contained motion poster. Typefaces from the repo's OFL collection."""
import argparse
import json
import subprocess
import tempfile
import wave
from functools import lru_cache
from pathlib import Path

import cv2 as cv
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import signal

ROOT = Path(__file__).resolve().parents[3]
FONTS = ROOT / "demo/film/assets/fonts"
BLACK, RED, PAPER = (14, 13, 13), (255, 73, 32), (247, 243, 231)
W, H, FPS, SR = 1080, 1920, 30, 48000
TAU = np.pi * 2
cv.setNumThreads(2)
BRIEF = json.loads(Path(__file__).with_name("brief.json").read_text(encoding="utf8"))
STARTS = [shot["start_frame"] for shot in BRIEF["shots"]]
GRAIN = np.random.default_rng(9347).normal(0, 1.9, (H, W)).astype(np.float32)
PRINT_PLATE = cv.merge([GRAIN]*3)


def ease(x):
    return 1 - (1 - min(1, max(0, x))) ** 4


@lru_cache(None)
def mask(s, w, h, mono):
    size = 70 if mono else 360
    face = "GeistMono-Regular" if mono else "BricolageGrotesque-Bold"
    font = ImageFont.truetype(str(FONTS / (face + ".ttf")), size)
    plate = Image.new("L", (size * len(s) + 150, 2 * size))
    pen = ImageDraw.Draw(plate)
    x = 40
    for letter in s:
        pen.text((x, size * .2), letter, 255, font, stroke_width=1 if mono else 5)
        x += font.getlength(letter) + (1 if mono else -11)
    plate = np.array(plate.crop(plate.getbbox()))
    return cv.resize(plate, (w, h), interpolation=cv.INTER_AREA)


def type_at(canvas, s, x, y, w, h, color, mono=False, reveal=1):
    # A window anchored to the baseline lets the letters slide through the crop.
    visible = int(h * ease(reveal))
    if visible <= 0:
        return
    assert 100 <= x and x + w <= 903 and 252 <= y and y + h <= 1505, (s, x, y, w, h)
    sub = canvas[y + h - visible:y + h, x:x + w]
    a = mask(s, w, h, mono)[:visible, :, None].astype(np.float32) / 255
    sub[:] = sub * (1 - a) + a * np.asarray(color, np.float32)


def logomark(frame, x, y, color, t):
    for i in range(7):
        amp = int((.3 + .7 * np.sin(2.5 * i + t * TAU) ** 2) * 25)
        cv.rectangle(frame, (x + i * 10, y - amp), (x + i * 10 + 5, y + amp), color, -1)


def sculpture(canvas, t, cx, cy, size, variant, accent, kick):
    # Each ring lies in the plane spanned by R and Z around the central axis.
    # Warp a torus as the oscillator advances, rotate the lens, then project.
    n, m = 174, 110
    u = np.arange(n)[:, None] * (TAU / n)
    v = np.arange(m) * (TAU / m)
    a = [3, 2, 5, 4, 3][variant]
    spin = t * 1.8
    scale = .36 + .085 * np.sin(a*u + spin) + .044 * np.cos(9*u - 4*t) + .09*kick
    radius = .73 + scale * np.cos(v) + .11 * np.sin(a*u-spin)
    x, y = np.cos(u) * radius, np.sin(u) * radius
    z = scale * np.sin(v) + .26 * np.cos(a*u + spin)
    tilt = [.81, 1.36, 1.23, .45, .74][variant] + .34 * np.sin(2.2*t)
    angle = [-.58, -.5, .35, -.18, -.36][variant] + .24 * np.sin(2.8*t)
    ct, st, ca, sa = np.cos(tilt), np.sin(tilt), np.cos(angle), np.sin(angle)
    y, z = ct*y + st*z, ct*z - st*y
    zoom = size / (1 - z * .18)
    xy = np.stack((cx + zoom * (x*ca-y*sa), cy + zoom * (x*sa+y*ca)), -1)
    if variant in (0, 4):
        # Preserve clearance for the logotype, question and ticket strip.
        ymin, ymax = ((548, 1200) if variant == 0 else (702, 1328))
        lo, hi = xy[:, :, 1].min(), xy[:, :, 1].max()
        scale_y = min(1., (ymax - ymin) / (hi-lo))
        xy[:, :, 1] = (xy[:, :, 1] - (lo+hi)*.5)*scale_y + (ymin+ymax)*.5
    points = np.rint(xy * 16).astype(np.int32)
    depth = z.mean(axis=1)
    light = np.cos(4*u[:, 0] + t*3.2) * .5 + .5
    intensity = np.clip(.72 + depth*.25 + .2 * light, .32, 1.)
    colors = np.asarray(accent) * intensity[:, None]
    if accent == RED:
        colors += np.maximum(0., light[:, None]**13) * [0, 94, 44]
    colors = np.minimum(255, colors).astype(int).tolist()
    ground = canvas[0, 0].tolist()
    for i in depth.argsort():
        cv.fillPoly(canvas, [points[i]], ground, cv.LINE_AA, 4)
        cv.polylines(canvas, [points[i]], True, colors[i], 3, cv.LINE_AA, 4)


def ribbon(c, t, kick):
    # One continuous bank of oscillators follows the same clock as the bass.
    x = np.arange(-10, W+12, 4)
    for j in range(55):
        s = j/55
        y = 1200 + 385*(s-.5) + (158+52*kick)*np.cos(x*.006 - 3*t + s*5)
        y += 52*np.cos(x*.012 + t*4 + s*8)
        pts = np.column_stack((x, y)).astype(np.int32)
        cv.polylines(c, [pts], False, BLACK, 3, cv.LINE_AA)


def frame(i, opening="A"):
    t = i / FPS
    shot = max(j for j, f in enumerate(STARTS) if i >= f)
    local = (i - STARTS[shot]) / FPS
    kick = np.exp(-12 * (t % .5))
    bg, ink, art = [(BLACK, PAPER, RED), (RED, BLACK, BLACK), (PAPER, BLACK, RED),
                    (BLACK, PAPER, RED), (BLACK, PAPER, RED)][shot]
    c = np.full((H, W, 3), bg, np.uint8)
    size = [375, 610, 238, 806, 336][shot]
    cy = [835, 1140, 1170, 935, 991][shot]
    size *= 1 + .08*kick + .11*(1-ease(local*1.7)) + .055*np.sin(t*3)
    if shot == 1:
        ribbon(c, t, kick)
    elif shot == 2:
        sculpture(c, t, 265, 1161, size, shot, art, kick)
        sculpture(c, -t, 771, 1161, size, shot, BLACK, kick)
    else:
        if shot == 3:
            size *= .8 + .55 * local
        sculpture(c, t, 507, cy, size, shot, art, kick)
    if shot in (1, 2):
        c[:789] = bg
    elif shot == 3:
        c[:335] = bg
        c[716:1194] = (c[716:1194] * .4 + np.array(bg) * .6).astype(np.uint8)

    # Registration marks and 24-beat index, printed as marginalia.
    for x in (59, 975):
        for y in (195, 1578):
            cv.line(c, (x-11, y), (x+11, y), ink, 2)
            cv.line(c, (x, y-11), (x, y+11), ink, 2)
    for j in range(24):
        x = 105 + j*33
        cv.rectangle(c, (x, 1577 - (12 if j % 4 == 0 else 0)), (x+22, 1581),
                     ink if j <= t*2 else tuple(int(.28*b + .72*g) for b, g in zip(ink, bg)), -1)
    logomark(c, 109, 281, ink, t)
    type_at(c, "PULSO" if shot != 4 else "120 BPM", 197, 260, 145, 42, ink)
    type_at(c, "BUENOS AIRES", 633, 267, 268, 27, ink, True)

    if shot == 0:
        a, b = BRIEF["openings"]["ABC".index(opening)].split()
        type_at(c, a, 103, 376, 392 if opening != "C" else 798, 159, ink)
        type_at(c, b, 103, 1228, 798 if opening != "C" else 606, int(196 + 22 * ease(local*4)), ink)
    elif shot in (1, 2):
        a, b = [("UNA", "NOCHE."), ("DOS", "PISTAS.")][shot-1]
        type_at(c, a, 103, 389, 487, 170, ink, reveal=(local+.07)*3.4)
        type_at(c, b, 103, 584, 798, 174, ink, reveal=(local-.04)*3.4)
    elif shot == 3:
        type_at(c, "12 H", 103, 747, 797, 263, ink, reveal=(local+.05)*3.5)
        type_at(c, "DE MÚSICA.", 111, 1031, 783, 133, ink, reveal=(local-.1)*3.6)
    else:
        type_at(c, "PULSO", 103, 369, 798, 227, ink, reveal=(local+.07)*3.4)
        type_at(c, "20 MAR", 108, 643, 168, 32, ink, True, reveal=(local-.14)*4)
        type_at(c, "FESTIVAL ELECTRÓNICO", 379, 631, 522, 44, ink, True, reveal=(local-.14)*4)
        k = ease((local-.56)*3)
        if k:
            cv.rectangle(c, (103, 1354), (103+int(798*k), 1496), RED, -1)
        type_at(c, "Sacá tu entrada", 146, 1380, 694, 85, BLACK, reveal=(local-.8)*4)
    return cv.add(c, PRINT_PLATE, dtype=cv.CV_8U)


def sheet(images, path):
    imgs = [cv.resize(x, (270, 480), interpolation=cv.INTER_AREA) for x in images]
    Image.fromarray(np.vstack([np.hstack(imgs[i:i+4]) for i in range(0, len(images), 4)])).save(path, quality=95)



def music(path):
    """24 beats in F minor, dry kick and bass, stereo pad and a dotted delay bus."""
    rng = np.random.default_rng(2107)
    total = 12 * SR
    mix = np.zeros((total, 2))
    bus = np.zeros_like(mix)

    def add(beat, samples, gain, pan=0, send=False):
        start = round(beat * .5 * SR)
        length = min(total-start, len(samples))
        if length > 0:
            (bus if send else mix)[start:start+length] += (
                gain * samples[:length, None] * np.sqrt([1-pan, 1+pan])
            )

    def clk(d):
        return np.arange(round(SR*d)) / SR

    def noise(t, lo, hi):
        filt = signal.butter(3, [lo, hi], fs=SR, btype="bandpass", output="sos")
        return signal.sosfilt(filt, rng.normal(size=len(t)))

    def note(n):
        return 43.65353 * 2**(n/12)

    # Soft-clipped pitch dive and ultra-short transient.
    t = clk(.49)
    cycle = 48*t + 1.92*(1-np.exp(-50*t)) + .47*(1-np.exp(-460*t))
    kick = np.tanh(1.9*np.sin(TAU*cycle)) * np.exp(-10*t)
    kick += .18 * noise(t, 2600, 10000) * np.exp(-460*t)
    for b in range(24):
        if b not in (13, 14, 15):
            add(b, kick, .82)
        if b >= 2 and b < 15 or b >= 16:
            h = clk(.36)
            add(b+.5, noise(h, 6800, 14500)*np.exp(-24*h), .13, .23)
            add(b+.75, noise(h, 7400, 16400)*np.exp(-54*h), .07, -.35)
        if b % 2 and b not in (1, 15):
            h = clk(.4)
            clap = np.exp(-22*h)
            for off in [0, .011, .021]:
                clap += (h >= off)*np.exp(-145*(h-off))
            add(b, clap*noise(h, 870, 7900), .13, -.1)

    # Harmonic bass riff, gaps before the second downbeat of each pair.
    for b in range(24):
        if 12 <= b < 16:
            continue
        root = [0, 0, -4, -2, 0, -2][b//4]
        for off, interval in [(.25, 0), (.5, 12 if b % 2 else 0), (.75, 7 if b % 4 == 3 else 0)]:
            if off == .75 and b % 4 == 1:
                continue
            h = clk(.123)
            tau = TAU * note(root+interval) * h
            bass = np.sin(tau) + .39*np.sin(2*tau+.1) + .19*np.sin(3*tau-.3)
            env = np.minimum(1, h*240) * np.clip((.122-h)*120, 0, 1)
            add(b+off, np.tanh(1.5*bass)*env*np.exp(-5*h), .37)

    # Tuned FM keys with offbeat call-and-response, then a climbing break.
    for b in range(0, 24, 4):
        for k, semitone in enumerate([24, 31, 36, 39, 31, 34, 27, 31]):
            if b != 12 and k in (2, 4, 7):
                continue
            h = clk(.85)
            phase = TAU*note(semitone+(12 if b == 12 and k > 4 else 0))*h
            keys = np.sin(phase + (1.8+.2*np.cos(k))*np.sin(2*phase)*np.exp(-21*h))
            keys += .27*np.sin(2.006*phase) + .15*np.sin(3*phase)
            add(b+k*.5, keys*np.exp(-9*h)*(1-np.exp(-340*h)), .145, (-1)**k*.29, True)
        # Slow chord bloom.
        for k, semitone in enumerate(([12, 19, 27, 34] if b not in (8, 12, 20) else [8, 15, 24, 27])):
            h = clk(2)
            phase = TAU*note(semitone)*h
            chord = np.sin(phase) + .55*np.sin(phase*1.006)
            env = np.sin(np.pi*h/2)**.7 * (1-.72*np.exp(-14*(h % .5)))
            add(b, chord*env, .057, (-1)**k*.72, True)
    for b in [6, 9, 12, 16]:
        h = clk(.75)
        add(b-1.5, noise(h, 1700, 7800)*(h/.75)**3, .155, -.26)
        add(b, noise(h, 3300, 13000)*np.exp(-5*h), .138, .32, True)
    for k in range(16):
        if k < 8 and k % 2:
            continue
        h = clk(.11)
        snare = np.sin(TAU*(156+7*k)*h) + noise(h, 750, 7200)
        add(14 + k*.125, snare*np.exp(-36*h), .07+.008*k)
    h = clk(.74)
    add(12, np.sin(TAU*104*h*(1-.63*h))*np.exp(-5*h), .27)
    mix += bus
    for d, gain in [(.375,.29), (.75,.14), (1.125,.07)]:
        delay = round(SR*d)
        mix[delay:] += bus[:-delay, ::-1] * gain
    mix = np.tanh(mix*1.26)
    mix[-6000:] *= np.linspace(1, 0, 6000)[:, None]
    mix[:80] *= np.linspace(0, 1, 80)[:, None]
    with wave.open(str(path), "wb") as out:
        out.setparams((2, 2, SR, 0, "NONE", "not compressed"))
        out.writeframes((mix*23300).astype("<i2").tobytes())


def render(output, opening, pilot):
    count = STARTS[1] if pilot else BRIEF["shots"][-1]["end_frame"]
    with tempfile.TemporaryDirectory() as folder:
        wav = Path(folder) / "score.wav"
        music(wav)
        args = ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24",
                "-s", f"{W}x{H}", "-framerate", str(FPS), "-i", "-", "-i", str(wav),
                "-t", str(count/FPS), "-c:v", "libx264", "-preset", "fast", "-crf", "18",
                "-vf", "scale=out_color_matrix=bt709", "-colorspace", "bt709",
                "-color_primaries", "bt709", "-color_trc", "bt709",
                "-threads", "6", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k",
                "-movflags", "+faststart", str(output)]
        with subprocess.Popen(args, stdin=subprocess.PIPE) as enc:
            for i in range(count):
                if i % 30 == 0:
                    print(i, flush=True)
                enc.stdin.write(frame(i, opening).tobytes())
            enc.stdin.close()
            if enc.wait() != 0:
                raise RuntimeError("FFmpeg could not encode this poster")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("output", type=Path)
    p.add_argument("--opening", choices="ABC", default=BRIEF["selected"])
    p.add_argument("--pilot", action="store_true", help="Render just the opening")
    p.add_argument("--sheet", action="store_true", help="Save a contact sheet in place of video")
    a = p.parse_args()
    if a.sheet:
        sheet([frame(i, a.opening) for i in (0, 34, 67, 110, 145, 162, 199, 214, 258, 285, 310, 352)], a.output)
    else:
        render(a.output, a.opening, a.pilot)
