"""ReelDNA shared preflight and final render gate. Python 3.10+, FFmpeg and FFprobe."""
import argparse
import json
import math
import re
import subprocess
import sys
from fractions import Fraction
from pathlib import Path
from urllib.parse import unquote, urlsplit

from timeline import check, require, sha256


def read(path):
    return Path(path).read_text(encoding="utf-8-sig")


def load(path):
    return json.loads(read(path))


def nonempty(text):
    return isinstance(text, str) and text.strip().casefold() not in {
        "", "style-name", "todo", "tbd", "unknown", "placeholder", "null",
        "exact description of the visual and typographic hook",
        "what keeps attention, described abstractly, without copying content",
    }


def positive(n):
    return type(n) in (int, float) and math.isfinite(n) and n > 0


def validate_spec(spec):
    for key in ("style_name", "aspect_ratio", "resolution", "viral_mechanics"):
        require(nonempty(spec.get(key)), f"missing or placeholder {key}")
    require(re.fullmatch(r"[1-9]\d*:[1-9]\d*", spec["aspect_ratio"]), "invalid aspect_ratio")
    require(re.fullmatch(r"[1-9]\d*x[1-9]\d*", spec["resolution"]), "invalid resolution")
    require(positive(spec.get("fps")), "invalid fps")
    hook = spec["hook_pattern"]
    require(positive(hook["duration_sec"]) and nonempty(hook["visual_trigger"]), "invalid hook")
    require(positive(hook["cut_density_per_sec"]) or
            (type(hook["cut_density_per_sec"]) in (int, float) and hook["cut_density_per_sec"] == 0),
            "invalid hook density")
    for key, fields in (("typography", ("safe_zones", "animation_style")),
                        ("audio_design", ("pacing", "music_mood"))):
        for field in fields:
            require(nonempty(spec[key][field]), f"invalid {key}.{field}")
    for values in (spec["typography"]["hierarchy"], spec["visual_layers"]):
        require(isinstance(values, list) and values and all(map(nonempty, values)), "missing visual details")
    require(isinstance(spec["audio_design"]["sfx_cues"], list), "invalid cues")
    for color in ("background", "primary_text", "accent"):
        require(re.fullmatch(r"#[a-fA-F0-9]{6}", spec["color_palette"][color]), f"invalid {color}")
    version = spec.get("schema_version", 1)
    require(type(version) is int and version in (1, 2), "unsupported schema_version")
    if version == 1:
        return spec
    refs = spec["references"]
    require(isinstance(refs, list) and len(refs) in (1, 3), "expected one or three references")
    require(spec["confidence"] == ("limited" if len(refs) == 1 else "coherent"), "invalid confidence")
    for ref in refs:
        require(nonempty(ref["source"]) and positive(ref["end_s"]) and
                type(ref["start_s"]) in (float, int) and 0 <= ref["start_s"] < ref["end_s"],
                "invalid reference or measured interval")
    require(len({r["source"] for r in refs}) == len(refs), "duplicate reference")
    target = spec["target"]
    require(positive(target["duration_sec"]) and positive(target["fps"]) and
            re.fullmatch(r"[1-9]\d*x[1-9]\d*", target["resolution"]), "invalid approved target")
    require(isinstance(spec["exceptions"], list) and all(nonempty(e["field"]) and nonempty(e["reason"])
            for e in spec["exceptions"]), "justify each exception")
    return spec


def migrate(spec):
    validate_spec(spec)
    if spec.get("schema_version") == 2:
        return spec
    refs = spec.get("_measured", {}).get("references", {})
    require(refs, "no measured intervals; enter references manually")
    return validate_spec(dict(spec, schema_version=2,
                              references=[dict(source=k, start_s=0, end_s=r["analyzed_sec"])
                                          for k, r in refs.items()],
                              target={k: spec[k] for k in ("fps", "resolution", "duration_sec")},
                              confidence="limited" if len(refs) == 1 else "coherent", exceptions=[]))


# HyperFrames scenes resolve their assets relative to the top-level document.
LINK = re.compile(r"""(?:\b(?:src|poster|data-composition-src|href)\s*=\s*["']|url\(\s*["']?)([^'")\s>]+)""",
                  re.I)


def inventory(root, credits=None):
    root = Path(root).resolve()
    require((root / "index.html").is_file(), "missing composition/index.html")
    credits = credits or {}
    queue, seen, assets = ["index.html"], set(), []
    while queue:
        rel = queue.pop()
        if rel in seen:
            continue
        seen.add(rel)
        remote = bool(urlsplit(rel).scheme or rel.startswith("//"))
        path = (root / rel).resolve() if not remote else None
        require(remote or path.is_relative_to(root), f"asset leaves composition: {rel}")
        status = "external" if remote else "local" if path.is_file() and path.stat().st_size else "missing"
        record = credits.get(rel, {})
        assets.append(dict(path=rel, status=status, origin=record.get("origin", rel),
                           license=record.get("license"), substitute=record.get("substitute"),
                           sha256=sha256(path) if status == "local" else None))
        if status == "local" and path.suffix.lower() in (".html", ".css", ".svg"):
            for name in LINK.findall(read(path)):
                if name.startswith(("#", "data:", "blob:")):
                    continue
                if urlsplit(name).scheme or name.startswith("//"):
                    queue.append(name)
                else:
                    local = unquote(urlsplit(name).path)
                    base = Path(rel).parent if path.suffix.lower() != ".html" else Path()
                    if local:
                        queue.append((base / local).as_posix())
    # Include runtime-selected assets that are absent from static src attributes.
    if (root / "assets").is_dir():
        for item in sorted((root / "assets").rglob("*")):
            if item.is_file() and item.suffix.lower() not in (".md", ".txt", ".json"):
                rel = item.relative_to(root).as_posix()
                if rel not in seen:
                    require(item.resolve().is_relative_to(root), f"asset leaves composition: {rel}")
                    info = credits.get(rel, {})
                    assets.append(dict(path=rel, status="local" if item.stat().st_size else "missing",
                                       origin=info.get("origin", rel), license=info.get("license"),
                                       substitute=info.get("substitute"), sha256=sha256(item)))
    return {"assets": sorted(assets, key=lambda r: r["path"]),
            "missing": sorted(a["path"] for a in assets if a["status"] == "missing"),
            "external": sorted(a["path"] for a in assets if a["status"] == "external")}


def run(*cmd):
    result = subprocess.run(cmd, capture_output=True, encoding="utf-8", errors="replace")
    if result.returncode:
        raise ValueError(result.stderr[-800:] or f"{cmd[0]} failed")
    return result.stdout


def measure(path):
    path = Path(path).resolve()
    require(path.suffix.lower() == ".mp4", "expected MP4")
    before = sha256(path)
    info = json.loads(run("ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", str(path)))
    require("mp4" in info["format"]["format_name"].split(","), "not MP4")
    videos = [s for s in info["streams"] if s["codec_type"] == "video" and not s["disposition"]["attached_pic"]]
    require(len(videos) == 1, "expected one video stream")
    video = videos[0]
    # Decode the full audio and video stream together. The metadata filter writes only scores to stdout.
    output = run("ffmpeg", "-nostdin", "-v", "error", "-xerror", "-err_detect", "explode",
                 "-threads", "3", "-filter_threads", "2", "-i", str(path), "-map", f"0:{video['index']}",
                 "-map", "0:a?", "-vf", "select='gte(scene,0)',metadata=mode=print:key=lavfi.scene_score:file=-",
                 "-f", "null", "-")
    samples = [(float(t), float(v)) for t, v in
               re.findall(r"pts_time:([-\d.e+]+)\s+lavfi.scene_score=([\d.]+)", output)]
    require(samples and len(samples) == int(video.get("nb_frames", len(samples))), "incomplete decode")
    require(before == sha256(path), "MP4 changed during decoding")
    duration = float(video["duration"])
    require(positive(duration), "invalid video duration")
    times = [t for t, value in samples if value > 0.30]
    return dict(file=path.name, sha256=before, decoded=True, frames=len(samples), duration_sec=duration,
                resolution=f"{video['width']}x{video['height']}", fps=float(Fraction(video["avg_frame_rate"])),
                audio=any(s["codec_type"] == "audio" for s in info["streams"]),
                ffmpeg=run("ffmpeg", "-version").splitlines()[0], threshold=0.30, cut_times=times,
                cuts=len(times), hook_cuts=sum(0 <= t < 3 for t in times), hook_window_s=[0, 3],
                cut_density_per_sec=len(times) / duration)


def inputs(spec=None, timeline=None, manifest=None, **_):
    return {k: sha256(p) for k, p in (("spec", spec), ("timeline", timeline), ("manifest", manifest)) if p}


def validate_inputs(report, spec=None, timeline=None, manifest=None, **_):
    if spec:
        contract = validate_spec(load(spec))
        target = contract.get("target", contract)
        require(target["resolution"] == report["resolution"] and
                abs(target["fps"] - report["fps"]) < 0.001, "render differs from target format")
        if "duration_sec" in target:
            require(abs(target["duration_sec"] - report["duration_sec"]) <= 1 / report["fps"] + 1e-6,
                    "render differs from target duration")
    if timeline:
        time = load(timeline)
        check(time, delivery=True, root=Path(timeline).parent)
        require(time["lang"] == report["lang"] and time["frames"] == report["frames"]
                and abs(time["fps"] - report["fps"]) < 0.001, "timeline does not match output")
        require(not time["lines"] or report["audio"], "missing narration track")
    if manifest:
        doc = load(manifest)
        root = Path(manifest).parent / doc["root"]
        fresh = inventory(root)
        entries = doc["assets"]
        require(not fresh["missing"] and not fresh["external"], "resolve all assets locally")
        require([(a["path"], a["sha256"]) for a in fresh["assets"]] ==
                [(a["path"], a["sha256"]) for a in entries], "stale asset manifest")
        require(all(nonempty(a["license"]) and nonempty(a["origin"]) for a in entries),
                "unreviewed asset license or origin")


def verify(video, audit, lang=None, **kwargs):
    report = load(audit)
    require(Path(video).stat().st_size > 0 and report["status"] == "technical_pass"
            and report["decoded"] is True and report["frames"] > 0
            and report["sha256"] == sha256(video) and report["file"] == Path(video).name,
            "wrong or incomplete MP4 audit")
    require(not lang or report["lang"] == lang, "wrong audit language")
    require(report["inputs"] == inputs(**kwargs), "audit inputs changed")
    validate_inputs(report, **kwargs)
    return report


def gate(root):
    root = Path(root)
    analysis = root / "analysis"
    marker = analysis / "stage.json"
    state = load(marker) if marker.exists() else {"stage": "delivery"}
    if state["stage"] in ("draft", "pilot_pending"):
        return state
    require(state["stage"] == "delivery", "invalid stage")
    opts = {"spec": analysis / "style_spec.json"}
    for field, name in (("timeline", "timeline.json"), ("manifest", "assets.manifest.json")):
        if (analysis / name).exists():
            opts[field] = analysis / name
    return verify(root / "output/final.mp4", root / "output/audit.json", state.get("lang"), **opts)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="cmd", required=True)
    for cmd in ("spec", "migrate", "inventory", "render", "verify", "gate"):
        p = sub.add_parser(cmd)
        p.add_argument("path", type=Path)
        if cmd in ("inventory", "render", "migrate"):
            p.add_argument("--out", type=Path)
        if cmd in ("render", "verify"):
            p.add_argument("--lang", required=cmd == "render")
            for name in ("spec", "manifest", "timeline"):
                p.add_argument("--" + name, type=Path)
        if cmd == "inventory":
            p.add_argument("--credits", type=Path, help="JSON object keyed by relative asset path")
            p.add_argument("--strict", action="store_true")
        if cmd == "render":
            p.add_argument("--hyperframes", default="unreported", help="producer engine version")
        if cmd == "verify":
            p.add_argument("--audit", type=Path, required=True)
    a = parser.parse_args()
    if a.cmd == "spec":
        result = validate_spec(load(a.path))
    elif a.cmd == "migrate":
        result = migrate(load(a.path))
    elif a.cmd == "inventory":
        import os
        result = inventory(a.path, load(a.credits) if a.credits else {})
        result["root"] = Path(os.path.relpath(a.path.resolve(), a.out.resolve().parent if a.out else Path.cwd())).as_posix()
    elif a.cmd == "render":
        require(nonempty(a.lang), "set --lang, use und for a language-neutral render")
        result = dict(measure(a.path), lang=a.lang, hyperframes=a.hyperframes, inputs=inputs(**vars(a)))
        validate_inputs(result, **vars(a))
        result["status"] = "technical_pass" if a.spec else "measurement"
    elif a.cmd == "gate":
        result = gate(a.path)
    else:
        result = verify(a.path, a.audit, a.lang, spec=a.spec, manifest=a.manifest, timeline=a.timeline)
    text = json.dumps(result, indent=2, ensure_ascii=False, allow_nan=False) + "\n"
    if getattr(a, "out", None):
        sources = [a.path, *(p for k, p in vars(a).items() if k != "out" and isinstance(p, Path))]
        require(all(a.out.resolve() != p.resolve() for p in sources), "refusing to overwrite input")
        a.out.write_text(text, encoding="utf-8")
    else:
        print(text)
    if a.cmd == "inventory" and a.strict:
        require(not result["missing"] and not result["external"], "missing or remote assets")


if __name__ == "__main__":
    try:
        main()
    except (ValueError, OSError, KeyError, TypeError, AttributeError, ZeroDivisionError) as exc:
        sys.exit(f"ReelDNA audit failed: {exc}")
