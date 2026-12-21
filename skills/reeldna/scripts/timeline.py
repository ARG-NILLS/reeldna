"""Frame-based source/output map. Scenes use half-open intervals [start, end)."""
import argparse
import hashlib
import json
import math
import os
import subprocess
import sys
import wave
from pathlib import Path


def require(condition, message):
    if not condition:
        raise ValueError(message)


def sha256(path):
    digest = hashlib.sha256()
    with Path(path).open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def wav_metadata(path):
    """Read the saved file, including float WAVs unsupported by Python's wave module."""
    path = Path(path)
    require(path.suffix.lower() == ".wav", "expected a WAV")
    try:
        with wave.open(str(path), "rb") as wav:
            samples = wav.getnframes()
            width = wav.getnchannels() * wav.getsampwidth()
            require(len(wav.readframes(samples)) == width * samples, f"truncated WAV {path.name}")
            duration = samples / wav.getframerate()
    except wave.Error:
        p = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=format_name,duration",
                            "-of", "json", str(path.resolve())], capture_output=True, text=True)
        require(p.returncode == 0, f"unreadable WAV {path.name}")
        fmt = json.loads(p.stdout)["format"]
        require(fmt["format_name"] == "wav", f"invalid WAV {path.name}")
        duration = float(fmt["duration"])
    require(duration > 0 and math.isfinite(duration), f"empty WAV {path.name}")
    return {"duration_s": duration, "sha256": sha256(path)}


def validate_take(line, lang, root):
    require(line.get("passed") is True and line.get("chosen", {}).get("verdict", "ok") == "ok",
            f"unapproved take: {line['id']}")
    require(line.get("permission") in ("own", "authorized"), f"missing voice permission: {line['id']}")
    require(line.get("lang") == lang and isinstance(line.get("text"), str) and line["text"].strip(),
            f"missing transcript or wrong language: {line['id']}")
    saved = wav_metadata(Path(root) / line["file"])
    require(saved["sha256"] == line.get("sha256") and abs(saved["duration_s"] - line["duration_s"]) < 1e-6,
            f"changed WAV: {line['id']}")


def unique_ids(items):
    ids = [v["id"] for v in items]
    require(len(ids) == len(set(ids)) and all(isinstance(s, str) and s.strip() for s in ids),
            "duplicate or empty ID")
    return ids


def frame(seconds, fps):
    return math.floor(seconds * fps + 0.5)


def coverage(scenes, fps, total=None):
    """Check existing second-based HTML timing before any rounding or repair."""
    cursor = 0
    for scene in scenes:
        start = math.ceil(scene["start"] * fps - 1e-7)
        end = math.ceil((scene["start"] + scene["duration"]) * fps - 1e-7)
        require(start == cursor, f"{'gap' if start > cursor else 'overlap'} at frame {min(start, cursor)}")
        require(end > start, f"empty scene: {scene['id']}")
        cursor = end
    require(total is None or cursor == total, f"incorrect end frame {cursor}")
    return cursor


def warp(scenes, source_s, fps):
    for scene in scenes:
        start, end = scene["source_start_s"], scene["source_end_s"]
        if start - 1e-8 <= source_s <= end + 1e-8:
            progress = (source_s - start) / (end - start)
            return frame(scene["start_frame"] + progress * scene["duration_frames"], 1) / fps
    raise ValueError(f"source event outside timeline: {source_s}")


def build(plan, root=Path("."), output_root=None):
    """Measure each line, stretch its contiguous group and quantize each shared boundary once."""
    root = Path(root)
    output_root = root if output_root is None else Path(output_root)
    fps, lang, scenes = plan["fps"], plan["lang"], plan["scenes"]
    require(type(fps) is int and fps > 0 and scenes and isinstance(lang, str) and lang.strip(),
            "language, positive integer fps and scenes required")
    coverage(scenes, fps)
    ids = unique_ids(scenes)
    lines = [dict(item) for item in plan.get("lines", [])]
    unique_ids(lines)
    lead, breath, tail = (plan.get(k, d) for k, d in (("lead_s", 0.1), ("breath_s", 0.3), ("tail_s", 1.3)))
    require(min(lead, breath, tail) >= 0, "negative voice padding")
    factors = {}
    previous_end = 0
    for line in lines:
        group = line["scenes"]
        require(isinstance(group, list) and group and isinstance(line["text"], str) and line["text"].strip(),
                "expected scene group and voice transcript")
        start = ids.index(group[0])
        end = start + len(group)
        require(start >= previous_end and ids[start:end] == group, f"noncontiguous group: {line['id']}")
        previous_end = end
        file = (root / line["file"]).resolve()
        saved = wav_metadata(file)
        if line.get("sha256") and line["sha256"] != saved["sha256"]:
            line["passed"] = False
        line.update(saved, file=Path(os.path.relpath(file, output_root)).as_posix())
        line.setdefault("lang", lang)
        line.setdefault("permission", "pending")
        line.setdefault("passed", False)
        old = sum(s["duration"] for s in scenes[start:end])
        need = lead + line["duration_s"] + breath + (tail if end == len(ids) else 0)
        for sid in group:
            factors[sid] = max(1.0, need / old)
    output = []
    cursor, clock = 0, 0.0
    for scene in scenes:
        sid = scene["id"]
        clock += scene["duration"] * factors.get(sid, 1.0)
        end = frame(clock, fps)
        output.append(dict(id=sid, source_start_s=scene["start"],
                           source_end_s=scene["start"] + scene["duration"], start_frame=cursor,
                           end_frame=end, duration_frames=end - cursor, start=cursor / fps,
                           duration=(end - cursor) / fps))
        cursor = end
    for line in lines:
        line["start_frame"] = output[ids.index(line["scenes"][0])]["start_frame"] + frame(lead, fps)
        line["start"] = line["start_frame"] / fps
    voices = {line["id"]: line for line in lines}
    events = [dict(event) for event in plan.get("events", [])]
    unique_ids(events)
    for event in events:
        require(("line" in event) != ("source_s" in event), "supply one event anchor")
        if "line" in event:
            line = voices[event["line"]]
            require(0 <= event["offset_s"] <= line["duration_s"], "word outside line")
            event["frame"] = line["start_frame"] + frame(event["offset_s"], fps)
            event.setdefault("method", "estimated")
        else:
            event["frame"] = frame(warp(output, event["source_s"], fps), fps)
            event.setdefault("method", "authored")
    result = dict(fps=fps, lang=lang, frames=cursor, scenes=output, lines=lines, events=events,
                  hook_end_frame=min(3 * fps, cursor))
    if lines:
        result["first_line_end_frame"] = lines[0]["start_frame"] + frame(lines[0]["duration_s"], fps)
    check(result)
    return result


def check(doc, delivery=False, root=Path(".")):
    scenes, fps = doc["scenes"], doc["fps"]
    require(type(fps) is int and fps > 0 and scenes and doc["lang"], "invalid timeline")
    ids = unique_ids(scenes)
    cursor = 0
    for scene in scenes:
        require(type(scene["start_frame"]) is int and scene["start_frame"] == cursor, f"gap/overlap at frame {cursor}")
        end = scene["end_frame"]
        require(type(end) is int and end > cursor and scene["duration_frames"] == end - cursor,
                f"invalid scene {scene['id']}")
        require(abs(scene["start"] * fps - cursor) < 1e-6 and
                abs(scene["duration"] * fps - (end - cursor)) < 1e-6, "inconsistent seconds and frames")
        cursor = end
    require(cursor == doc["frames"], "invalid total frames")
    unique_ids(doc["lines"])
    voices = {line["id"]: line for line in doc["lines"]}
    previous = 0
    for line in doc["lines"]:
        if delivery:
            validate_take(line, doc["lang"], root)
        start = line["start_frame"]
        previous_start = scenes[ids.index(line["scenes"][0])]["start_frame"]
        last = scenes[ids.index(line["scenes"][-1])]["end_frame"]
        require(type(start) is int and start >= max(previous, previous_start) and line["duration_s"] > 0 and
                abs(line["start"] * fps - start) < 1e-6, f"overlap or invalid line: {line['id']}")
        previous = start + frame(line["duration_s"], fps)
        require(previous <= last, f"voice exceeds scene group: {line['id']}")
    unique_ids(doc["events"])
    for event in doc["events"]:
        require(type(event["frame"]) is int and 0 <= event["frame"] < cursor, "event out of bounds")
        if "line" in event:
            line = voices[event["line"]]
            require(0 <= event["offset_s"] <= line["duration_s"] and
                    event["frame"] == line["start_frame"] + frame(event["offset_s"], fps),
                    "word event disagrees with line timing")
        if delivery and event.get("critical"):
            require(event.get("method") in ("measured", "recognized", "authored") or event.get("reviewed") is True,
                    f"review estimated critical event: {event['id']}")
    return doc


def main():
    p = argparse.ArgumentParser(description=__doc__)
    commands = p.add_subparsers(dest="cmd", required=True)
    for cmd in ("build", "check"):
        sub = commands.add_parser(cmd)
        sub.add_argument("path", type=Path)
        if cmd == "build":
            sub.add_argument("--out", type=Path, required=True)
        else:
            sub.add_argument("--delivery", action="store_true")
    a = p.parse_args()
    doc = json.loads(a.path.read_text(encoding="utf-8-sig"))
    if a.cmd == "build":
        doc = build(doc, a.path.parent, a.out.parent)
        require(a.path.resolve() != a.out.resolve(), "refusing to overwrite plan")
        a.out.write_text(json.dumps(doc, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    else:
        check(doc, a.delivery, a.path.parent)
    print(f"{doc['lang']}: {doc['frames']} frames, {len(doc['scenes'])} scenes")


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, IndexError, TypeError, KeyError, EOFError, ZeroDivisionError) as exc:
        sys.exit(f"ReelDNA timeline failed: {exc}")
