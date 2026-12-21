#!/usr/bin/env python3
"""Local, advisory shot measurements. Source material stays in the analysis workspace."""
import argparse
from bisect import bisect_right
from collections import Counter
from dataclasses import dataclass
from fractions import Fraction
import hashlib
import json
import math
from pathlib import Path
import subprocess

import cv2 as cv
import numpy as np


def digest(path):
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


@dataclass
class Video:
    path: Path
    sha256: str
    size: tuple
    clock: str
    pts: list
    times: list  # Presentation times relative to the first video frame plus the exclusive end.

    @classmethod
    def open(cls, name):
        path = Path(name).resolve(strict=True)
        if not path.is_file():
            raise ValueError(f"Expected a local file: {path}")
        probe = subprocess.check_output([
            "ffprobe", "-v", "error", "-select_streams", "v:0", "-of", "json",
            "-show_entries", "stream=width,height,time_base,duration_ts:stream_side_data=rotation:"
            "frame=best_effort_timestamp,duration,pkt_duration", str(path)])
        info = json.loads(probe)
        frames = info.get("frames", [])
        if not frames or any("best_effort_timestamp" not in f for f in frames):
            raise ValueError(f"Missing video or presentation timestamps in {path.name}")
        track = info["streams"][0]
        pts = [int(f["best_effort_timestamp"]) for f in frames]
        if any(x >= y for x, y in zip(pts, pts[1:])):
            raise ValueError(f"Non-increasing timestamps in {path.name}")
        last = frames[-1]
        tail = int(last.get("duration") or last.get("pkt_duration") or 0)
        span = pts[-1] - pts[0] + tail if tail > 0 else int(track.get("duration_ts", 0))
        if span <= pts[-1] - pts[0]:
            raise ValueError(f"Cannot measure final frame duration in {path.name}")
        tick = Fraction(track["time_base"])
        times = [float((p - pts[0]) * tick) for p in pts] + [float(span * tick)]
        size = (track["width"], track["height"])
        if any(item.get("rotation", 0) % 180 for item in track.get("side_data_list", [])):
            size = size[::-1]
        return cls(path, digest(path), size, str(tick), pts, times)

    def locate(self, t):
        if not 0 <= t < self.times[-1]:
            raise ValueError(f"Time {t} outside [0, {self.times[-1]}) in {self.path.name}")
        return bisect_right(self.times, t) - 1

    def frames(self, long_side):
        # Decode in presentation order. No fps conversion, frame interpolation or keyframe seek.
        w, h = [max(1, round(n * long_side / max(self.size))) for n in self.size]
        args = ["ffmpeg", "-nostdin", "-v", "error", "-xerror", "-threads", "2",
                "-i", str(self.path), "-map", "0:v:0", "-vf", f"scale={w}:{h}:flags=area",
                "-vsync", "0", "-pix_fmt", "bgr24", "-f", "rawvideo", "pipe:1"]
        with subprocess.Popen(args, stdout=subprocess.PIPE) as proc:
            try:
                for index in range(len(self.pts)):
                    data = proc.stdout.read(w * h * 3)
                    if len(data) != w * h * 3:
                        raise ValueError(f"Truncated video {self.path.name} at frame {index}")
                    yield index, np.frombuffer(data, np.uint8).reshape(h, w, 3)
                if proc.stdout.read(1) or proc.wait():
                    raise ValueError(f"Decoder and probe disagree for {self.path.name}")
            finally:
                if proc.poll() is None:
                    proc.kill()


def text_candidates(gray):
    """Estimate repeated, baseline-aligned glyph heights. Font identity needs a human."""
    h, w = gray.shape
    _, mask = cv.threshold(gray, 0, 255, cv.THRESH_OTSU)
    heights = []
    for binary in (mask, cv.bitwise_not(mask)):
        boxes = cv.connectedComponentsWithStats(binary, 8)[2][1:]
        x, y, width, height, area = boxes.T
        keep = ((height >= 6) & (height < .19*h) & (width < .18*w)
                & (width < 1.6*height) & (area > .10*height*width))
        boxes = boxes[keep]
        if not 3 <= len(boxes) <= 200:
            continue
        baseline = boxes[:, 1] + boxes[:, 3]
        for a, y0, _, b, _ in boxes:
            peers = ((abs(baseline - (y0+b)) < .22*b)
                     & (abs(boxes[:, 3] - b) < .26*b) & (abs(boxes[:, 0] - a) < 5*b))
            if peers.sum() >= 3:
                heights.append(int(b))
    return heights


def appearance(frame, gray):
    pixels = cv.resize(frame, (40, 40), interpolation=cv.INTER_AREA).reshape(-1, 3)
    keys = (pixels.astype(np.int32) // 32) @ [1, 8, 64]
    counts = np.bincount(keys, minlength=512)
    # Preserve actual color averages within each bin instead of returning the bin center.
    bins = [np.bincount(keys, c, minlength=512) for c in pixels.T[::-1]]
    return (np.stack([counts, *bins]), float(gray.std()),
            float(cv.Laplacian(gray, cv.CV_32F).var()), text_candidates(gray))


def style(samples):
    bins, contrast, texture, glyphs = zip(*samples)
    hist = np.sum(bins, axis=0)
    palette = []
    for k in np.argsort(-hist[0])[:5]:
        if hist[0, k]:
            rgb = np.rint(hist[1:, k] / hist[0, k]).astype(int)
            palette.append({"rgb": "#%02X%02X%02X" % tuple(rgb),
                            "share": round(float(hist[0, k] / hist[0].sum()), 4)})
    rgb = hist[1:] / np.maximum(1, hist[0])
    accent = int(np.argmax(hist[0] * (np.ptp(rgb, axis=0) > 64)))
    accent_hex = ("#%02X%02X%02X" % tuple(np.rint(rgb[:, accent]).astype(int))
                  if np.ptp(rgb[:, accent]) > 64 else None)
    heights = [v for group in glyphs for v in group]
    return {"samples": len(samples), "palette": palette, "saturated_candidate": accent_hex,
            "contrast_luma_std": round(float(np.median(contrast)), 3),
            "texture_laplacian_var": round(float(np.median(texture)), 3),
            "typography": {"confidence": "low" if heights else "unknown", "font": None,
                           "candidate_height_px": float(np.median(heights)) if heights else None,
                           "frames_with_candidates": sum(bool(g) for g in glyphs)}}


def evidence(points, shape):
    h, w = shape
    if len(points) < 3:
        return 0, 0
    coverage = cv.contourArea(cv.convexHull(points)) / (w*h)
    x, y = (points / (w, h)).T
    outer = sum((x.min() < .18, x.max() > .82, y.min() < .18, y.max() > .82))
    return round(coverage, 4), int(outer)


def motion(before, after):
    """Estimate image motion. Require broad support before attributing motion to the view."""
    h, w = before.shape
    row = {"kind": "unknown", "confidence": 0., "tracks": 0, "reason": "insufficient_tracks"}
    start = cv.goodFeaturesToTrack(before, 280, .014, 6, blockSize=5)
    if start is None or len(start) < 10:
        return row
    settings = dict(winSize=(15, 15), maxLevel=3)
    end, ok, err = cv.calcOpticalFlowPyrLK(before, after, start, None, **settings)
    back, valid, _ = cv.calcOpticalFlowPyrLK(after, before, end, None, **settings)
    keep = ((ok & valid).ravel().astype(bool) & (err.ravel() < 33)
            & (np.linalg.norm((back-start).reshape(-1, 2), axis=1) < 1.25))
    a, b = start[keep, 0], end[keep, 0]
    row["tracks"] = len(a)
    if len(a) < 10:
        return row
    matrix, flags = cv.estimateAffinePartial2D(a, b, method=cv.RANSAC,
                                              ransacReprojThreshold=1.15, maxIters=500)
    if matrix is None:
        row["reason"] = "no_consensus"
        return row
    # A well-distributed stationary background outweighs a single dominant moving cluster.
    still = np.linalg.norm(b-a, axis=1) < .38
    area, edges = evidence(a[still], before.shape)
    inliers = flags.ravel().astype(bool)
    if still.sum() >= 12 and area > .3 and edges >= 3 and inliers[still].mean() < .5:
        matrix = np.eye(2, 3)
        inliers = still
    area, edges = evidence(a[inliers], before.shape)
    support = float(inliers.mean())
    row.update(coverage=area, edge_support=edges, consensus=round(support, 4))
    if support < .45 or area < .19 or edges < 3:
        # A static title on blank margins can be visibly unchanged with sparse edge support.
        # Never extrapolate a camera trajectory from those central features alone.
        if still.mean() >= .98 and float(cv.absdiff(before, after).mean()) < .3:
            row.update(kind="fixed", confidence=.4, reason="stable_pixels_limited_coverage")
            return row
        row["reason"] = "ambiguous_background"
        return row
    scale = float(np.linalg.norm(matrix[:, 0]))
    angle = math.degrees(math.atan2(matrix[1, 0], matrix[0, 0]))
    shift = matrix @ [w/2, h/2, 1] - [w/2, h/2]
    residual = b - a @ matrix[:, :2].T - matrix[:, 2]
    lengths = np.linalg.norm(residual, axis=1)
    moving = lengths > .85
    row.update(dx_px=round(float(shift[0]), 4), dy_px=round(float(shift[1]), 4),
               scale=round(scale, 6), angle_deg=round(angle, 4),
               residual_p90_px=round(float(np.percentile(lengths, 90)), 4),
               moving_tracks=int(moving.sum()))
    # Seek a coherent local cluster in motion space. Reject unrelated optical-flow outliers.
    if moving.sum() >= 4:
        flow = residual[moving]
        votes = np.linalg.norm(flow[:, None, :] - flow, axis=2) < 1.3
        cluster = votes[np.argmax(votes.sum(axis=1))]
        if cluster.sum() >= max(4, .025*len(a)):
            local = a[moving][cluster]
            row["local"] = {"xy_px": np.median(local, axis=0).round(2).tolist(),
                            "delta_px": np.median(flow[cluster], axis=0).round(3).tolist(),
                            "tracks": int(cluster.sum())}
    if abs(scale - 1) >= .002:
        kind = "zoom"
    elif np.linalg.norm(shift) >= .45 or abs(angle) >= .13:
        kind = "camera"
    elif "local" in row:
        kind = "object"
    else:
        kind = "fixed"
    row.pop("reason")
    row.update(kind=kind, confidence=round(min(1., area/.55, len(a)/40) * support, 3))
    return row


def detect_events(rows, previews, times):
    """Test for a short brightness excursion and return before interpreting a discontinuity."""
    lumas = [float(x.mean()) for x in previews]
    events = []
    i = 1
    while i < len(rows):
        row = rows[i]
        jump = lumas[i] - lumas[i-1]
        if abs(jump) > 36:
            for j in range(i+1, len(rows)):
                if times[j] - times[i] > .16:
                    break
                distance = float(cv.absdiff(previews[j], previews[i-1]).mean())
                if abs(lumas[j]-lumas[i-1]) < 16 and distance < 24:
                    for k in range(i, j+1):
                        rows[k].update(kind="flash", confidence=.85, reason="brightness_return")
                    events.append({"kind": "flash", "frame": i, "return_frame": j,
                                   "start_s": times[i], "end_s": times[j], "confidence": .85})
                    i = j
                    break
        # Fast, high-contrast scaling can change most pixels while retaining strong tracks.
        if row["kind"] != "flash" and row["mad"] > 27 and row.get("consensus", 0.) < .30:
            row.update(kind="cut", confidence=.8, reason="visual_discontinuity")
            events.append({"kind": "cut", "frame": i, "start_s": times[i], "confidence": .8})
        i += 1
    return events


def recipe(rows, times, first, stop):
    group = rows[first:stop]
    kind = group[0]["kind"]
    layer = {"camera": "global", "zoom": "global", "object": "local",
             "fixed": "background", "flash": "transition"}.get(kind, "unknown")
    result = {"first_frame": first, "end_frame": stop, "start_s": times[first-1],
              "end_s": times[stop-1], "duration_s": round(times[stop-1] - times[first-1], 8),
              "layer": layer, "kind": kind,
              "confidence": round(float(np.median([g["confidence"] for g in group])), 3)}
    if kind in ("unknown", "flash"):
        result["reason"] = group[0].get("reason")
        return result
    anchor = np.array(group[0]["local"]["xy_px"] if layer == "local" else [0., 0.])
    points = [[times[first-1], *anchor.tolist(), 1., 0.]]
    zoom, angle = 1., 0.
    for i in range(first, stop):
        r = rows[i]
        if layer == "local":
            anchor += r["local"]["delta_px"]
        elif kind != "fixed":
            rotation = math.radians(r["angle_deg"])
            c, s = math.cos(rotation), math.sin(rotation)
            anchor = r["scale"] * (np.array([[c, -s], [s, c]]) @ anchor) + [r["dx_px"], r["dy_px"]]
            zoom *= r["scale"]
            angle += r["angle_deg"]
        points.append([times[i], *anchor.round(3).tolist(), round(zoom, 5), round(angle, 3)])
    curve = "unknown"
    if kind == "fixed":
        curve = "constant"
    elif len(points) >= 5:
        data = np.array(points)
        velocity = np.diff(data[:, 1:], axis=0) * [1., 1., 150., 2.5]
        speed = np.linalg.norm(velocity, axis=1) / np.diff(data[:, 0])
        head, mid, tail = (np.median(v) for v in np.array_split(speed, 3))
        if mid > 1.35 * max(head, tail):
            curve = "ease-in-out"
        elif tail > 1.35 * head:
            curve = "ease-in"
        elif head > 1.35 * tail:
            curve = "ease-out"
        else:
            curve = "linear"
    indices = np.linspace(0, len(points)-1, min(9, len(points)), dtype=int)
    result.update(start=points[0], end=points[-1], trajectory=[points[i] for i in indices],
                  approximate_curve=curve)
    return result


def analyze(video):
    rows, previews, samples, thumbs = [], [], {}, {}
    prior = None
    next_sample = 0.
    for i, frame in video.frames(432):
        gray = cv.cvtColor(frame, cv.COLOR_BGR2GRAY)
        previews.append(cv.resize(gray, (40, 40), interpolation=cv.INTER_AREA))
        row = motion(prior, gray) if i else {"kind": "initial", "confidence": 0.}
        mad = float(cv.absdiff(prior, gray).mean()) if i else 0.
        row.update(frame=i, pts=video.pts[i], time_s=video.times[i], mad=round(mad, 3))
        rows.append(row)
        if (video.times[i] >= next_sample or (mad > 27 and row.get("consensus", 0.) < .30)
                or i == len(video.pts)-1):
            samples[i] = appearance(frame, gray)
            next_sample = video.times[i] + .25
        if i in samples or mad > 27:
            thumbs[i] = cv.resize(frame, (gray.shape[1]//2, gray.shape[0]//2), interpolation=cv.INTER_AREA)
        prior = gray
    events = detect_events(rows, previews, video.times)
    boundaries = [0] + [e["frame"] for e in events if e["kind"] == "cut"] + [len(rows)]
    shots = []
    for a, b in zip(boundaries, boundaries[1:]):
        actions = []
        first = a+1
        for i in range(a+2, b+1):
            if i == b or rows[i]["kind"] != rows[first]["kind"]:
                actions.append(recipe(rows, video.times, first, i))
                first = i
        shots.append({"first_frame": a, "end_frame": b, "start_s": video.times[a],
                      "end_s": video.times[b], "actions": actions,
                      "style": style([v for i, v in samples.items() if a <= i < b])})
    counts = Counter(r["kind"] for r in rows[1:])
    main = counts.most_common(1)[0][0] if counts else "unknown"
    if events:
        main = "cut" if len(boundaries) > 2 else "flash"
    source = {"file": video.path.name, "sha256": video.sha256, "source_size": list(video.size),
              "analysis_size": [gray.shape[1], gray.shape[0]], "time_base": video.clock,
              "frame_count": len(rows), "duration_s": video.times[-1], "classification": main,
              "counts": dict(counts), "events": events, "shots": shots,
              "style": style(list(samples.values())), "frames": rows}
    selected = set(boundaries[:-1]) | {len(rows)-1} | {e["frame"] for e in events}
    next_time = 0.
    for i in thumbs:
        if video.times[i] >= next_time:
            selected.add(i)
            next_time = video.times[i] + (.5 if video.times[i] < 3 else 1.)
    return source, [(i, thumbs[i]) for i in sorted(selected)]


def tile(frame, label, width, height):
    panel = np.full((height+26, width, 3), 25, dtype=np.uint8)
    h, w = frame.shape[:2]
    ratio = min((width-4)/w, height/h)
    dx, dy = round(w*ratio), round(h*ratio)
    left, top = (width-dx)//2, (height-dy)//2
    panel[top:top+dy, left:left+dx] = cv.resize(frame, (dx, dy), interpolation=cv.INTER_AREA)
    cv.putText(panel, label, (5, height+17), cv.FONT_HERSHEY_SIMPLEX, .4, (239, 239, 239), 1, cv.LINE_AA)
    return panel


def save_grid(path, tiles, columns):
    blank = np.zeros_like(tiles[0])
    padded = tiles + [blank] * (-len(tiles) % columns)
    sheet = np.vstack([np.hstack(padded[i:i+columns]) for i in range(0, len(padded), columns)])
    ok, png = cv.imencode(".png", sheet)
    if not ok:
        raise ValueError("Cannot encode contact sheet")
    path.write_bytes(png.tobytes())


def compare(videos, pairs, path):
    """Compare annotated instants using the visible frame at each specified presentation time."""
    labels = ["reference", "pilot", "previous"][:len(videos)]
    planned = []
    for spec in pairs:
        name, *times = spec.split(":")
        if not name or len(times) != len(videos):
            raise ValueError("Use label:reference_seconds:pilot_seconds[:previous_seconds]")
        offsets = [float(value) for value in times]
        indices = [v.locate(t) for v, t in zip(videos, offsets)]
        planned.append((name, offsets, indices))
    frames = []
    for j, video in enumerate(videos):
        targets = {p[2][j] for p in planned}
        frames.append({i: f for i, f in video.frames(576) if i in targets})
    tiles, results = [], []
    for name, offsets, indices in planned:
        images = [f[i] for f, i in zip(frames, indices)]
        row = {"label": name, "review": "pending"}
        for label, video, image, offset, i in zip(labels, videos, images, offsets, indices):
            row[label] = {"requested_s": offset, "frame": i, "time_s": video.times[i],
                          "pts": video.pts[i]}
            tiles.append(tile(image, f"{name} / {label}  #{i}  {video.times[i]:.3f}s", 330, 576))
        for j, label in enumerate(labels[1:], 1):
            # Geometric mismatch is explicit. Resizing to hide aspect changes distorts the signal.
            row[label]["rgb_mad_vs_reference"] = (
                round(float(cv.absdiff(images[0], images[j]).mean()), 3)
                if images[0].shape == images[j].shape else None)
        if len(videos) == 3:
            current = row["pilot"]["rgb_mad_vs_reference"]
            previous = row["previous"]["rgb_mad_vs_reference"]
            row["change_in_mad"] = (round(current-previous, 3)
                                    if current is not None and previous is not None else None)
        results.append(row)
    save_grid(path, tiles, len(videos))
    return {"inputs": {k: {"file": v.path.name, "sha256": v.sha256, "time_base": v.clock}
                       for k, v in zip(labels, videos)}, "pairs": results}


def run(sources, out, pilot=None, pairs=None, previous=None):
    if len(sources) not in (1, 3):
        raise ValueError("Supply one reference or three distinct references")
    if bool(pilot) != bool(pairs) or (previous and not pilot):
        raise ValueError("--pilot and --pairs are required together, also with --previous")
    videos = [Video.open(p) for p in sources]
    if len({v.sha256 for v in videos}) != len(videos):
        raise ValueError("Duplicate references cannot establish variation")
    out = Path(out)
    out.mkdir(exist_ok=True, parents=True)
    results, contacts = [], []
    for j, video in enumerate(videos, 1):
        result, samples = analyze(video)
        results.append(result)
        contacts.extend(tile(img, f"R{j} #{i} {video.times[i]:.3f}s", 145, 216) for i, img in samples)
    report = {"schema_version": 1, "mode": "advisory",
              "reference_confidence": "limited" if len(videos) == 1 else "check_coherence",
              "brand_decisions": [], "sources": results,
              "versions": {"opencv": cv.__version__, "numpy": np.__version__,
                           "ffmpeg": subprocess.check_output(["ffmpeg", "-version"], text=True).splitlines()[0]}}
    if len(videos) == 3:
        values = {"contrast_luma_std": [], "texture_laplacian_var": [], "cuts_per_s": []}
        for r in results:
            for field in values:
                value = (r["counts"].get("cut", 0) / r["duration_s"]
                         if field == "cuts_per_s" else r["style"][field])
                values[field].append(value)
        report["variation"] = {k: {"min": min(v), "median": float(np.median(v)), "max": max(v)}
                               for k, v in values.items()}
    if pilot:
        clips = [videos[0], Video.open(pilot)]
        if previous:
            clips.append(Video.open(previous))
        report["comparison"] = compare(clips, pairs, out / "pairs.png")
    save_grid(out / "contact.png", contacts, min(7, len(contacts)))
    (out / "motion.json").write_text(json.dumps(report, ensure_ascii=False, allow_nan=False, indent=2)
                                      + "\n", encoding="utf-8")
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("sources", nargs="+", type=Path, metavar="REFERENCE")
    parser.add_argument("--out", type=Path, required=True, help="Private analysis directory")
    parser.add_argument("--pilot", type=Path)
    parser.add_argument("--previous", type=Path)
    parser.add_argument("--pairs", nargs="+", metavar="NAME:REF_S:PILOT_S[:PREVIOUS_S]")
    args = parser.parse_args()
    try:
        report = run(**vars(args))
    except (OSError, ValueError, subprocess.CalledProcessError, cv.error) as exc:
        parser.error(str(exc))
    for source in report["sources"]:
        print(source["file"], source["frame_count"], "frames,", len(source["shots"]),
              "shots,", source["counts"])
    print(args.out / "motion.json")


if __name__ == "__main__":
    main()
