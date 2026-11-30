#!/usr/bin/env bash
# Hook PreToolUse (Write|Edit): bloquea escribir en composition/ si falta analysis/style_spec.json.
INPUT="$(cat)"
printf '%s' "$INPUT" | grep -Eq 'composition[/\\]' || exit 0
source "$(dirname "$0")/rea_common.sh"
[ -z "$ROOT" ] && exit 0
if [ ! -s "$ROOT/analysis/style_spec.json" ]; then
  echo "[REA GATE] Falta $ROOT/analysis/style_spec.json. Completá la fase 2 (contact sheet + style spec) antes de componer." >&2
  exit 2
fi
exit 0
