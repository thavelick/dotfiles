## Writing to me

Read `~/.claude/agent-docs/communication.md` before you write a chat reply or commit a document.

Read `~/.claude/agent-docs/question-format.md` before you offer me a choice in chat.

These cover chat with me. A repo's own conventions govern its tickets, PRs and comments unless its `CLAUDE.md` opts in to these docs.

## Checking on a subagent

When I ask how a running subagent is doing, look at the transcript of its actions instead of messaging it. A message interrupts its work so it can write an interim report.

## Keeping PR text current

When a push makes an open PR's title or description stale, run `gh pr edit` in the same step as the push, without asking first, and say in your reply what you changed. Check the description's claims, steps, and lists of tests or files against the new commits. Edit only the title and body; comments, reviewers, labels and draft state stay as they are. For example, if a push renames a flag from `--dry` to `--preview`, change the usage line in the description to match.

@~/.claude/pstack-models.md
