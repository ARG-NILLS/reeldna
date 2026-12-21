#!/usr/bin/env bash
# Exercise only the installed files under a temporary home, including a path with spaces.
set -euo pipefail
cd "$(dirname "$0")/.."
tmp="$(mktemp -d)"
trap 'rm -rf "$tmp"' EXIT
export CLAUDE_HOME="$tmp/ReelDNA #1 & test"
mkdir -p "$CLAUDE_HOME"
printf '{}\n' > "$CLAUDE_HOME/settings.json"
bash install.sh > "$tmp/installer.txt"
test "$(cat "$CLAUDE_HOME/settings.json")" = '{}'
skill="$CLAUDE_HOME/skills/reeldna"
hooks="$CLAUDE_HOME/hooks/reeldna"
test -x "$hooks/rea_stop_gate.sh"
test -s "$skill/references/production.md"
test -s "$skill/agents/technical.md"
test -s "$skill/schemas/style_spec.schema.json"
py=python3
python3 -c 'import sys; sys.exit(sys.version_info < (3, 10))' >/dev/null 2>&1 || py=python
"$py" - "$tmp/installer.txt" <<'PY'
import json
import shlex
import sys
from pathlib import Path

text = Path(sys.argv[1]).read_text(encoding="utf-8")
snippet = json.loads(text[text.index("{"):])
commands = [h["command"] for entries in snippet["hooks"].values() for e in entries for h in e["hooks"]]
assert len(commands) == 3
for command in commands:
    shell, script = shlex.split(command)
    assert shell == "bash" and Path(script).is_file(), command
PY
mkdir -p "$tmp/motion/analysis" "$tmp/motion/composition"
touch "$tmp/motion/composition/index.html"
echo '{"stage":"draft"}' > "$tmp/motion/analysis/stage.json"
echo '{}' | CLAUDE_PROJECT_DIR="$tmp" bash "$hooks/rea_stop_gate.sh"
cp examples/run-01/style_spec.json "$tmp/motion/analysis/style_spec.json"
echo '{"tool_input":{"file_path":"motion/composition/index.html"}}' |
  CLAUDE_PROJECT_DIR="$tmp" bash "$hooks/rea_compose_gate.sh"

# Check routing and SRT review from the installed skill without optional models or a network.
news=examples/showcase/news/river
"$py" -B "$skill/scripts/direction.py" "$news/brief.json" --out "$tmp/plan"
test -s "$tmp/plan/analysis/tool_plan.json"
"$py" -B "$skill/scripts/check_voice.py" "$news/captions.srt" --lang es --duration 30 --out "$tmp/subtitles.json"
test -s "$tmp/subtitles.json"
test -s "$skill/references/routing.md"
test -s "$skill/references/humanizer/LICENSE"
test -s "$skill/references/humanizer/edits.md"
"$py" -B "$skill/scripts/humanize.py" guide > "$tmp/guide.txt"
test -s "$tmp/guide.txt"
printf '%s\n' 'The shop may deliver in 3 days.' > "$tmp/source.txt"
printf '%s\n' 'We may deliver in 3 days.' > "$tmp/draft.txt"
"$py" -B "$skill/scripts/humanize.py" check "$tmp/source.txt" "$tmp/draft.txt" --keep "may deliver" > "$tmp/edit.json"
"$py" -c 'import json, sys; assert json.load(open(sys.argv[1])) == {"ok": True, "issues": []}' "$tmp/edit.json"
test -s "$skill/scripts/profiles.py"
test -d "$skill/kit/profiles"
"$py" -B "$skill/scripts/profiles.py" "unrelated request" > "$tmp/lookup.json"
"$py" -c 'import json, sys; assert json.load(open(sys.argv[1])) == {"matched": False}' "$tmp/lookup.json"

# The project must build without access to the repository's demo fonts.
modules="${1:-node_modules}"
ffmpeg -nostdin -v error -f lavfi -i anullsrc=r=48000:cl=mono -t 15 "$tmp/test.wav"
"$py" -B "$skill/kit/compose.py" "$skill/kit/es.json" "$tmp/es" --mix "$tmp/test.wav" --modules "$modules"
for file in display.ttf mono.ttf BricolageGrotesque-OFL.txt GeistMono-OFL.txt gsap.min.js; do
  test -s "$tmp/es/assets/$file"
done
"$py" -B "$skill/scripts/audit_render.py" inventory "$tmp/es" --strict --out "$tmp/inventory.json"
echo "Installed hooks, settings snippet, SVG kit, fonts and local asset inventory passed."
