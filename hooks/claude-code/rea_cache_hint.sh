#!/usr/bin/env bash
# Hook PreToolUse (mcp__higgsfield.*): no bloquea; avisa a Claude que reutilice assets locales antes de gastar créditos.
cat >/dev/null
source "$(dirname "$0")/rea_common.sh"
[ -z "$ROOT" ] && exit 0
if [ -d "$ROOT/assets/images" ] && [ -n "$(ls -A "$ROOT/assets/images" 2>/dev/null)" ]; then
  printf '%s\n' '{"hookSpecificOutput":{"hookEventName":"PreToolUse","additionalContext":"[RAE CACHE] Ya hay imagenes en assets/images/. Reutilizalas antes de generar nuevas con Higgsfield (consume creditos)."}}'
fi
exit 0
