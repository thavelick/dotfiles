---
name: unslop-code
description: Remove AI-generated code slop and clean up code style. Use before committing a branch, or when the user asks to unslop or deslop code.
---

# Remove AI code slop

Check the diff against main and remove AI-generated slop introduced in the branch.

## Focus Areas

- Extra comments that are unnecessary or inconsistent with local style
- Defensive checks or try/catch blocks that are abnormal for trusted code paths
- Casts to `any` used only to bypass type issues
- Deeply nested code that should be simplified with early returns
- Regex comments that explain intent inline. In a verbose regex, each inline comment reads its token in plain English ("followed by whitespace or the end of the text"), and the reason for the pattern goes in a block comment above it
- Other patterns inconsistent with the file and surrounding codebase

## Guardrails

- Keep behavior unchanged unless fixing a clear bug.
- Prefer minimal, focused edits over broad rewrites.
- Keep the final summary concise (1-3 sentences).
