---
name: personal-merge
description: Merge the open PR after readiness gates. Use when the user clearly means "merge the open PR" (e.g. plain "merge", "merge it", "ship it"). Do NOT use for git branch merges ("merge main into X") or code merges.
argument-hint: "[PR number]"
---

First, confirm intent. Proceed only if the user plainly means merging an open
PR. For a git branch merge ("merge main into our branch") or a code merge
(combining functions or files), handle what they actually asked for instead.

Merge the PR in `$ARGUMENTS`, or with none the current branch's PR
(`gh pr view --json number -q .number`). Run every command from a checkout of
the PR's repo.

## 1. Gate the PR

The PR merges only when all four gates hold. Read its state with
`gh pr view <pr> --json headRefOid,baseRefName,mergeStateStatus`.

- **CI green.** Wait for checks with
  `gh pr checks <pr> --watch --fail-fast > /dev/null; gh pr checks <pr>` (a
  generous Bash timeout; `;` keeps the final table when watch exits non-zero).
  Every check must pass. A `skipping` check never ran: name it in the report.
- **Merge state `CLEAN`.** `UNKNOWN` means GitHub is still computing it, often
  for 10 to 20 seconds after another merge: re-read it. `DIRTY` means a
  conflict to fix first.
- **Fresh base.** CI ran against main as it was at the last push. Run
  `bash <this skill>/scripts/stale-base.sh <pr> <base>`. When it lists any
  overlapping file, or the PR is more than 20 commits behind, update the
  branch with `gh pr update-branch <pr>` (a merge commit from main), wait for
  CI on the new head, and gate again.
- **Head pinned.** Note `headRefOid` once the gates pass. The merge passes it
  as `--match-head-commit`, so a push after the gates fails the merge instead
  of slipping in.

When a gate fails, stop without merging and report the gate and its evidence.

## 2. Merge

`gh pr merge <pr> --merge --delete-branch --match-head-commit <sha>`. A
stacked PR (one opened with `gh stack`) merges with
`gh stack merge <pr> --merge --yes` instead, since GitHub refuses
`gh pr merge` for it.

## 3. Finish

- From the PR's own branch checkout, `--delete-branch` has already switched
  the working copy to main, pulled it, and deleted the local branch, so the
  user needs no `git checkout main` or `git branch -d`.
- Pull every other checkout of the repo that sits on the default branch, even
  with local edits: a tool rewriting a settings file through a symlink keeps
  checkouts dirty, and skipping dirty ones lets them fall behind unnoticed. Read
  each checkout's branch with `git branch --show-current`.
  - **Another branch:** leave it, and report the branch it is on.
  - **Default branch:** run `git pull --ff-only --autostash`, then
    `git status -sb`. Git exits 0 when the autostash fails to reapply, so the
    pull is clean only when the output lacks
    `Applying autostash resulted in conflicts` and status shows no unmerged
    (`UU`, `AA`, `DU`, `UD`) lines.
- When the pull fails or the autostash conflicts, stop there and leave the
  checkout exactly as git left it; the user resolves it by hand. Run
  `git stash list --format='%H %gd %gs'` and report:
  - The files involved: the unmerged ones from status, or the ones the pull
    error names.
  - The autostash entry by SHA and its current `stash@{n}`, or that git kept
    none (a refused fast-forward leaves the edits in place unstashed).
  - The commands that finish it. After an autostash conflict: fix the
    conflict markers in each file, `git reset` to unstage, and
    `git stash drop stash@{n}` once the edits look right. The stash stack is
    shared across worktrees and sessions, so tell the user to re-find `n` by
    SHA in `git stash list` before dropping. After a failed pull: the
    commands for the cause git names, then the same pull.
- Report the result, the skipped checks by name, and whether you updated the
  branch.
