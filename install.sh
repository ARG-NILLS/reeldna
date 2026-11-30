#!/usr/bin/env bash
# ReelDNA manual installer for Claude Code (alternative to `claude plugin install`).
# Copies files; never edits your settings.json.
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
CLAUDE="${CLAUDE_HOME:-$HOME/.claude}"

mkdir -p "$CLAUDE/skills/reeldna" "$CLAUDE/hooks/reeldna"
cp "$HERE/skills/reeldna/SKILL.md" "$CLAUDE/skills/reeldna/SKILL.md"
cp "$HERE"/hooks/claude-code/rea_*.sh "$CLAUDE/hooks/reeldna/"
chmod +x "$CLAUDE"/hooks/reeldna/rea_*.sh

echo "Installed skill  -> $CLAUDE/skills/reeldna/SKILL.md"
echo "Installed hooks  -> $CLAUDE/hooks/reeldna/"
echo
for t in bash ffmpeg ffprobe node npx python3 gallery-dl yt-dlp; do
  command -v "$t" >/dev/null 2>&1 && echo "  ok       $t" || echo "  missing  $t"
done
echo
echo "Next steps:"
echo "  1) Install HyperFrames (render engine):  npx skills add heygen-com/hyperframes"
echo "  2) Merge this into $CLAUDE/settings.json without overwriting your existing hooks:"
echo
sed "s#\$HOME/.claude#$CLAUDE#g" "$HERE/hooks/claude-code/settings.json"
