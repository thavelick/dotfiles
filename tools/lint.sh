#!/usr/bin/env bash
set -euo pipefail

cd "$(dirname "$0")/.."

echo "Running shellcheck on shell files.."
if ! ./tools/list-shell-files.sh | xargs shellcheck; then
    echo
    echo "shellcheck found issues — run 'make lint-fix' to auto-apply fixes (review the diff before committing)"
    exit 1
fi

echo "Running ruff on Python files.."
: "${RUFF_VERSION:?run this through make lint, which sets RUFF_VERSION}"
uvx "ruff@$RUFF_VERSION" check .
if ! uvx "ruff@$RUFF_VERSION" format --check .; then
    echo
    echo "ruff format found unformatted files — run 'make format'"
    exit 1
fi

echo "Testing Claude hooks.."
python3 -m unittest discover -s claude/tests

echo "Testing scripts.."
python3 -m unittest discover -s tests

echo "Checking package files are alphabetically sorted.."
./tools/check-package-sort.sh

echo "Checking Claude theme is pinned.."
./tools/check-claude-theme.sh

echo "Checking Claude settings are formatted.."
./tools/check-claude-settings-format.sh
