#!/usr/bin/env python3
"""Bake the kit's 6–9 s WebGL insert to transparent PNGs and optionally mix it.

Requires Python Playwright, Chrome or Playwright Chromium, and Pillow. Mixing
also needs FFmpeg and ffprobe. Run only on a trusted local kit composition.

    python bake.py project-3d frames --benchmark
    python bake.py project-3d frames --mix-only --base clean.mp4 --output final.mp4

Use an empty frames directory. Supply --chrome PATH for a specific browser.
The base must be the matching 15 s, 30 fps vertical render with the flat insert
hidden. Check the composited MP4 independently before delivery.
"""
import argparse
import base64
from fractions import Fraction
import hashlib
import json
import os
from pathlib import Path
import shutil
import statistics
import subprocess

from PIL import Image


FPS = 30
START = 6 * FPS
COUNT = 3 * FPS
SIZE = (820, 760)
OFFSET = (120, 565)


def sha256(path):
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024**2), b""):
            h.update(chunk)
    return h.hexdigest()


def inputs(project):
    names = ("index.html", "assets/parts.js", "assets/fit3d.js", "assets/scene.js")
    return {name: sha256(project / name) for name in names}


def inspect_png(path):
    with Image.open(path) as image:
        if image.size != SIZE or image.mode != "RGBA" or image.getextrema()[3] != (0, 255):
            raise ValueError(f"Expected a transparent {SIZE} RGBA image with visible content: {path}")
    return sha256(path)


def benchmark(page):
    cdp = page.context.new_cdp_session(page)
    measurements = []
    for count in (1, 100, 1000):
        for batched in (False, True):
            cdp.send("HeapProfiler.collectGarbage")
            before = cdp.send("Runtime.getHeapUsage")["usedSize"]
            times = []
            for _ in range(3):
                sample = page.evaluate("([n,b])=>window.benchmarkFit(n,b)", [count, batched])
                times.append(sample["ms"])
            after = cdp.send("Runtime.getHeapUsage")["usedSize"]
            sample.update(samples_ms=times, ms=statistics.median(times),
                          js_heap_before=before, js_heap_after=after)
            measurements.append(sample)
    return {
        "method": "Median of three six-render batches. JS heap before and after each group in bytes. "
                  "Excludes VRAM measurement and video encoding.",
        "samples": measurements,
    }


def bake(project, folder, chrome, measure):
    from playwright.sync_api import sync_playwright

    report = {"schema": 1, "inputs": inputs(project), "fps": FPS, "start_frame": START,
              "size": list(SIZE), "offset": list(OFFSET), "frame_sha256": []}
    errors = []
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(executable_path=chrome, headless=True)
        try:
            report["browser"] = browser.version
            page = browser.new_page(viewport={"width": 1080, "height": 1920})
            page.on("pageerror", lambda error: errors.append(str(error)))
            page.route("https://**/*", lambda route: route.abort())
            page.route("http://**/*", lambda route: route.abort())
            page.goto((project / "index.html").as_uri(), wait_until="load")
            page.evaluate("""async () => {
                if (!window.fitReady) throw Error("Missing kit WebGL scene");
                await Promise.race([window.fitReady,
                    new Promise((_,reject)=>setTimeout(()=>reject(Error("Scene timeout")),30000))]);
            }""")
            report["renderer"] = page.evaluate("""() => {
                const gl = document.getElementById('fit').getContext('webgl2');
                if (!gl) throw Error('WebGL2 unavailable');
                const info = gl.getExtension('WEBGL_debug_renderer_info');
                return gl.getParameter(info ? info.UNMASKED_RENDERER_WEBGL : gl.RENDERER);
            }""")

            def capture(frame):
                url = page.evaluate("""seconds => {
                    window.fitAt(seconds);
                    return document.getElementById('fit').toDataURL('image/png');
                }""", frame / FPS)
                return base64.b64decode(url.split(",", 1)[1], validate=True)

            probes = [0, 45, 87, 45]
            hashes = [hashlib.sha256(capture(i)).hexdigest() for i in probes]
            if hashes[1] != hashes[-1] or len(set(hashes)) != 3:
                raise ValueError("Unstable WebGL seek or static scene")
            report["seek"] = {"frames": probes, "sha256": hashes, "passed": True}
            for i in range(COUNT):
                path = folder / f"{i:03d}.png"
                path.write_bytes(capture(i))
                report["frame_sha256"].append(inspect_png(path))
            if any(report["frame_sha256"][i] != h for i, h in zip(probes, hashes)):
                raise ValueError("Sequential playback differs from a seek probe")
            if measure:
                report["benchmark"] = benchmark(page)
            if errors:
                raise ValueError("Browser errors: " + " | ".join(errors))
        finally:
            browser.close()
    report["png_bytes"] = sum(p.stat().st_size for p in folder.glob("*.png"))
    return report


def verify_timing(path):
    result = json.loads(subprocess.check_output([
        "ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
        "stream=width,height,time_base:frame=best_effort_timestamp", "-of", "json", str(path)]))
    streams = result.get("streams", [])
    if not streams or (streams[0]["width"], streams[0]["height"]) != (1080, 1920):
        raise ValueError(f"Expected a 1080 x 1920 composition: {path}")
    tick = Fraction(streams[0]["time_base"])
    frames = result.get("frames", [])
    if len(frames) != FPS*15 or any(
            abs(int(f.get("best_effort_timestamp", -10)) * tick - Fraction(i, FPS)) > tick/2
            for i, f in enumerate(frames)):
        raise ValueError(f"Expected 450 frames on a 30 fps clock starting at zero: {path}")


def mix(folder, base, output):
    verify_timing(base)
    x, y = OFFSET
    # RGB composition keeps the odd y coordinate intact before 4:2:0 subsampling.
    graph = (f"[1:v]format=rgba,setpts=PTS-STARTPTS+{START}/({FPS}*TB)[insert];"
             f"[0:v]format=rgb24[base];[base][insert]overlay=x={x}:y={y}:format=rgb:"
             f"enable='between(n,{START},{START+COUNT-1})':eof_action=pass:repeatlast=0,"
             "format=yuv420p[mixed]")
    subprocess.run(["ffmpeg", "-v", "error", "-xerror", "-nostdin", "-n",
                    "-i", str(base), "-framerate", str(FPS), "-start_number", "0",
                    "-i", str(folder / "%03d.png"), "-filter_complex", graph,
                    "-map", "[mixed]", "-map", "0:a?", "-c:a", "copy", "-c:v", "libx264",
                    "-preset", "fast", "-crf", "16", "-movflags", "+faststart", str(output)],
                   check=True)
    verify_timing(output)
    return {"base": base.name, "base_sha256": sha256(base),
            "output": output.name, "output_sha256": sha256(output)}


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("project", type=Path)
    parser.add_argument("frames", type=Path)
    parser.add_argument("--chrome", help="Chrome or Chromium executable path")
    parser.add_argument("--benchmark", action="store_true")
    parser.add_argument("--base", type=Path, help="Flat insert already hidden, audio included")
    parser.add_argument("--output", type=Path, help="New MP4 path")
    parser.add_argument("--mix-only", action="store_true", help="Verify and reuse an existing bake")
    args = parser.parse_args()
    if bool(args.base) != bool(args.output):
        parser.error("Use --base and --output together")
    if args.mix_only and (not args.base or args.benchmark):
        parser.error("--mix-only requires --base and --output and cannot benchmark")
    if args.output and (args.output.exists() or args.output.suffix.lower() != ".mp4"):
        parser.error("Provide a new MP4 output path")
    project, folder = args.project.resolve(), args.frames.resolve()
    folder.mkdir(exist_ok=True, parents=True)
    manifest = folder / "bake.json"
    if args.mix_only:
        report = json.loads(manifest.read_text(encoding="utf-8"))
        if report["inputs"] != inputs(project):
            parser.error("Project changed since the bake")
        if (len(list(folder.glob("*.png"))) != COUNT or
                [inspect_png(folder / f"{i:03d}.png") for i in range(COUNT)] != report["frame_sha256"]):
            parser.error("Baked sequence changed")
    else:
        if any(folder.iterdir()):
            parser.error("Bake into a new or empty frames directory")
        chrome = args.chrome or shutil.which("google-chrome") or shutil.which("chromium")
        for key in ("PROGRAMFILES", "PROGRAMFILES(X86)", "LOCALAPPDATA"):
            if not chrome and os.getenv(key):
                candidate = Path(os.environ[key]) / "Google/Chrome/Application/chrome.exe"
                if candidate.is_file():
                    chrome = str(candidate)
        report = bake(project, folder, chrome, args.benchmark)
        manifest.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    if args.base:
        entry = mix(folder, args.base.resolve(strict=True), args.output.resolve())
        report.setdefault("mixes", []).append(entry)
        manifest.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"{COUNT} frames, {report['png_bytes']} PNG bytes. Evidence: {manifest}")


if __name__ == "__main__":
    main()
