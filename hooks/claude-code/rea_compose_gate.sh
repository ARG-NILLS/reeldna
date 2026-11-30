#!/usr/bin/env bash
# PreToolUse (Write|Edit|MultiEdit|NotebookEdit): blocks writing into composition/
# until analysis/style_spec.json exists (Phase 2 before Phase 5).
# Only the target path is inspected, never the file content.
INPUT="$(cat)"
PATHS="$(printf '%s' "$INPUT" | grep -oE '"(file_path|notebook_path)"[[:space:]]*:[[:space:]]*"[^"]*"' | sed -E 's/^"[a-z_]+"[[:space:]]*:[[:space:]]*"//; s/"$//')"
[ -z "$PATHS" ] && exit 0
printf '%s\n' "$PATHS" | grep -Eq '(^|[/\\])composition([/\\]|$)' || exit 0
source "$(dirname "$0")/rea_common.sh"
[ -z "$ROOT" ] && exit 0
if [ ! -s "$ROOT/analysis/style_spec.json" ]; then
  echo "[ReelDNA gate] Missing $ROOT/analysis/style_spec.json. Finish Phase 2 (contact sheet + style spec) before composing." >&2
  exit 2
fi
exit 0
