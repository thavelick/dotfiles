# Question format

Every decision an agent puts to the user in chat is a **proposal**: the
agent's pick, stated as settled, which the user accepts or overrides. Once the
user accepts it, it is a **decision**. Write proposals as text in the reply
rather than question-tool cards, which cut the detail a choice turns on. A
skill whose steps name its own way to ask, such as one confirmation card,
keeps its own way.

```
📌 **P1 - <title>**: <the pick, as what the user or end user sees after it>

<details><summary>Why not <the runner-up>?</summary>

<what happens today>

- A. <the pick> (proposed)
- B. <option>

<why A wins, naming what each other option costs>

</details>
```

The user answers in a few characters: `accept`, or `P1 B` (or `1b`) to take
option B instead.

## The visible line

The user decides from the visible line alone, and opens the fold only to
check it. Write the line for that:

- **One decision per proposal.** Split compound proposals.
- **State the pick as an outcome**: what the user or the end user sees or does
  after it. A pick that changes today's behaviour names the change ("stops
  asking for the tax ID").
- **Put the discriminating detail at the end** of the sentence.
- **Stand alone.** Describe an earlier proposal by what it decided ("since
  sign-in now sends a one-time code"), never by its number, and point at no
  later one.

## The fold

The fold is a raw `<details>` element, collapsed, with a blank line after
`</summary>` so the Markdown inside it renders. Its summary names the
runner-up, "Why not Redis?", so the user sees what lost without opening it.

- **Start from today.** Open with what the system does now.
- **Letter the options**, one per line, with the pick as A marked
  "(proposed)". When the options choose between things the screen already
  labels, letter them with those labels: mock-up variants opened with
  `?variant=C` and `?variant=D` become options C and D.
- **State options in parallel form**: identical phrasing except the dimension
  that differs.
- **Write each option as an outcome**. Add the mechanism after the outcome
  only when the pick turns on it.
- **One action per option.** When several actions can each be taken, letter
  each one, say "pick any", and make the proposed set the visible line.
- **Name what each losing option costs**, so the reasoning holds for the pick
  alone.
- **Cite each fact** the proposal rests on: the file, doc, or probe that shows
  it. Find an unchecked fact before you propose.
- **Cut hedges**: "probably", "it depends", "we could consider". If it
  depends, say what it depends on; that is the real proposal.

## The reader

The user reads each proposal **cold**: without the code, the ticket comments,
or the chat above it.

- **Use the project's glossary words, or plain words.** Define any other term
  (a vendor's term, an abbreviation, a name coined in this session) in the
  sentence where it first appears.
- **Show a wording change as text**: what the document says now and what you
  propose, as one proposal for the set. Letters are for real alternatives.
- **Follow [communication.md](communication.md).**

## True questions

A **true question** has no pick, because only the user holds the answer: what
they meant, or a preference that costs nothing either way. Mark it ❓ and show
its options in full, unfolded:

```
❓ **P4 - <title>**: <the question>

- A. <option>
- B. <option>
```

## Numbering and tags

In chat, number proposals and true questions from P1 and count up across the
whole conversation, so a number means one item.

A grilling proposal carries a tag after its title, as
[Sorting in design-tree.md](design-tree.md#sorting) defines.

## Example

```
📌 **P3 - Signed-out visitor, bad document link**: A signed-out visitor who
opens a link to a document that does not exist sees "Page not found" without
signing in.

<details><summary>Why not send them to sign in first?</summary>

Today that visitor goes to the sign-in page and sees "Page not found" only
after signing in (`src/lib/auth-paths.ts`).

- A. "Page not found", without signing in (proposed)
- B. The sign-in page, then "Page not found" after signing in

A, because there is nothing to sign in for, and B confirms to a stranger that
the URL pattern is real.

</details>
```
