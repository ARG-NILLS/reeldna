#!/usr/bin/env bash
# EXPERIMENTAL ReelDNA guard for Hermes. The Hermes hook schema is NOT verified:
# check it against the Hermes docs before relying on it.
# Advisory only (always exits 0): Hermes passes the tool name but not the target path,
# so a hard block here would also stop the agent from writing style_spec.json itself.
TOOL_NAME="${1:-}"
ROOT=""
if [ -d "./motion" ]; then ROOT="./motion"; elif [ -e "./.reeldna" ]; then ROOT="."; fi
[ -z "$ROOT" ] && exit 0
if [[ "$TOOL_NAME" == *"higgsfield"* ]] && [ -n "$(ls -A "$ROOT/assets/images" 2>/dev/null)" ]; then
  echo "[ReelDNA cache] There are already images in $ROOT/assets/images/. Reuse them before generating new ones."
fi
if [ -f "$ROOT/composition/index.html" ]; then
  tool="$(dirname "$0")/../../skills/reeldna/scripts/audit_render.py"
  runtime=python3
  command -v python3 >/dev/null 2>&1 || runtime=python
  if ! "$runtime" -B "$tool" spec "$ROOT/analysis/style_spec.json" >/dev/null; then
    echo "[ReelDNA warning] Complete the style spec before composing."
  elif ! "$runtime" -B "$tool" gate "$ROOT" >/dev/null; then
    echo "[ReelDNA warning] Delivery needs the MP4 and matching audit."
  fi
fi
exit 0
