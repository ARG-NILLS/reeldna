"""Build a six-second pilot and bind independent review decisions to its exact inputs."""

import argparse
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
from fractions import Fraction

from direction import digest, read_json, required, validate_plan, write_file

ROLES = ("technical", "blind", "style", "ab")


def sha256(path):
    result = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            result.update(chunk)
    return result.hexdigest()


def run(*args):
    result = subprocess.run(args, capture_output=True, text=True, errors="replace")
    if result.returncode:
        raise ValueError(f"{args[0]} failed: {result.stderr[-500:]}")
    return result.stdout


def probe(path, fps, frames, *, pilot=False):
    data = json.loads(run(
        "ffprobe", "-v", "error", "-show_entries",
        "stream=codec_type,width,height,avg_frame_rate,start_time,duration,nb_read_frames",
        "-count_frames", "-of", "json", str(path.resolve()),
    ))
    streams = data.get("streams", [])
    videos = [s for s in streams if s["codec_type"] == "video"]
    if len(videos) != 1:
        raise ValueError(f"{path} must contain exactly one video stream")
    v = videos[0]
    w, h = v["width"], v["height"]
    if w * 16 != h * 9 or (pilot and (w, h) != (540, 960)):
        raise ValueError(f"{path}: expected {'540x960' if pilot else '9:16'}")
    if Fraction(v["avg_frame_rate"]) != fps or int(v.get("nb_read_frames", 0)) != frames:
        raise ValueError(f"{path}: expected {frames} frames at {fps} fps")
    if abs(float(v.get("start_time", 0))) > 0.5 / fps:
        raise ValueError(f"{path}: expected a zero-based video stream")
    audio = next((s for s in streams if s["codec_type"] == "audio"), None)
    if audio and (abs(float(audio.get("start_time", 0))) > 1 / fps or
                  float(audio.get("duration", 0)) < (frames - 1) / fps):
        raise ValueError(f"{path}: the guide audio must cover the full video")
    return {"width": w, "height": h, "fps": fps, "frames": frames, "audio": bool(audio)}


def cut(source, out, fps, start, audio):
    parts = []
    for i, first in enumerate((0, start)):
        stop = first + fps * 3
        parts.append(f"[0:v:0]trim=start_frame={first}:end_frame={stop},"
                     f"setpts=PTS-STARTPTS,scale=540:960,setsar=1[v{i}]")
        if audio:
            parts.append(f"[0:a:0]atrim=start={first/fps}:end={stop/fps},asetpts=PTS-STARTPTS[a{i}]")
    parts.append("[v0][v1]concat=n=2:v=1:a=0[v]")
    if audio:
        parts.append("[a0][a1]concat=n=2:v=0:a=1,volume=-4dB[a]")
    pilot = out / "pilot.mp4"
    silent = out / "silent.mp4"
    common = ("ffmpeg", "-nostdin", "-v", "error", "-xerror")
    run(*common, "-i", str(source.resolve()), "-filter_complex", ";".join(parts), "-map", "[v]",
        *(["-map", "[a]", "-c:a", "aac", "-b:a", "192k"] if audio else ["-an"]),
        "-c:v", "libx264", "-preset", "veryfast", "-pix_fmt", "yuv420p", str(pilot))
    run(*common, "-i", str(pilot), "-map", "0:v:0", "-c:v", "copy", "-an", str(silent))
    # Capture each segment separately, including both sides of the artificial join.
    samples = [i + n for i in (0, fps * 3) for n in (0, fps * 3 // 2, fps * 3 - 1)]
    select = "+".join(f"eq(n,{i})" for i in samples)
    run(*common, "-i", str(pilot), "-vf", f"select='{select}'", "-fps_mode", "vfr",
        "-start_number", "0", str(out / "capture-%d.png"))
    for i, frame in enumerate(samples):
        (out / f"capture-{i}.png").rename(out / f"frame-{frame:04}.png")
    return samples


def extra_inputs(items):
    paths = {}
    for item in items:
        key, sep, value = item.partition("=")
        if not sep or not key.isidentifier() or not value or key.startswith("frame_") or key in paths or key in {
                "plan", "pilot", "source", "silent"}:
            raise ValueError("Use distinct --input name=local_path pairs")
        paths[key] = Path(value)
    return paths


def track(paths, review):
    inputs = {}
    for key, path in paths.items():
        if path.resolve() == review.resolve() or not path.is_file() or not path.stat().st_size:
            raise ValueError(f"Missing, empty or conflicting input: {path}")
        try:
            name = os.path.relpath(path.absolute(), review.parent.absolute())
        except ValueError:  # Different Windows drives
            name = str(path.absolute())
        inputs[key] = {"path": Path(name).as_posix(), "sha256": sha256(path)}
    return inputs


def save(path, data):
    write_file(path, {**data, "record_sha256": digest(data)})


def load(path, *, check_inputs=True):
    data = read_json(path)
    if data.pop("record_sha256", None) != digest(data):
        raise ValueError("Invalid review record. Use the review commands to record decisions")
    if check_inputs:
        for name, metadata in data["inputs"].items():
            file = path.parent / metadata["path"]
            if not file.is_file() or sha256(file) != metadata["sha256"]:
                raise ValueError(f"Stale review: {name} changed. Rebuild the pilot and reopen review")
    return data


def init(plan_path, pilot, out, extras, start=None):
    plan = read_json(plan_path)
    validate_plan(plan)
    fps = plan["fps"]
    media = probe(pilot, fps, fps * 6, pilot=True)
    inputs = track({"plan": plan_path, "pilot": pilot, **extras}, out)
    revision = digest({"inputs": inputs, "critical_start_frame": start})
    history = []
    if out.exists():
        previous = load(out, check_inputs=False)
        if previous["revision"] == revision:
            return previous
        history = previous.pop("history")
        history.append(previous)
    data = {
        "schema_version": 1, "revision": revision, "inputs": inputs, "media": media,
        "critical_start_frame": start, "selected": plan["selected"], "status": "pending",
        "reports": {}, "history": history,
    }
    save(out, data)
    return data


def build_pilot(plan_path, source, out, start, extras):
    plan = read_json(plan_path)
    validate_plan(plan)
    fps = plan["fps"]
    if start < fps * 3 or start + fps * 3 > plan["frame_count"]:
        raise ValueError("Critical range must be three seconds after the opening, inside the source")
    info = probe(source, fps, plan["frame_count"])
    out.mkdir(parents=True, exist_ok=True)
    review = out / "review.json"
    if review.exists():
        load(review, check_inputs=False)
    protected = {path.resolve() for path in (source, plan_path, *extras.values())}
    track({"plan": plan_path, "source": source, **extras}, review)
    with tempfile.TemporaryDirectory(dir=out) as tmp:
        staging = Path(tmp)
        samples = cut(source, staging, fps, start, info["audio"])
        pilot = staging / "pilot.mp4"
        if probe(pilot, fps, fps * 6, pilot=True)["audio"] != info["audio"]:
            raise ValueError("Lost guide audio during pilot export")
        if probe(staging / "silent.mp4", fps, fps * 6, pilot=True)["audio"]:
            raise ValueError("Blind preview unexpectedly contains sound")
        files = list(staging.iterdir())
        if any((out / item.name).resolve() in protected for item in files):
            raise ValueError("The pilot would overwrite an input")
        for file in files:
            os.replace(file, out / file.name)
    generated = {"source": source, "silent": out / "silent.mp4"}
    generated.update({f"frame_{n}": out / f"frame-{n:04}.png" for n in samples})
    return init(plan_path, out / "pilot.mp4", review, {**extras, **generated}, start)


def validate_report(data, role, report):
    if report.get("revision") != data["revision"]:
        raise ValueError("Report belongs to a different pilot revision")
    reviewer = required(report.get("reviewer"), "reviewer").strip().casefold()
    if any(reviewer == existing["reviewer"].strip().casefold()
           for other, existing in data["reports"].items() if other != role):
        raise ValueError("Use an independent reviewer for each role")
    required(report.get("summary"), "summary")
    if role == "blind":
        required(report.get("promise"), "promise")
        required(report.get("demonstration"), "demonstration")
    elif role == "ab":
        other = data["inputs"].get("alternative")
        if not other or other["sha256"] in {
                data["inputs"][k]["sha256"] for k in ("pilot", "silent") if k in data["inputs"]}:
            raise ValueError("Bind a distinct comparison with --input alternative=FILE")
        required(report.get("preferred_label"), "preferred_label")
    elif role == "style":
        required(report.get("reference"), "reference")
    findings = report.get("findings")
    if not isinstance(findings, list):
        raise ValueError("findings must be a list, empty only for a clean review")
    for issue in findings:
        if not isinstance(issue, dict) or issue.get("severity") not in ("low", "medium", "high", "critical"):
            raise ValueError("Each issue needs a severity: low, medium, high or critical")
        required(issue.get("symptom"), "symptom")
        required(issue.get("correction"), "correction")
    for entry in [report, *findings]:
        frame = entry.get("frame")
        if type(frame) is not int or not 0 <= frame < data["media"]["frames"]:
            raise ValueError("Use a zero-based frame number inside the pilot")


def record(path, role, report):
    data = load(path)
    validate_report(data, role, report)
    if role in data["reports"]:
        raise ValueError("A report already exists. Reopen with a changed input after correction")
    data["reports"][role] = report
    save(path, data)
    return data


def require_complete(data):
    missing = sorted(set(ROLES) - set(data["reports"]))
    if missing:
        raise ValueError(f"Pending reviews: {', '.join(missing)}")
    for role, report in data["reports"].items():
        validate_report(data, role, report)
        if any(issue["severity"] in ("high", "critical") for issue in report["findings"]):
            raise ValueError(f"Blocking findings in {role}. Fix, rebuild and review the new revision")


def approve(path, by, reason):
    data = load(path)
    require_complete(data)
    if data["status"] == "approved":
        raise ValueError("This revision already has an editorial decision")
    data["decision"] = {
        "by": required(by, "editor"), "reason": required(reason, "decision reason"),
        "selected": data["selected"], "revision": data["revision"],
    }
    data["status"] = "approved"
    save(path, data)
    return data


def check(path):
    data = load(path)
    require_complete(data)
    if data["status"] != "approved" or data.get("decision", {}).get("revision") != data["revision"]:
        raise ValueError("Pending editorial approval")
    return data


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    pilot = commands.add_parser("pilot", help="Cut the guide render and open a review in --out")
    pilot.add_argument("--source", type=Path, required=True)
    pilot.add_argument("--critical-start-frame", type=int, required=True)
    begin = commands.add_parser("init", help="Open a review for an existing pilot")
    begin.add_argument("--pilot", type=Path, required=True)
    for action in (pilot, begin):
        action.add_argument("--plan", type=Path, required=True)
        action.add_argument("--out", type=Path, required=True, help="Directory for pilot, JSON file for init")
        action.add_argument("--input", action="append", default=[], help="Additional input, e.g. alternative=b.mp4")
    add = commands.add_parser("record", help="Attach one independent report")
    add.add_argument("--role", required=True, choices=ROLES)
    add.add_argument("--report", type=Path, required=True)
    decide = commands.add_parser("approve", help="Record the authorized editor's pilot choice")
    decide.add_argument("--by", required=True)
    decide.add_argument("--reason", required=True)
    verify = commands.add_parser("check", help="Verify approval and rehash the inputs")
    for action in (add, decide, verify):
        action.add_argument("--review", type=Path, required=True)
    args = parser.parse_args()
    try:
        if args.command == "pilot":
            data = build_pilot(args.plan, args.source, args.out, args.critical_start_frame,
                               extra_inputs(args.input))
        elif args.command == "init":
            data = init(args.plan, args.pilot, args.out, extra_inputs(args.input))
        elif args.command == "record":
            data = record(args.review, args.role, read_json(args.report))
        elif args.command == "approve":
            data = approve(args.review, args.by, args.reason)
        else:
            data = check(args.review)
        print(json.dumps({k: data[k] for k in ("status", "revision", "selected")}))
    except (OSError, ValueError, ZeroDivisionError, KeyError) as exc:
        print(f"review: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
