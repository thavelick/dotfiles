#!/bin/bash
# Measure how stale a PR's base is. Run from a checkout of the PR's repo.
# Prints how many commits the PR is behind origin/<base>, then every file that
# both the PR and the base have changed since the PR branched.
# Usage: stale-base.sh <pr> [base branch, default main]
set -euo pipefail
pr=$1
base=${2:-main}
ref=refs/scratch/stale-base-pr$pr
trap 'git update-ref -d "$ref" 2>/dev/null || true' EXIT

git fetch -q origin "$base" "pull/$pr/head:$ref"
fork=$(git merge-base "origin/$base" "$ref")

echo "behind: $(git rev-list --count "$ref..origin/$base")"
echo "overlap:"
comm -12 \
  <(git diff --name-only "$fork" "origin/$base" | sort) \
  <(git diff --name-only "$fork" "$ref" | sort) | sed 's/^/  /'
