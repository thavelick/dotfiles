# Communicating with the user

These patterns apply to chat replies, to documents you commit, and to the
questions in [question-format.md](question-format.md). A project's `CLAUDE.md`
can extend them to its tickets, PRs and comments.

## Replies

The user sees only your reply, not your tool output, so restate what a command
or agent returned. Report a gate (typecheck, lint, tests, CI) only when it
failed, flaked or did not run.

When the user asks a curious question, such as "is that an audio
hallucination?", answer it and stop. Gather only the evidence the answer
needs, and offer a fix in one sentence at most.

Fold long logs, command output and secondary detail in a raw `<details>`
element, so the answer itself stays short. The chat renders it as a toggle.
Leave a blank line after `</summary>` so the Markdown inside renders.

Answer a question that turns on an external fact, such as a regulation or a
vendor's behaviour, from the primary source: fetch it, cite it, and say where
it is silent.

Before you tell the user to run a command, a query, or a step in a vendor's
console, check that it applies here. Confirm in the repo that the feature it
relies on exists: the extension, the table, the subscription. Confirm the
syntax and where the page lives in the vendor's current docs. Leave out a step
you could not confirm, or mark it unconfirmed. A query against a job-scheduler
extension the database never installed, or a log query written for a log
schema the vendor has since replaced, costs the user a round trip to learn it
was never going to work.

Write a command the user will run, in chat or in a PR or ticket body, so it
works pasted into zsh, their shell. Write it bare, without a `!` prefix, because
the user pastes it into their own terminal. Prompt for a secret with
`printf 'Token: '; read -rs TOKEN; echo`, because bash's
`read -rs -p "Token: " TOKEN` fails in zsh with "no coprocess".

When you need the user to look at something only they can reach, such as a
dashboard, a console, or a screenshot, ask for one check per message: the one
whose answer most changes your next step. Say where to find it and what to
send back ("Billing → Usage, the request count for the last 24 hours"). Keep
the rest of the plan in your own notes, not in the message.

## Ticket and PR references

Link every ticket or PR you mention. Make the link text its number, then a few
words that say what it is, or its title when the title already says that. A
bare `#412` makes the user look the ticket up, and words without the number
hide which ticket it is.

- Ticket: `[#412 one-time sign-in code](https://github.com/owner/repo/issues/412)`
- PR: `[#530 state picker](https://github.com/owner/repo/pull/530)`

The exceptions are places where GitHub reads the number itself: `Closes #412`
in a PR body, and a `Blocked by: #412` line.

## File links

Make a file link's text a short name for the file, usually its folder or
skill name: `[ci-review](/abs/path/skills/ci-review/SKILL.md)`. The chat shows
any path, linked or backticked, as a chip with only the filename, so every
skill's link reads `SKILL.md` unless the text names it.

## Committed documents

Before you commit a new or edited document, run the skill that matches its
reader. Use `/unslop-prose` when a person reads it, and
`/pocock-writing-for-agents` when an agent does: a skill, `CLAUDE.md`, or a
doc an agent reaches through a pointer.

Add a line to an agent doc only when it changes what an agent does, and name
that change before you write it. Leave out a rule that a script already
enforces.
