#!/bin/bash
# Fast-forward every worktree of this repo that is on the default branch,
# stashing and reapplying its local edits. Skips worktrees on other branches.
# Local edits never block the pull: a tool that rewrites a settings file
# through a symlink keeps a checkout dirty for good, so skipping dirty
# checkouts would leave them behind unnoticed.
# On a failed pull or a conflicting reapply, leaves the worktree as git left
# it and prints the files, the stash entry and the commands that finish the
# job. Exits 1 if any worktree failed.
# Usage: pull-checkouts.sh [default branch, default origin/HEAD's branch]
set -uo pipefail
default=${1:-$(git symbolic-ref --short refs/remotes/origin/HEAD 2>/dev/null |
  sed 's|^origin/||')}
default=${default:-main}
failed=0

indent() { while IFS= read -r line; do echo "$1$line"; done <<<"$2"; }

report_failure() {
  local wt=$1 out=$2 created=$3 conflicted=$4 stash
  failed=1
  echo "FAILED $wt"
  indent '  | ' "$out"
  stash=""
  if [[ -n $created ]]; then
    stash=$(git -C "$wt" stash list --format='%H %gd' | grep "^$created" | head -1)
  fi
  echo "  stash: ${stash:-none}"
  if [[ -n $conflicted ]]; then
    echo "  conflicted files:"
    indent '    ' "$conflicted"
  fi
  echo "  finish with:"
  echo "    cd $wt"
  if [[ -n $conflicted ]]; then
    echo "    # fix the conflict markers in the files above, then:"
    echo "    git reset"
  else
    echo "    # fix the cause git names above, then:"
    echo "    git pull --ff-only --autostash"
  fi
  if [[ -n $stash ]]; then
    echo "    git stash list  # find ${stash%% *} again: other sessions shift stash@{n}"
    echo "    git stash drop ${stash##* }  # once the edits look right"
  fi
}

while read -r key value; do
  case $key in
  worktree) wt=$value ;;
  branch | detached)
    branch=${value#refs/heads/}
    [[ $key == detached ]] && branch="(detached HEAD)"
    if [[ ! -d $wt ]]; then
      echo "skipped $wt: directory missing"
    elif [[ $branch != "$default" ]]; then
      echo "skipped $wt: on $branch"
    else
      out=$(git -C "$wt" pull --ff-only --autostash 2>&1)
      rc=$?
      conflicted=$(git -C "$wt" diff --name-only --diff-filter=U)
      created=$(sed -n 's/^Created autostash: \([0-9a-f]*\).*/\1/p' <<<"$out")
      # git exits 0 when the autostash fails to reapply, so check the files too.
      if ((rc != 0)) || [[ -n $conflicted ]] ||
        grep -q 'Applying autostash resulted in conflicts' <<<"$out"; then
        report_failure "$wt" "$out" "$created" "$conflicted"
      else
        echo "pulled $wt: $(git -C "$wt" log -1 --format='%h %s')"
      fi
    fi
    ;;
  esac
done < <(git worktree list --porcelain)

exit "$failed"
