#!/usr/bin/env bash
# Hook Stop: impide cerrar la tarea si hay composición pero no existe un final.mp4 válido.
# Bloquea con exit 2 (stderr se le devuelve a Claude). Evita bucles infinitos con stop_hook_active.
INPUT="$(cat)"
if printf '%s' "$INPUT" | grep -Eq '"stop_hook_active"[[:space:]]*:[[:space:]]*true'; then
  exit 0
fi
source "$(dirname "$0")/rea_common.sh"
[ -z "$ROOT" ] && exit 0
[ -d "$ROOT/composition" ] || exit 0
if [ ! -s "$ROOT/output/final.mp4" ]; then
  echo "[REA GATE] Hay composición pero falta $ROOT/output/final.mp4 (inexistente o vacío). Renderizá con 'hyperframes render' y verificá con ffprobe antes de cerrar." >&2
  exit 2
fi
if command -v ffprobe >/dev/null 2>&1; then
  if ! ffprobe -v error -select_streams v:0 -show_entries stream=codec_type -of csv=p=0 "$ROOT/output/final.mp4" 2>/dev/null | grep -q video; then
    echo "[REA GATE] final.mp4 existe pero no tiene pista de video válida (ffprobe)." >&2
    exit 2
  fi
fi
exit 0
