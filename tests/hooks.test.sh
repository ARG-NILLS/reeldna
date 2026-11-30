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
expect "compose gate allows composition with spec"  0 rea_compose_gate.sh "$P" "$(w "$M/composition/index.html")"

echo "stop gate with a composition"
touch "$M/composition/index.html"
expect "blocks when final.mp4 is missing"           2 rea_stop_gate.sh "$P" '{}'
expect "loop guard lets the turn end"               0 rea_stop_gate.sh "$P" '{"stop_hook_active": true}'
echo junk > "$M/output/final.mp4"
expect "blocks a fake final.mp4"                    2 rea_stop_gate.sh "$P" '{}'
if command -v ffmpeg >/dev/null 2>&1; then
  ffmpeg -loglevel error -f lavfi -i color=c=black:s=64x64:d=0.5 -y "$M/output/final.mp4"
  expect "allows a real final.mp4"                  0 rea_stop_gate.sh "$P" '{}'
  # Minimal PATH: on most dev machines ffprobe is elsewhere, so this exercises the ftyp fallback.
  NOFF="/usr/bin:/bin"
  got=$(printf '{}' | PATH="$NOFF" CLAUDE_PROJECT_DIR="$P" /bin/bash "$H/rea_stop_gate.sh" >/dev/null 2>&1; echo $?)
  [ "$got" = 0 ] && { PASS=$((PASS+1)); echo "  ok    minimal-PATH check accepts real MP4"; } || { FAIL=$((FAIL+1)); echo "  FAIL  minimal-PATH check on real MP4 ($got)"; }
  cp "$M/output/final.mp4" "$TMP/real.mp4"; echo junk > "$M/output/final.mp4"
  got=$(printf '{}' | PATH="$NOFF" CLAUDE_PROJECT_DIR="$P" /bin/bash "$H/rea_stop_gate.sh" >/dev/null 2>&1; echo $?)
  [ "$got" = 2 ] && { PASS=$((PASS+1)); echo "  ok    minimal-PATH check rejects fake MP4"; } || { FAIL=$((FAIL+1)); echo "  FAIL  minimal-PATH check on fake MP4 ($got)"; }
  cp "$TMP/real.mp4" "$M/output/final.mp4"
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
