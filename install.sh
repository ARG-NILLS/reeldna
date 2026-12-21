#!/usr/bin/env bash
# ReelDNA manual installer for Claude Code (alternative to `claude plugin install`).
# Copies files; never edits your settings.json.
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
CLAUDE="${CLAUDE_HOME:-$HOME/.claude}"

runtime=""
for candidate in python3 python; do
  if "$candidate" -c 'import sys; sys.exit(sys.version_info < (3, 10))' >/dev/null 2>&1; then
    runtime="$candidate"
    break
  fi
done
if [ -z "$runtime" ]; then
  echo "ReelDNA requires Python 3.10+ on PATH for its validation hooks." >&2
  exit 1
fi

mkdir -p "$CLAUDE/skills/reeldna" "$CLAUDE/hooks/reeldna"
cp -R "$HERE/skills/reeldna/." "$CLAUDE/skills/reeldna/"
cp "$HERE"/hooks/claude-code/rea_*.sh "$CLAUDE/hooks/reeldna/"
chmod +x "$CLAUDE"/hooks/reeldna/rea_*.sh

echo "Installed skill  -> $CLAUDE/skills/reeldna/SKILL.md"
echo "Installed hooks  -> $CLAUDE/hooks/reeldna/"
echo
for t in bash ffmpeg ffprobe node npx "$runtime"; do
  command -v "$t" >/dev/null 2>&1 && echo "  ok       $t" || echo "  missing  $t"
done
echo "Optional downloads use gallery-dl and yt-dlp. Shot analysis needs NumPy and OpenCV."
echo
echo "Next steps:"
echo "  1) Run the tool planner on your brief. Install HyperFrames only for a HyperFrames project."
echo "  2) Merge this into $CLAUDE/settings.json without overwriting your existing hooks:"
echo
"$runtime" - "$HERE/hooks/claude-code/settings.json" "$CLAUDE" <<'PY'
import json
import shlex
import sys
from pathlib import Path

settings = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
root = Path(sys.argv[2]).resolve() / "hooks" / "reeldna"
for entries in settings["hooks"].values():
    for entry in entries:
        for hook in entry["hooks"]:
            name = Path(shlex.split(hook["command"])[1]).name
            hook["command"] = "bash " + shlex.quote((root / name).as_posix())
print(json.dumps(settings, indent=2))
PY
