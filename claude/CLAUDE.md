## Writing to me

Read `~/.claude/agent-docs/communication.md` before you write a chat reply or commit a document.

Read `~/.claude/agent-docs/question-format.md` before you offer me a choice in chat.

These cover chat with me. A repo's own conventions govern its tickets, PRs and comments unless its `CLAUDE.md` opts in to these docs.

## Checking on a subagent

When I ask where a running subagent is, or ask to peek at it, read its output transcript file with a bounded read: the last few entries, each line cut to about 500 characters (`tail -n 5 <file> | jq -c '.message.content' | cut -c1-500`). Then list the files it has written. Get its status from these reads alone; a message to the subagent interrupts its work so it can write an interim report.
