#!/usr/bin/env bash
# PreToolUse (Write|Edit|MultiEdit|NotebookEdit): blocks writing into the workspace's
# composition/ until analysis/style_spec.json exists with its required fields
# (Phase 2 before Phase 5). Only the target path is inspected, never the file content.
INPUT="$(cat)"
PATHS="$(printf '%s' "$INPUT" | grep -oE '"(file_path|notebook_path)"[[:space:]]*:[[:space:]]*"[^"]*"' | sed -E 's/^"[a-z_]+"[[:space:]]*:[[:space:]]*"//; s/"$//')"
[ -z "$PATHS" ] && exit 0
source "$(dirname "$0")/rea_common.sh"
[ -z "$ROOT" ] && exit 0
# With a motion/ workspace, only motion/composition/ is guarded; with a .reeldna marker, <root>/composition/.
if [ "$(basename "$ROOT")" = "motion" ]; then PATTERN='(^|[/\\])motion[/\\]+composition([/\\]|$)'
else PATTERN='(^|[/\\])composition([/\\]|$)'; fi
printf '%s\n' "$PATHS" | grep -Eq "$PATTERN" || exit 0
SPEC="$ROOT/analysis/style_spec.json"
if [ ! -s "$SPEC" ]; then
  echo "[ReelDNA gate] Missing $SPEC. Finish Phase 2 (contact sheet + style spec) before composing." >&2
  exit 2
fi
if ! rea_audit spec "$SPEC" >/dev/null; then
  echo "[ReelDNA gate] Complete the measured style spec before composing." >&2
  exit 2
fi
exit 0
