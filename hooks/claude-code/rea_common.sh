#!/usr/bin/env bash
# shellcheck disable=SC2034  # ROOT is consumed by the hooks that source this file
# Resolves the ReelDNA video workspace root. Sourced by the other hooks.
# Sets $ROOT, or leaves it empty when the current project is not a ReelDNA workspace,
# so the hooks stay silent in unrelated projects (they may be installed globally).
#   1. <project>/motion/            -> the default workspace created by the skill
#   2. <project>/.reeldna marker    -> opt-in: the project root itself is the workspace
BASE="${CLAUDE_PROJECT_DIR:-$PWD}"
ROOT=""
if [ -d "$BASE/motion" ]; then
  ROOT="$BASE/motion"
elif [ -e "$BASE/.reeldna" ]; then
  ROOT="$BASE"
fi

# Same relative path in a plugin checkout and in the manual Claude installer.
rea_audit() {
  local tool runtime
  tool="$(dirname "$0")/../../skills/reeldna/scripts/audit_render.py"
  if python3 -c 'import sys; sys.exit(sys.version_info < (3, 10))' >/dev/null 2>&1; then
    runtime=python3
  else
    runtime=python
  fi
  "$runtime" -B "$tool" "$@"
}
