#!/usr/bin/env bash
# Stop: once a composition exists (composition/index.html), the agent may not end its turn
# without a valid output/final.mp4. Blocks with exit 2 (stderr goes back to Claude).
# Loop-safe: when stop_hook_active is true (already blocked once), it lets the turn end,
# so the agent can still stop to ask the user a question.
INPUT="$(cat)"
if printf '%s' "$INPUT" | grep -Eq '"stop_hook_active"[[:space:]]*:[[:space:]]*true'; then
  exit 0
fi
source "$(dirname "$0")/rea_common.sh"
[ -z "$ROOT" ] && exit 0
[ -f "$ROOT/composition/index.html" ] || exit 0
if ! rea_audit gate "$ROOT" >/dev/null; then
  echo "[ReelDNA gate] Delivery requires output/final.mp4 and its matching output/audit.json. Set analysis/stage.json to draft or pilot_pending for unfinished work." >&2
  exit 2
fi
exit 0
