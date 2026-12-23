## Writing to me

Read `~/.claude/agent-docs/communication.md` before you write a chat reply or commit a document.

Read `~/.claude/agent-docs/question-format.md` before you offer me a choice in chat.

These cover chat with me. A repo's own conventions govern its tickets, PRs and comments unless its `CLAUDE.md` opts in to these docs.

## Checking on a subagent

When I ask how a running subagent is doing, look at the transcript of its actions instead of messaging it. A message interrupts its work so it can write an interim report.

## Keeping PR text current

When a push makes an open PR's title or description stale, run `gh pr edit` in the same step as the push, without asking first, and say in your reply what you changed. Check the description's claims, steps, and lists of tests or files against the new commits.

When I settle an open item that a PR description lists, such as a review finding, an open suggestion or a decision to confirm, mark it where it stands. Put ✅ at the start of its line and add my reason after the item, as in "✅ Retry the upload on timeout. Settled by the user: keep the retry at 3". Keep the item's position, group and wording as they were. Items I haven't answered stay unmarked.

## Running commands

Keep a foreground command under about 30 seconds. Run anything longer, such as a deploy, a packet capture or a check that polls, in the background with its output going to a log file, and give me the log's absolute path so I can `tail -f` it.

Wait on a background job, such as a test run, CI or a deploy, through its completion notification. Start it with a timeout of about 1.5 times its last measured run, then end your turn until the notification arrives. The wait is that one notification, with no sleep loops or repeated short checks. For CI, the job is one background `gh run watch <id> --exit-status` or `gh pr checks --watch`. A brief for a subagent that runs long jobs states this same rule.

Send a command whose output could pass the tool-output limit of about 30 KB, such as a whole diff or several files at once, to a file first, check its size with `wc -c`, and read a larger file with the Read tool in ranges. When the harness has already saved an oversized output to a file, Read that file instead of running the command again in slices.

Use command-line tools, such as `dd` to flash a card. Ask before you install or open a GUI app on my Mac.

@~/.claude/pstack-models.md
@~/Projects/workbench/private-global.md
