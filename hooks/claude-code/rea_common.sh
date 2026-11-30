#!/usr/bin/env bash
# Resuelve la raíz del workspace de video: ./motion si existe, si no el directorio actual.
# Uso: source rea_common.sh  ->  define $ROOT (vacío si no hay proyecto de video).
BASE="${CLAUDE_PROJECT_DIR:-$PWD}"
ROOT=""
if [ -d "$BASE/motion" ]; then
  ROOT="$BASE/motion"
elif [ -d "$BASE/composition" ] || [ -d "$BASE/analysis" ] || [ -d "$BASE/assets" ]; then
  ROOT="$BASE"
fi
