#!/usr/bin/env bash
# PreToolUse (mcp__higgsfield.*): never blocks; reminds Claude to reuse local images
# before spending generation credits.
cat >/dev/null
source "$(dirname "$0")/rea_common.sh"
[ -z "$ROOT" ] && exit 0
if [ -d "$ROOT/assets/images" ] && [ -n "$(ls -A "$ROOT/assets/images" 2>/dev/null)" ]; then
  printf '%s\n' '{"hookSpecificOutput":{"hookEventName":"PreToolUse","additionalContext":"[ReelDNA cache] There are already images in assets/images/. Reuse them before generating new ones with Higgsfield (it spends credits)."}}'
fi
exit 0
