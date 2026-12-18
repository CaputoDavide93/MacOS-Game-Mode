#!/usr/bin/env bash
# Lint the shell scripts in this folder: bash -n, then shellcheck at warning level.
# A shellcheck warning fails. A missing shellcheck is skipped with a visible message,
# except in CI (CI=true), where it must be installed.
set -euo pipefail
cd "$(dirname "$0")/.."

bash -n scripts/*.sh
if command -v shellcheck >/dev/null 2>&1; then
  shellcheck -S warning scripts/*.sh
  echo "shellcheck ok"
elif [[ -n "${CI:-}" ]]; then
  echo "shellcheck is required in CI and is not installed" >&2
  exit 1
else
  echo "SKIPPED shellcheck: not installed (brew install shellcheck); only bash -n ran" >&2
fi
