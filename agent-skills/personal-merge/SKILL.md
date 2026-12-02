---
name: personal-merge
description: Merge open PRs after readiness gates, one at a time. Use when the user clearly means "merge the open PR" (e.g. plain "merge", "merge it", "ship it") or names PRs to merge. Do NOT use for git branch merges ("merge main into X") or code merges.
argument-hint: "[PR numbers, in merge order]"
---

First, confirm intent. Proceed only if the user plainly means merging an open
PR. For a git branch merge ("merge main into our branch") or a code merge
(combining functions or files), handle what they actually asked for instead.

Merge the PRs in `$ARGUMENTS`, or with none the current branch's PR
(`gh pr view --json number -q .number`). Several PRs are a **train**. They
merge one at a time, each gated on the state main is in after the one before.
Run every command from a checkout of the PRs' repo.

## 1. Gate each PR

A PR merges only when all four gates hold. Read its state with
`gh pr view <pr> --json headRefOid,baseRefName,mergeStateStatus,body`.

- **CI green.** Wait for checks with
  `gh pr checks <pr> --watch --fail-fast > /dev/null; gh pr checks <pr>` (a
  generous Bash timeout; `;` keeps the final table when watch exits non-zero).
  Every check must pass. A `skipping` check never ran: name it in the report.
- **Merge state `CLEAN`.** `UNKNOWN` means GitHub is still computing it, often
  for 10 to 20 seconds after another merge: re-read it. `DIRTY` holds the PR
  for a conflict fix.
- **Fresh base.** CI ran against main as it was at the last push. Run
  `bash <this skill>/scripts/stale-base.sh <pr> <base>`. When it lists any
  overlapping file, or the PR is more than 20 commits behind, update the
  branch with `gh pr update-branch <pr>` (a merge commit from main), wait for
  CI on the new head, and gate again.
- **Head pinned.** Note `headRefOid` once the gates pass. The merge passes it
  as `--match-head-commit`, so a push after the gates fails the merge instead
  of slipping in.

Hold a PR that fails a gate, note the gate and its evidence for the report,
and carry on with the rest of the train.

## 2. Order a train

- The user's order, else: security fixes first, then PRs that unblock other
  work, then oldest first.
- A PR body that names another PR ("merge after #X", "second merge with #X")
  sets the order between those two.
- A PR that adds a repo-wide guard test (one that scans every file for a
  pattern) merges after the PRs whose files it scans.
- Run `bash <this skill>/scripts/simulate-stack.sh --base <base> <prs in order>`.
  Two PRs can each merge cleanly onto main and still conflict with each other.
  A PR that conflicts only on the stack leaves the train; report which earlier
  PR it collides with.

## 3. Merge, one at a time

1. `gh pr merge <pr> --merge --delete-branch --match-head-commit <sha>`. A
   stacked PR (one opened with `gh stack`) merges with
   `gh stack merge <pr> --merge --yes` instead, since GitHub refuses
   `gh pr merge` for it.
2. Before the next PR in the train, run its fresh-base gate again, because
   main now holds the PR just merged.
3. Stop the train at the first failed merge.

## 4. Finish

- From the PR's own branch checkout, `--delete-branch` has already switched
  the working copy to main, pulled it, and deleted the local branch, so the
  user needs no `git checkout main` or `git branch -d`. From any other
  checkout of the repo: when `git status -sb` shows it on the default branch
  with no changes, `git pull --ff-only`; otherwise leave it and say why.
- Report each PR as merged or held, with the gate that held it, the skipped
  checks by name, and any branch you updated.
