"""Build a self-contained HyperFrames project for a fictional trekking operator."""
import argparse
import shutil
import wave
from pathlib import Path
import numpy as np

HERE = Path(__file__).resolve().parent


def score(dest):
    # 120 BPM. Plucked strings, low pedal and wind, all synthesized.
    rate = 48000
    t = np.arange(rate * 12) / rate
    rnd = np.random.default_rng(301)
    mix = np.zeros((len(t), 2))
    for channel in range(2):
        wind = np.convolve(rnd.normal(size=len(t)), np.hanning(132) / 132, mode="same")
        mix[:, channel] += wind * (.52 + .30 * np.cos(2.9 * t))
    for i, root in enumerate([38, 34, 41, 36, 38, 38]):
        v = np.maximum(0, t - i * 2)
        for step in [0, 7, 12, 19]:
            f = 440 * 2 ** ((root + step - 69) / 12)
            pad = np.sin(2 * np.pi * v * f + .21 * np.sin(4 * v))
            mix += (.14 * pad * (1 - np.exp(-7 * v)) * np.exp(-1.42 * v))[:, None]
    melody = [74, 69, 65, 69, 70, 77, 81, 77, 72, 69, 77, 72,
              67, 72, 76, 79, 81, 77, 74, 69, 65, 69, 74]
    for i, midi in enumerate(melody):
        f = 440 * 2 ** ((midi - 69) / 12)
        for delay, level in [(0, .31), (.375, .09), (.75, .04)]:
            v = np.maximum(0, t - .5 * i - delay)
            a = 2 * np.pi * f * v
            tone = np.sin(a) + .44 * np.sin(2.002 * a) + .16 * np.sin(3.006 * a)
            note = level * tone * np.exp(-4.4 * v) * (1 - np.exp(-415 * v))
            mix += note[:, None] * ([1, .7] if (i + bool(delay)) % 2 else [.7, 1])
    for beat in [0, 3, 5, 7, 9]:
        v = np.maximum(0, t - beat)
        mix += (.39 * np.sin(2*np.pi*(51*v + 1.5*(1-np.exp(-52*v)))) * np.exp(-11*v))[:, None]
    mix *= (np.minimum(t*80, 1) * np.minimum((12-t)*1.65, 1))[:, None]
    with wave.open(str(dest), 'wb') as out:
        out.setparams((2, 2, rate, 0, 'NONE', ''))
        out.writeframes((mix * (26000 / np.abs(mix).max())).astype('<i2').tobytes())


def build():
    p = argparse.ArgumentParser()
    p.add_argument("project", type=Path)
    p.add_argument("--gsap", type=Path, default=Path("node_modules/gsap/dist/gsap.min.js"))
    p.add_argument("--alternate", action="store_true")
    args = p.parse_args()
    assets = args.project / "assets"
    assets.mkdir(exist_ok=False, parents=True)
    fonts = HERE.parents[2] / "demo/film/assets/fonts"
    for name in ["BricolageGrotesque-Bold.ttf", "GeistMono-Regular.ttf",
                 "BricolageGrotesque-OFL.txt", "GeistMono-OFL.txt"]:
        shutil.copyfile(fonts / name, assets / name)
    shutil.copyfile(args.gsap, assets / "gsap.min.js")
    shutil.copyfile(HERE / "landscape.js", assets / "landscape.js")
    score(assets / "mix.wav")
    opening = '["¿Salimos","al sur?"]' if args.alternate else '["¿Y si subís","un poco más?"]'
    html = """<!doctype html>
<html lang="es"><head><meta charset="utf-8"><title>Cumbre</title>
<style>
@font-face{font-family:Display;src:url(assets/BricolageGrotesque-Bold.ttf);font-weight:700}
@font-face{font-family:Mono;src:url(assets/GeistMono-Regular.ttf)}
body,main{width:1080px;height:1920px;overflow:hidden;margin:0;background:#6ccdca}
</style><script src="assets/gsap.min.js"></script></head>
<body><main id="main" data-composition-id="main" data-start="0" data-duration="12" data-width="1080" data-height="1920" data-fps="30">
<canvas id="art" class="clip" data-track-index="1" data-start="0" data-duration="12" width="1080" height="1920"></canvas>
<audio id="mix" class="clip" data-track-index="2" data-start="0" data-duration="12" data-volume="1" src="assets/mix.wav"></audio>
</main><script>window.opening=__OPENING__;</script><script src="assets/landscape.js"></script></body></html>"""
    (args.project / "index.html").write_text(html.replace("__OPENING__", opening), encoding="utf-8")


if __name__ == "__main__":
    build()
