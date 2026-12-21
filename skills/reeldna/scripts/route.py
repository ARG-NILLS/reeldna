"""Plan one render path from a ReelDNA brief and local evidence. Never run a provider."""

import argparse
import importlib.util
import json
import os
from pathlib import Path
import re
import shutil
import sys

if __name__ == "__main__":
    sys.dont_write_bytecode = True

from direction import build_variants, digest, read_json, write_file
import humanize
import visual_craft


ENGINES = {
    "hyperframes": ("node", "hyperframes"),
    "canvas": ("browser",),
    "ffmpeg": (),
    "remotion": ("node", "remotion"),
}
FLAGS = {"procedural", "three_d", "choreography", "captions", "historical", "visual_craft"}


def options(brief):
    opts = brief.get("routing", {})
    if not isinstance(opts, dict):
        raise ValueError("routing must be an object")
    extra = opts.keys() - FLAGS - {"engine", "voice", "script"}
    if extra:
        raise ValueError(f"Unknown routing field {sorted(extra)[0]}")
    for name in sorted(FLAGS & opts.keys()):
        if type(opts[name]) is not bool:
            raise ValueError(f"routing.{name} must be boolean")
    if opts.get("engine", "auto") not in ("auto", *ENGINES):
        raise ValueError("Use auto, hyperframes, canvas, remotion or ffmpeg for routing.engine")
    if opts.get("voice", "none") not in ("none", "recorded", "local"):
        raise ValueError("Use none, recorded or local for routing.voice")
    if opts.get("script", "approved") not in ("draft", "approved"):
        raise ValueError("Use draft or approved for routing.script")
    if "historical" not in opts and brief.get("style") in ("historical", "archive"):
        brand = brief.get("brand")
        if isinstance(brand, dict) and isinstance(brand.get("profile"), str) and brand["profile"].strip():
            return dict(opts, historical=True)
    return opts


def inventory(project):
    """Probe executable, module and bundle locations without importing third-party code."""
    modules = project / "node_modules"
    found = {name for name in ("ffmpeg", "ffprobe", "node", "whisper", "piper")
             if shutil.which(name)}
    for name in ("hyperframes", "remotion"):
        if shutil.which(name, path=str(modules / ".bin")) or shutil.which(name):
            found.add(name)
    chrome_paths = [Path(os.environ[key]) / "Google/Chrome/Application/chrome.exe"
                    for key in ("PROGRAMFILES", "PROGRAMFILES(X86)", "LOCALAPPDATA") if key in os.environ]
    chrome_paths.append(Path("/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"))
    browsers = ("google-chrome", "chrome", "chromium", "chromium-browser", "msedge")
    if any(map(shutil.which, browsers)) or any(path.is_file() for path in chrome_paths):
        found.add("browser")
    for name, asset in (("gsap", "dist/gsap.min.js"), ("three", "build/three.module.js")):
        if (modules / name / asset).is_file() or (project / "assets" / Path(asset).name).is_file():
            found.add(name)
    for module in ("kokoro_onnx", "faster_whisper", "playwright"):
        if importlib.util.find_spec(module) is not None:
            found.add(module)
    return found


def project_engine(project):
    """Only inspect known project files. A generic React dependency alone is insufficient."""
    markers = set()
    package = project / "package.json"
    if package.is_file():
        data = read_json(package)
        for key in ("dependencies", "devDependencies"):
            deps = data.get(key, {})
            if not isinstance(deps, dict):
                raise ValueError(f"package.json {key} must be an object")
            if "remotion" in deps or "@remotion/cli" in deps:
                markers.add("remotion")
            if "hyperframes" in deps or "@hyperframes/cli" in deps:
                markers.add("hyperframes")
    if any((project / f"remotion.config.{ext}").is_file() for ext in ("js", "ts", "mjs", "cjs")):
        markers.add("remotion")
    if (project / "hyperframes.json").is_file():
        markers.add("hyperframes")
    for name in ("index.html", "composition/index.html", "motion/composition/index.html"):
        path = project / name
        if path.is_file():
            with path.open(encoding="utf-8-sig", errors="replace") as stream:
                html = stream.read(65536)
            if re.search(r"\bdata-composition-id\s*=", html, re.I):
                markers.add("hyperframes")
            elif re.search(r"<canvas\b", html, re.I):
                markers.add("canvas")
    if len(markers) > 1:
        raise ValueError("Multiple project engines detected. Select routing.engine or narrow --project")
    if markers:
        return next(iter(markers))
    # v0.6 examples can ship a contract and a generator without a built index.html.
    contract = project / "style_spec.json"
    if contract.is_file():
        mode = read_json(contract).get("production_mode")
        if isinstance(mode, str):
            for name in ("hyperframes", "remotion", "canvas"):
                if re.search(rf"\b{name}\b", mode, re.I):
                    return name
    return None


def choose_engine(opts, project, shots, found):
    if opts.get("engine", "auto") != "auto":
        return opts["engine"], "Selected explicitly in routing.engine."
    current = project_engine(project)
    if current:
        return current, "Keep the existing project engine."
    if opts.get("historical"):
        return "canvas", "Animate historical CC0 illustrations with the selected local brand profile."
    if opts.get("procedural"):
        return "canvas", "Generate procedural frames on the project clock."
    if all(shot["medium"] == "footage" for shot in shots):
        return "ffmpeg", "Assemble existing footage or pre-rendered frames."
    if not found.issuperset(ENGINES["hyperframes"]) and "browser" in found:
        return "canvas", "HyperFrames or Node was not detected. Use local browser frames."
    return "hyperframes", "Use an editable HTML/SVG timeline."


def plan(brief, project, available=None):
    """The optional inventory overrides engine probes. Guide discovery is independent."""
    if not project.is_dir():
        raise ValueError("Select an existing project directory")
    cut = build_variants(brief)[brief["selected"]]
    opts = options(dict(brief, brand=cut["brand"]))
    shots = cut["shots"]
    found = inventory(project) if available is None else set(available)
    engine, reason = choose_engine(opts, project, shots, found)
    required = {"ffmpeg", "ffprobe", *ENGINES[engine]}
    tools = set(required)
    fallback = []
    checks = ["Review the pilot at phone size and in silence.", "Decode and audit the delivered MP4."]
    writing = humanize.selection(opts.get("script", "approved"))
    if writing["mode"] == "edit":
        tools.add("humanizer")
        checks.insert(0, "Apply the bundled Humanizer guide to new copy. Check facts, voice and openings before recording.")
    visual = visual_craft.select(opts.get("visual_craft", True), shots)
    if visual["status"] == "selected":
        tools.add(visual_craft.NAME)
        checks.extend([
            "Use Visual Craft Workflow to check the static hierarchy against the approved brand before animating.",
            "Inspect the review frames and playback at phone size. Record the focal action, legibility and final hold.",
        ])
    archive = {}
    if opts.get("historical"):
        required.update(("browser", "playwright"))
        tools.update(("browser", "playwright", "archive_search", "brand_profile"))
        archive = {
            "historical": True,
            "archive": {
                "provider": "Cleveland Museum of Art", "license": "CC0",
                "brand": "brand.profile" if cut["brand"].get("profile") else "--profile",
                "renderer": "canvas", "as_insert": engine != "canvas",
                "steps": ["archive.py plan", "archive.py fetch", "archive.py render"],
            },
        }
        checks.extend([
            "Verify the local brand profile, typefaces, palette and closing mark.",
            "Search only with public subject terms. Check relevance, dates, CC0 evidence and hashes.",
            "Test Python Playwright with the selected browser before rendering.",
        ])
        if engine != "canvas":
            fallback.append("Keep the project engine. Pre-render the Canvas animation as a timed insert.")
        if not {"browser", "playwright"} <= found:
            fallback.append("Resolve Python Playwright and browser availability before rendering archive shots.")
    candidates = [s["id"] for s in shots if s.get("candidate_3d")]
    has_model = any(Path(p).suffix.lower() in (".glb", ".gltf") for p in cut["brand"]["assets"])
    spatial = opts.get("three_d", bool(candidates) or has_model)
    if spatial:
        tools.update(("three", "browser"))
        required.update(("three", "browser"))
        checks.append("Reopen the model or scene and test camera, materials and renderer on a sample frame.")
        if not {"three", "browser"} <= found:
            fallback.append("Use an approved baked insert or review a flat alternative before changing the brief.")
    if opts.get("choreography", engine in ("hyperframes", "canvas") or spatial):
        if "gsap" in found:
            tools.add("gsap")
        else:
            fallback.append("Use frame-indexed easing in the chosen composition.")

    voice = opts.get("voice", "none")
    captions = opts.get("captions", False)
    if voice == "local":
        synth = next((name for name in ("kokoro_onnx", "piper") if name in found), None)
        if synth:
            tools.add(synth)
            checks.append("Verify local voice weights, rights and pronunciation before synthesis.")
        else:
            required.add("local-tts")
            fallback.append("Obtain an approved recording before changing voice to recorded.")
    if voice != "none":
        checks.append("Measure the approved dry track and align words to the same frame clock.")
    if captions:
        asr = next((name for name in ("faster_whisper", "whisper") if name in found), None)
        if voice != "none" and asr:
            tools.add(asr)
            checks.append("Confirm cached ASR weights. Listen to differences in names, numbers and accents.")
        else:
            fallback.append("Time captions from approved cues and check them manually.")
        checks.append("Check subtitle order, bounds, overlaps and readability.")
    missing = sorted(required - found)
    if {"ffmpeg", "ffprobe"} & set(missing):
        fallback.append("Stop before delivery until FFmpeg and ffprobe are available.")
    if set(ENGINES[engine]) - found:
        fallback.append("Preserve the selected engine. Resolve its prerequisites before rendering.")
    return {
        **archive,
        "visual_craft": visual,
        "humanizer": writing,
        "schema_version": 1, "brief_sha256": digest(brief), "fps": cut["fps"], "frames": cut["frame_count"],
        "engine": engine, "reason": reason, "tools": sorted(tools), "missing": missing,
        "status": "needs_setup" if missing else "planned", "fallback": fallback,
        "three_d": spatial, "candidate_shots": candidates, "voice": voice, "captions": captions,
        "motion": ["Stage one focal action per beat.", "Decelerate entrances and accelerate exits.",
                   "Stagger supporting elements and reserve a readable final hold."],
        "checks": checks,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("brief", type=Path)
    parser.add_argument("--project", type=Path, help="Project root (defaults to the brief directory)")
    parser.add_argument("--out", type=Path, help="Optional JSON destination (defaults to stdout)")
    args = parser.parse_args()
    try:
        if args.out and args.out.resolve() == args.brief.resolve():
            raise ValueError("Keep the tool plan separate from the brief")
        result = plan(read_json(args.brief), args.project or args.brief.parent)
        if args.out:
            write_file(args.out, result)
        else:
            print(json.dumps(result, indent=2))
    except (OSError, ValueError) as exc:
        print(f"route: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
