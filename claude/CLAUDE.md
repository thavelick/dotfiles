## Writing to me

Read `~/.claude/agent-docs/communication.md` before you write a chat reply or commit a document.

Read `~/.claude/agent-docs/question-format.md` before you offer me a choice in chat.

These cover chat with me. A repo's own conventions govern its tickets, PRs and comments unless its `CLAUDE.md` opts in to these docs.

## Checking on a subagent

When I ask how a running subagent is doing, look at the transcript of its actions instead of messaging it. A message interrupts its work so it can write an interim report.

## Keeping PR text current

When a push makes an open PR's title or description stale, run `gh pr edit` in the same step as the push, without asking first, and say in your reply what you changed. Check the description's claims, steps, and lists of tests or files against the new commits.

## Running commands

Keep a foreground command under about 30 seconds. Run anything longer, such as a deploy, a packet capture or a check that polls, in the background with its output going to a log file, and give me the log's absolute path so I can `tail -f` it.

Use command-line tools, such as `dd` to flash a card. Ask before you install or open a GUI app on my Mac.

Read `~/.claude/agent-docs/local-ml.md` before you run a machine-learning job on my Mac.

@~/.claude/pstack-models.md
@~/Projects/workbench/private-global.md
