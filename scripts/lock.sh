#!/usr/bin/env bash
# Regenerate pinned Python requirements from the *.in files (needs pip-compile from pip-tools).
set -euo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")/.."
for dir in backend ai-engine sample-app; do
  for name in requirements requirements-dev; do
    [ -f "$dir/$name.in" ] || continue
    (cd "$dir" && "${COMPILER:-pip-compile}" -q --strip-extras --no-emit-index-url "$@" "$name.in" -o "$name.txt")
  done
done
