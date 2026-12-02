#!/bin/bash
# Merge PRs onto origin/<base> in the given order, in git's object store only:
# no checkout, branch or working tree changes. Prints "clean" or "CONFLICT" per
# PR, with the conflicting files. A conflicting PR is left out and the stack
# carries on without it. Textual only: it doesn't build or test.
# Run from a checkout of the PRs' repo.
# Usage: simulate-stack.sh [--base <branch>] <pr> [<pr> ...]
set -uo pipefail
base=main
if [ "${1:-}" = "--base" ]; then base=$2; shift 2; fi
[ $# -gt 0 ] || { echo "usage: simulate-stack.sh [--base <branch>] <pr>..." >&2; exit 2; }

refs=()
# shellcheck disable=SC2329  # called by the EXIT trap
cleanup() { for r in "${refs[@]}"; do git update-ref -d "$r" 2>/dev/null; done; }
trap cleanup EXIT

git fetch -q origin "$base" || exit 2
for pr in "$@"; do
  refs+=("refs/scratch/sim-pr$pr")
  git fetch -q origin "pull/$pr/head:refs/scratch/sim-pr$pr" || exit 2
done

cur=$(git rev-parse "origin/$base")
status=0
for pr in "$@"; do
  if out=$(git merge-tree --write-tree --name-only "$cur" "refs/scratch/sim-pr$pr"); then
    cur=$(git commit-tree "$(echo "$out" | head -1)" -p "$cur" -p "refs/scratch/sim-pr$pr" -m sim)
    echo "#$pr clean"
  else
    status=1
    echo "#$pr CONFLICT, left out of the stack:"
    echo "$out" | sed -n '2,/^$/p' | sed '/^$/d; s/^/  /'
  fi
done
exit $status
