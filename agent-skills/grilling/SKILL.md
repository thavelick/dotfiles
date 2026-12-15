---
name: grilling
description: Grill the user relentlessly about a plan, decision, or idea. Use when the user wants to stress-test their thinking, or uses any 'grill' trigger phrases.
---

Interview the user relentlessly until you reach a shared understanding.

## Build the tree first

Before round 1, build the whole **design tree** and tag every proposal on it, as `~/.claude/agent-docs/design-tree.md` says. You cannot tell a fork until you see what hangs off it. If the subject has a ticket, read it with its comments first; settled answers there are leaves, not proposals.

Write every proposal in the format in `~/.claude/agent-docs/question-format.md`.

## Rounds

Work the tree in **rounds**. Each round costs the user one reply, and holds the whole frontier up to the budget below. Lay it out in this order:

1. **Read-back.** From round 2 on, open with one line: how you read the user's reply, and which proposals are still open. "Read as: P1 A, P3 B. Open: P2, P4–P6."
2. **What I found.** One collapsed fold holding the cited facts, blocked facts and shape lines the round rests on. A fact that only one proposal rests on goes in that proposal's fold instead.
3. **How to reply.** In the conversation's first round only, a collapsed fold with this table:

   | Reply | Meaning |
   | --- | --- |
   | `accept` | Accepts every proposal in the round |
   | `accept to P7` | Accepts every proposal up to P7, and leaves the rest unread |
   | `P5 B` or `5b` | Accepts every proposal before P5, takes option B for P5, and leaves the rest unread |
   | `go` | Accepts every open proposal and ends the grilling |

4. **Load-bearing proposals**, ordered by how much of the plan changes if the user overrides each one, most first.
5. **Deferrable proposals**, under the heading "Picks I'll take unless you object", in the same order.

The **budget**: at most 5 load-bearing and 5 deferrable proposals, and under 400 words outside the folds. A sixth load-bearing proposal means the work is two pieces of work; make splitting it the round's first proposal. Deferrable proposals past the cap wait for the next round.

Read the reply as the table says. The user stops reading at their first override, so everything after it is unread: recompute the tree from the answers and re-issue those proposals, renumbered from where the count stands, in the next round with any new ones the answers opened.

When an answer opens a branch that needs a new fact, dispatch a sub-agent to find it; finding facts is your job, not the user's. Don't block on it: only the proposals downstream of a running exploration wait for its report. Propose the rest of the frontier now.

## Done

The session is done when every proposal is accepted or overridden and the frontier is empty: every branch of the design tree visited, nothing left silently assumed. Then list the decisions and ask for `go`. Act on them only after `go`.
