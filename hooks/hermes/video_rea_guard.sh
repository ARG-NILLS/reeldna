#!/usr/bin/env bash
# Guardia REA/RAE para Hermes. Esquema de hooks de Hermes NO verificado: confirmá contra su doc.
set -e
TOOL_NAME="$1"
ROOT=""
if [ -d "./motion" ]; then ROOT="./motion"; elif [ -d "./composition" ] || [ -d "./assets" ]; then ROOT="."; fi
[ -z "$ROOT" ] && exit 0
if [[ "$TOOL_NAME" == *"higgsfield"* ]] && [ -n "$(ls -A "$ROOT/assets/images" 2>/dev/null)" ]; then
  echo "[RAE CACHE HINT] Existen imágenes en $ROOT/assets/images/. Reutilizá caché local antes de generar nuevas."
fi
if [ -d "$ROOT/composition" ] && [ ! -s "$ROOT/analysis/style_spec.json" ]; then
  echo "[REA BLOCK] Falta $ROOT/analysis/style_spec.json antes de componer."
  exit 1
fi
