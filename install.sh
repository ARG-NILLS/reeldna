#!/usr/bin/env bash
# ReelDNA installer for Claude Code. Copies files; never edits your settings.json.
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
CLAUDE="${CLAUDE_HOME:-$HOME/.claude}"

mkdir -p "$CLAUDE/skills/reeldna" "$CLAUDE/hooks/reverse-video"
cp "$HERE/skills/reeldna/SKILL.md" "$CLAUDE/skills/reeldna/SKILL.md"
cp "$HERE"/hooks/claude-code/rea_*.sh "$CLAUDE/hooks/reverse-video/"
chmod +x "$CLAUDE"/hooks/reverse-video/rea_*.sh

echo "Installed skill  -> $CLAUDE/skills/reeldna/SKILL.md"
echo "Installed hooks  -> $CLAUDE/hooks/reverse-video/"
echo
for t in ffmpeg ffprobe node npx gallery-dl yt-dlp; do
  command -v "$t" >/dev/null 2>&1 && echo "  ok       $t" || echo "  MISSING  $t"
done
echo
echo "Next steps:"
echo "  1) npx skills add heygen-com/hyperframes"
echo "  2) Merge this into $CLAUDE/settings.json (do not overwrite existing hooks):"
echo
cat "$HERE/hooks/claude-code/settings.json"
