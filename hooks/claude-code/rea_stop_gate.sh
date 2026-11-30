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
MP4="$ROOT/output/final.mp4"
if [ ! -s "$MP4" ]; then
  echo "[ReelDNA gate] A composition exists but $MP4 is missing or empty. Render it (npx hyperframes render) and verify it with ffprobe before finishing." >&2
  exit 2
fi
if command -v ffprobe >/dev/null 2>&1; then
  if ! ffprobe -v error -select_streams v:0 -show_entries stream=codec_type -of csv=p=0 "$MP4" 2>/dev/null | grep -q video; then
    echo "[ReelDNA gate] $MP4 exists but has no valid video stream (ffprobe)." >&2
    exit 2
  fi
elif [ "$(head -c 8 "$MP4" | tail -c 4)" != "ftyp" ]; then
  echo "[ReelDNA gate] $MP4 is not an MP4 container (no ftyp box). Install ffprobe for a full check." >&2
  exit 2
fi
exit 0
