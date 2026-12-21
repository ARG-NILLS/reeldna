"""Turn an approved, frame-based brief into brand notes and three controlled cuts."""

import argparse
import hashlib
import json
import os
import re
import sys
import tempfile
from pathlib import Path, PureWindowsPath
import profiles

LABELS = "ABC"


def digest(data):
    raw = json.dumps(data, sort_keys=True, ensure_ascii=False, allow_nan=False)
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()


def read_json(path):
    data = json.loads(Path(path).read_text(encoding="utf-8-sig"))
    if not isinstance(data, dict):
        raise ValueError(f"{path} must contain a JSON object")
    return data


def write_file(path, content):
    """Publish a complete file even if a review is interrupted mid-write."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    if not isinstance(content, str):
        content = json.dumps(content, indent=2, ensure_ascii=False, allow_nan=False) + "\n"
    with tempfile.NamedTemporaryFile("w", encoding="utf-8", dir=path.parent, delete=False) as tmp:
        tmp.write(content)
    try:
        os.replace(tmp.name, path)
    finally:
        Path(tmp.name).unlink(missing_ok=True)


def required(value, field):
    if not isinstance(value, str) or not value.strip() or "\n" in value or "\r" in value:
        raise ValueError(f"{field} needs one line of text")
    return value


def validate_brand(brand):
    if not isinstance(brand, dict):
        raise ValueError("brand must be an object")
    required(brand.get("voice"), "brand.voice")
    for key in ("colors", "fonts", "assets"):
        values = brand.get(key)
        if not isinstance(values, list) or (key != "assets" and not values):
            raise ValueError(f"brand.{key} needs a list")
        for value in values:
            required(value, f"brand.{key}")
            if key == "colors" and not re.fullmatch(r"#[0-9a-fA-F]{6}", value):
                raise ValueError("Use #RRGGBB brand colors")
            if key == "assets":
                asset = PureWindowsPath(value)
                if asset.anchor or ".." in asset.parts or ":" in value or not asset.name:
                    raise ValueError("Brand assets must be relative project paths")


def validate_shots(shots, fps):
    if type(fps) is not int or fps < 1:
        raise ValueError("fps must be a positive integer")
    if not isinstance(shots, list) or len(shots) < 2:
        raise ValueError("Provide an opening followed by a fixed body")
    seen = set()
    boundary = 0
    for i, shot in enumerate(shots):
        if not isinstance(shot, dict):
            raise ValueError(f"Invalid shot at index {i}")
        for field in ("id", "copy", "action", "information", "framing", "camera", "proof"):
            required(shot.get(field), f"shots[{i}].{field}")
        if shot["id"] in seen:
            raise ValueError(f"Duplicate shot {shot['id']}")
        seen.add(shot["id"])
        if shot.get("medium") not in ("html", "svg", "footage"):
            raise ValueError("medium must be html, svg or footage")
        if type(shot.get("candidate_3d", False)) is not bool:
            raise ValueError("candidate_3d must be boolean")
        start, end = shot.get("start_frame"), shot.get("end_frame")
        if type(start) is not int or type(end) is not int or start != boundary or end <= start:
            raise ValueError(f"Invalid interval, gap or overlap at {shot['id']}")
        if i == 0 and end != 3 * fps:
            raise ValueError("The opening must last exactly three seconds")
        anchors = shot.get("anchors")
        if not isinstance(anchors, dict) or not anchors:
            raise ValueError(f"Missing word/event anchors in {shot['id']}")
        for name, frame in anchors.items():
            required(name, "Anchor name")
            if type(frame) is not int or not start <= frame < end:
                raise ValueError(f"Anchor {name} outside {shot['id']}")
        boundary = end
    return boundary


def validate_plan(plan):
    required(plan.get("title"), "title")
    validate_brand(plan.get("brand"))
    count = validate_shots(plan.get("shots"), plan.get("fps"))
    if plan.get("frame_count") != count or plan.get("selected") not in tuple(LABELS):
        raise ValueError("Invalid frame_count or opening selection")
    if plan.get("body_sha256") != digest(plan["shots"][1:]):
        raise ValueError("Body changed after planning. Regenerate from the approved brief")


def build_variants(brief):
    selected, openings = brief.get("selected"), brief.get("openings")
    if selected not in tuple(LABELS) or not isinstance(openings, list) or len(openings) != 3:
        raise ValueError("Select A, B or C from exactly three openings")
    for title in openings:
        required(title, "Opening")
    if len({title.strip().casefold() for title in openings}) != 3:
        raise ValueError("Openings must be distinct")
    shots, fps = brief.get("shots"), brief.get("fps")
    duration = validate_shots(shots, fps)
    if shots[0]["copy"] != openings[LABELS.index(selected)]:
        raise ValueError("Selected opening conflicts with approved copy")
    plan = {
        "schema_version": 1, "title": brief.get("title"), "brand": profiles.defaults(brief.get("brand")),
        "fps": fps, "frame_count": duration, "body_sha256": digest(shots[1:]),
    }
    for field in ("language", "selection_reason"):
        if field in brief:
            plan[field] = required(brief[field], field)
    narrative = brief.get("narrative")
    if narrative is not None:
        if not isinstance(narrative, dict):
            raise ValueError("narrative must be an object")
        plan["narrative"] = {k: required(narrative.get(k), f"narrative.{k}") for k in
                             ("question", "problem", "withheld", "demonstration", "close")}
    variants = {}
    for label, title in zip(LABELS, openings):
        cut = dict(plan, selected=label, shots=[dict(shots[0], copy=title), *shots[1:]])
        validate_plan(cut)
        variants[label] = cut
    return variants


def motion_notes(plan, visual=None):
    brand = plan["brand"]
    assets = "\n".join(f"- {asset}" for asset in brand["assets"]) or "No assets declared."
    review = ""
    if visual and visual["status"] == "selected":
        review = (
            "\n## Visual Craft Workflow\n\n"
            "Use the installed guides for hierarchy, motion and pilot review. Keep the approved brand and timing. "
            "Check the opening, each action and the closing hold on a phone-sized silent preview. "
            "Use visual_craft.review_frames in analysis/tool_plan.json and record evidence in the style review.\n"
        )
    return (
        f'# {plan["title"]}\n\n'
        'Generated from the approved ReelDNA brief. Edit the source brief and regenerate.\n\n'
        f'## Color\n\n{", ".join(brand["colors"])}\n\n'
        f'## Typography\n\n{", ".join(brand["fonts"])}\n\n'
        f'## Voice\n\n{brand["voice"]}\n\n'
        f'## Local assets\n\n{assets}\n\n'
        '## Motion\n\nUse the project timeline for playback and shot_plan.json for '
        'the approved action, framing, camera and visual proof of each shot.\n'
        f'{review}'
    )


def generate(brief, out, visual=None):
    variants = build_variants(brief)
    chosen = variants[brief["selected"]]
    for label, variant in variants.items():
        write_file(out / "variants" / (label + ".json"), variant)
    write_file(out / "MOTION.md", motion_notes(chosen, visual))
    write_file(out / "shot_plan.json", chosen)
    return chosen


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("brief", type=Path)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--project", type=Path, help="Existing production folder (default: brief directory)")
    args = parser.parse_args()
    try:
        outputs = ["shot_plan.json", "MOTION.md", "analysis/tool_plan.json"] + [f"variants/{k}.json" for k in LABELS]
        if args.brief.resolve() in {(args.out / name).resolve() for name in outputs}:
            raise ValueError("Keep the source brief separate from generated files")
        from route import plan as choose_tools

        brief = read_json(args.brief)
        selection = choose_tools(brief, args.project or args.brief.parent)
        plan = generate(brief, args.out, selection["visual_craft"])
        write_file(args.out / "analysis/tool_plan.json", selection)
        print(json.dumps({"selected": plan["selected"], "body_sha256": plan["body_sha256"]}))
    except (OSError, ValueError) as exc:
        print(f"direction: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
