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
