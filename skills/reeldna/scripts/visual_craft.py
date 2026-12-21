"""Read the optional Visual Craft guides locally. Never execute another skill."""

import os
from pathlib import Path
import re
import sys


NAME = "visual-craft-workflow"
GUIDES = ("references/visual-direction.md", "references/motion.md", "references/quality-review.md")


def skill_roots():
    """Use known user installs only. Never accept a location from a brief or project."""
    for variable in ("CODEX_HOME", "CLAUDE_CONFIG_DIR", "CLAUDE_HOME", "ULTRON_HUB"):
        path = os.environ.get(variable)
        if path and Path(path).is_absolute():
            root = Path(path) / "skills"
            yield root / "frontend-design" if variable == "ULTRON_HUB" else root
    try:
        home = Path.home()
    except RuntimeError:
        return
    if not home.is_absolute():
        return
    for folder in (".agents", ".codex", ".claude", ".cursor", ".gemini", ".hermes"):
        yield home / folder / "skills"


def read_guide(folder, relative):
    try:
        path = (folder / relative).resolve(strict=True)
        if not path.is_relative_to(folder) or not path.is_file():
            return ""
        with path.open("rb") as stream:
            data = stream.read(131073)
        if len(data) > 131072 or b"\0" in data:
            return ""
        return data.decode("utf-8-sig").replace("\r\n", "\n").strip()
    except (OSError, UnicodeError, RuntimeError):
        return ""


def load_guides():
    for root in skill_roots():
        try:
            folder = (root / NAME).resolve(strict=True)
        except (OSError, RuntimeError):
            continue
        entry = read_guide(folder, "SKILL.md")
        front, _, body = entry.partition("\n---\n")
        if not front.startswith("---\n") or not body.strip():
            continue
        names = re.findall(r"^name:[ \t]*(.*)$", front, re.M)
        if len(names) != 1 or names[0].strip() not in (NAME, f'"{NAME}"', f"'{NAME}'"):
            continue
        guides = {"SKILL.md": entry}
        for relative in GUIDES:
            text = read_guide(folder, relative)
            if text:
                guides[relative] = text
        return guides
    return {}


def select(enabled, shots):
    if not enabled:
        return {"status": "disabled"}
    guides = load_guides()
    if not guides:
        return {"status": "builtin"}
    # Keep guide text and machine paths out of exportable plans.
    frames = sorted({frame for shot in shots for frame in
                     (shot["start_frame"], *shot["anchors"].values(), shot["end_frame"] - 1)})
    return {"status": "selected", "guides": list(guides), "review_frames": frames}


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    guides = load_guides()
    if not guides:
        print("Use ReelDNA's built-in visual direction.")
    for name, text in guides.items():
        print(f"## {NAME}/{name}\n\n{text}\n")
