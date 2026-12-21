"""Load the bundled editing guide or compare protected parts of two local scripts."""

import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import re
import sys


ROOT = Path(__file__).resolve().parents[1] / "references" / "humanizer"
VERSION = "5.0.2"
GUIDE_SHA256 = "c9eeeb780531b412312b4649be974920306daa8676568e1be7ba7fddf33cb5d5"

QUOTES = re.compile(
    r"""«.*?»|“.*?”|(?<!\w)‘.*?’(?!\w)|"[^"]*"|(?<!\w)'.*?'(?!\w)""", re.DOTALL
)
FIGURES = re.compile(
    r"(?:[+\-−]\s*)?(?:(?:US\$|USD|ARS|EUR|[$€£¥])\s*)?"
    r"\d+(?:[.,:/]\d+|[ \u00a0\u202f]\d{3}(?!\d))*"
    r"(?:[-–—]\d+(?:[.,]\d+)*)?"
    r"(?:[ \u00a0\u202f]*(?:[%‰]|°[CF]?|(?:k|m|ms|kg|km|MB|GB|USD|ARS|EUR)\b))?",
    re.IGNORECASE,
)
URLS = re.compile(r"""(?:https?://|www\.)[^\s<>"'“”«»]+""", re.I)


def guide():
    source = (ROOT / "guide.md").read_bytes().replace(b"\r\n", b"\n")
    if hashlib.sha256(source).hexdigest() != GUIDE_SHA256:
        raise ValueError("Bundled guide changed. Restore the matching ReelDNA package.")
    spoken = (ROOT / "spoken.md").read_text(encoding="utf-8")
    return source.decode("utf-8") + "\n\n" + spoken


def selection(stage):
    mode = "edit" if stage == "draft" else "preserve"
    if mode == "edit":
        guide()  # Check the local resource before asking the agent to apply it.
    return {"mode": mode, "version": VERSION, "guide": "references/humanizer/guide.md",
            "adaptation": "references/humanizer/spoken.md"}


def compare(before, after, keep=(), locked=False):
    """Report categories only. Do not echo drafts or certify semantic equivalence."""
    issues = []
    if not before.strip() or not after.strip():
        issues.append("empty")
    if locked and before != after:
        issues.append("locked")
    if Counter(QUOTES.findall(before)) != Counter(QUOTES.findall(after)):
        issues.append("quotes")
    if Counter(FIGURES.findall(before)) != Counter(FIGURES.findall(after)):
        issues.append("figures")

    def links(text):
        return Counter(url.rstrip(".,;:!?") for url in URLS.findall(text))

    if links(before) != links(after):
        issues.append("links")
    if any(not token.strip() or token not in before or before.count(token) != after.count(token)
           for token in keep):
        issues.append("literal")
    return {"ok": not issues, "issues": issues}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="action", required=True)
    commands.add_parser("guide", help="Print the original guide and ReelDNA's spoken adaptation")
    check = commands.add_parser("check", help="Compare two UTF-8 drafts without changing either")
    check.add_argument("original", type=Path)
    check.add_argument("revision", type=Path)
    check.add_argument("--keep", action="append", default=[], help="Preserve a literal phrase and its count")
    check.add_argument("--locked", action="store_true", help="Require exact equality, including line breaks")
    args = parser.parse_args()
    if args.action == "guide":
        try:
            print(guide())
        except (OSError, ValueError) as exc:
            sys.exit(f"humanize: {exc}")
        return 0
    try:
        result = compare(args.original.read_bytes().decode("utf-8"),
                         args.revision.read_bytes().decode("utf-8"), args.keep, args.locked)
    except (OSError, UnicodeError):
        result = {"ok": False, "issues": ["input"]}
    print(json.dumps(result))
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(main())
