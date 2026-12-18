#!/usr/bin/env python3
"""Deny a Bash command that runs sleep inside a while, until or for loop.

Registered as a PreToolUse hook on Bash. Once the harness blocks a plain
`sleep`, agents poll with loops such as `until <check>; do sleep 5; done`.
The harness already wakes the agent when a background job exits, so the
loop only burns turns and time.

A loop counts when while, until or for starts a command, and a sleep runs
as a command before the matching done: in the body or in the condition.
The script given to `bash -c`, `sh -c` or `zsh -c` is checked the same way.

Tokenizes with shlex, so a loop or sleep inside a quoted string, such as a
commit message, never matches. Heredoc bodies are dropped before lexing. A
command shlex can't parse (unbalanced quotes) falls back to a word match on
the raw text.
"""

import json
import re
import shlex
import sys

DENY_REASON = (
    "Don't poll with sleep in a loop. Start the job with run_in_background: "
    "true and a timeout of about 1.5 times its expected run, then end your "
    "turn: the harness notifies you when it exits. For CI, run "
    "`gh run watch <id> --exit-status` or `gh pr checks --watch` that way."
)
LOOPS = {"while", "until", "for"}
# Words that can come before the command word of a segment.
PREFIXES = {"do", "then", "else", "elif", "{", "}", "!", "time", "if"}
SHELLS = {"bash", "sh", "zsh"}
ASSIGNMENT = re.compile(r"[A-Za-z_][A-Za-z0-9_]*=")
# `<<EOF`, `<<-'EOF'` or `<<"EOF"`, then everything up to a line that is
# just that word.
HEREDOC = re.compile(r"<<-?\s*(['\"]?)(\w+)\1[^\n]*\n.*?^\s*\2\s*$", re.S | re.M)
RAW_LOOP = re.compile(r"\b(while|until|for)\b.*\bsleep\b", re.S)


def segments(command):
    # shlex reads a newline as plain whitespace, but it ends a command.
    text = HEREDOC.sub("", command).replace("\n", ";")
    lexer = shlex.shlex(text, posix=True, punctuation_chars=True)
    lexer.whitespace_split = True
    lexer.commenters = ""
    segment = []
    for token in lexer:
        # Runs of punctuation, such as `&&;` from a line ending in &&.
        if not token.strip(";&|()"):
            if segment:
                yield segment
            segment = []
        else:
            segment.append(token.strip("`"))
    if segment:
        yield segment


def program(token):
    return token.rsplit("/", 1)[-1]


def command_words(segment):
    """Yield (index, word) for each command word in a segment.

    A segment such as `while sleep 1` holds two: the loop keyword and the
    condition's command.
    """
    i = 0
    while i < len(segment):
        word = segment[i]
        if word in PREFIXES or ASSIGNMENT.match(word):
            i += 1
            continue
        yield i, program(word)
        if word in {"while", "until"}:
            i += 1
            continue
        return


def sleeps_in_loop(command):
    depth = 0
    for segment in segments(command):
        for i, word in command_words(segment):
            if word in LOOPS:
                depth += 1
            elif word == "done":
                depth = max(depth - 1, 0)
            elif word == "sleep" and depth:
                return True
            elif word in SHELLS and "-c" in segment[i + 1 :]:
                script_at = segment.index("-c", i + 1) + 1
                if script_at < len(segment) and sleeps_in_loop(segment[script_at]):
                    return True
    return False


def blocked(command):
    if "sleep" not in command:
        return False
    try:
        return sleeps_in_loop(command)
    except ValueError:
        return bool(RAW_LOOP.search(command))


def main():
    try:
        command = json.load(sys.stdin)["tool_input"]["command"]
    except Exception:
        return
    if isinstance(command, str) and blocked(command):
        print(
            json.dumps(
                {
                    "hookSpecificOutput": {
                        "hookEventName": "PreToolUse",
                        "permissionDecision": "deny",
                        "permissionDecisionReason": DENY_REASON,
                    }
                }
            )
        )


if __name__ == "__main__":
    main()
