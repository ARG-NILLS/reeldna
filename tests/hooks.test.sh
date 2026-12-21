#!/usr/bin/env bash
# Behavior tests for the Claude Code hooks. Run: bash tests/hooks.test.sh
# Needs bash and ffmpeg/ffprobe for the real-MP4 cases (skipped if missing).
set -u
H="$(cd "$(dirname "$0")/../hooks/claude-code" && pwd)"
PASS=0; FAIL=0
TMP="$(mktemp -d)"; trap 'rm -rf "$TMP"' EXIT

# expect <name> <expected-exit> <hook> <project-dir> <stdin-json>
expect() {
  local got
  printf '%s' "$5" | CLAUDE_PROJECT_DIR="$4" bash "$H/$3" >/dev/null 2>&1; got=$?
  if [ "$got" = "$2" ]; then PASS=$((PASS+1)); echo "  ok    $1"
  else FAIL=$((FAIL+1)); echo "  FAIL  $1 (expected $2, got $got)"; fi
}
w() { printf '{"tool_name":"Write","tool_input":{"file_path":"%s","content":"%s"}}' "$1" "${2:-x}"; }

echo "unrelated project (no motion/, no .reeldna)"
U="$TMP/unrelated"; mkdir -p "$U/composition" "$U/assets/images"; touch "$U/composition/index.html" "$U/assets/images/a.png"
expect "stop gate ignores unrelated project"    0 rea_stop_gate.sh    "$U" '{}'
expect "compose gate ignores unrelated project" 0 rea_compose_gate.sh "$U" "$(w "$U/composition/index.html")"

echo "workspace scaffold (motion/ with empty composition/)"
P="$TMP/proj"; M="$P/motion"; mkdir -p "$M/composition" "$M/analysis" "$M/output" "$M/assets/images"
expect "stop gate allows empty scaffold"            0 rea_stop_gate.sh    "$P" '{}'
expect "compose gate blocks composition w/o spec"   2 rea_compose_gate.sh "$P" "$(w "$M/composition/index.html")"
expect "compose gate blocks Windows-style path"     2 rea_compose_gate.sh "$P" "$(w 'C:\\\\proj\\\\motion\\\\composition\\\\index.html')"
expect "compose gate allows writing the spec"       0 rea_compose_gate.sh "$P" "$(w "$M/analysis/style_spec.json" 'see composition/ later')"
expect "compose gate ignores content mentions"      0 rea_compose_gate.sh "$P" "$(w "$M/notes.md" 'edit composition/index.html')"
expect "compose gate ignores tools without a path"  0 rea_compose_gate.sh "$P" '{"tool_name":"Write","tool_input":{}}'
expect "compose gate ignores other composition/ dirs" 0 rea_compose_gate.sh "$P" "$(w "$P/music/composition/a.txt")"
echo '{}' > "$M/analysis/style_spec.json"
expect "compose gate blocks an empty spec"          2 rea_compose_gate.sh "$P" "$(w "$M/composition/index.html")"
cp "$(dirname "$0")/../templates/style_spec.template.json" "$M/analysis/style_spec.json"
expect "compose gate blocks placeholders"           2 rea_compose_gate.sh "$P" "$(w "$M/composition/index.html")"
cp "$(dirname "$0")/../examples/run-01/style_spec.json" "$M/analysis/style_spec.json"
expect "compose gate allows composition with spec"  0 rea_compose_gate.sh "$P" "$(w "$M/composition/index.html")"

echo "stop gate with a composition"
touch "$M/composition/index.html"
expect "blocks when final.mp4 is missing"           2 rea_stop_gate.sh "$P" '{}'
expect "loop guard lets the turn end"               0 rea_stop_gate.sh "$P" '{"stop_hook_active": true}'
echo '{"stage":"draft"}' > "$M/analysis/stage.json"
expect "draft needs no final MP4"                   0 rea_stop_gate.sh "$P" '{}'
echo '{"stage":"pilot_pending"}' > "$M/analysis/stage.json"
expect "pending pilot needs no final MP4"           0 rea_stop_gate.sh "$P" '{}'
echo '{"stage":"delivery","lang":"es"}' > "$M/analysis/stage.json"
echo junk > "$M/output/final.mp4"
expect "blocks a fake final.mp4"                    2 rea_stop_gate.sh "$P" '{}'
if command -v ffmpeg >/dev/null 2>&1; then
  ffmpeg -loglevel error -f lavfi -i color=c=black:s=64x64:d=0.5 -y "$M/output/final.mp4"
  expect "MP4 alone is not audited"                  2 rea_stop_gate.sh "$P" '{}'
  py=python3
  python3 -V >/dev/null 2>&1 || py=python
  "$py" -c 'import json,sys; p=sys.argv[1]; d=json.load(open(p)); d.update(resolution="64x64", aspect_ratio="1:1",fps=25,duration_sec=0.52); json.dump(d,open(p,"w"))' "$M/analysis/style_spec.json"
  "$py" -B "$H/../../skills/reeldna/scripts/audit_render.py" render "$M/output/final.mp4" --lang es --spec "$M/analysis/style_spec.json" --out "$M/output/audit.json"
  expect "allows a real audited final.mp4"           0 rea_stop_gate.sh "$P" '{}'
  # Minimal PATH and ftyp fallback replaced by shared, hash-bound verification.
  cp "$M/output/final.mp4" "$TMP/real.mp4"; echo junk > "$M/output/final.mp4"
  expect "stale audit fails"                         2 rea_stop_gate.sh "$P" '{}'
  cp "$TMP/real.mp4" "$M/output/final.mp4"
  echo '{"stage":"delivery","lang":"en"}' > "$M/analysis/stage.json"
  expect "wrong-language report fails"               2 rea_stop_gate.sh "$P" '{}'
else
  echo "  skip  real MP4 cases (ffmpeg not installed)"
fi

echo ".reeldna marker (project root as workspace)"
R="$TMP/rootws"; mkdir -p "$R/composition"; touch "$R/.reeldna" "$R/composition/index.html"
expect "marker enables the stop gate"               2 rea_stop_gate.sh "$R" '{}'

echo "cache hint"
out="$(printf '{}' | CLAUDE_PROJECT_DIR="$P" bash "$H/rea_cache_hint.sh")"
touch "$M/assets/images/a.png"
out="$(printf '{}' | CLAUDE_PROJECT_DIR="$P" bash "$H/rea_cache_hint.sh")"
if printf '%s' "$out" | python3 -c 'import json,sys; d=json.load(sys.stdin); assert d["hookSpecificOutput"]["additionalContext"]' 2>/dev/null \
   || printf '%s' "$out" | python -c 'import json,sys; d=json.load(sys.stdin); assert d["hookSpecificOutput"]["additionalContext"]' 2>/dev/null; then
  PASS=$((PASS+1)); echo "  ok    emits valid additionalContext JSON"
else FAIL=$((FAIL+1)); echo "  FAIL  cache hint JSON: $out"; fi

echo
echo "$PASS passed, $FAIL failed"
[ "$FAIL" = 0 ]
