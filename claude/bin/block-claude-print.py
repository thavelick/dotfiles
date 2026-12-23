#!/usr/bin/env python3
"""Deny a Bash command that runs Claude Code in print mode.

Registered as a PreToolUse hook on Bash. `claude -p` runs a whole agent
session headless and hands back only its last message, so the calling agent
can't see the session work, steer it or answer its questions. The deny
reason points to an interactive session in tmux instead.

A command counts when `claude` (or a path ending in it, such as
`~/.local/bin/claude`) runs as a command and a `-p` or `--print` flag, or a
short-flag cluster such as `-cp`, comes before any `--`. The command may sit
after `cd x &&`, variable assignments, or wrappers such as `env`, `nohup` or
`timeout 60`. The script given to `bash -c`, `sh -c` or `zsh -c` is checked
the same way. `claude` without print mode, such as `claude --version` or
`claude mcp list`, stays allowed.

Tokenizes with shlex, so `claude -p` inside a quoted string, such as a
commit message, never matches. Heredoc bodies are dropped before lexing. A
command shlex can't parse (unbalanced quotes) falls back to a regex on the
raw text.
"""

import json
import re
import shlex
import sys

DENY_REASON = (
    "Don't run Claude Code in print mode (`claude -p` / `claude --print`): "
    "it hides the session's work and can't take follow-up input. Drive an "
    "interactive `claude` session in tmux instead. Start it with "
    "`tmux new-session -d -s <name> claude`, send the prompt with "
    "`tmux send-keys -t <name> '<prompt>' Enter`, and read the result with "
    "`tmux capture-pane -p -t <name>`."
)
# Words that can come before the command word of a segment.
PREFIXES = {"do", "then", "else", "elif", "{", "}", "!", "time", "if", "while", "until"}
# Commands that run the command after their own flags.
WRAPPERS = {"env", "command", "exec", "nohup", "nice", "caffeinate"}
# Wrappers that also take one operand, such as a duration, before the command.
WRAPPERS_WITH_OPERAND = {"timeout", "gtimeout"}
SHELLS = {"bash", "sh", "zsh"}
ASSIGNMENT = re.compile(r"[A-Za-z_][A-Za-z0-9_]*=")
# `<<EOF`, `<<-'EOF'` or `<<"EOF"`, then everything up to a line that is
# just that word.
HEREDOC = re.compile(r"<<-?\s*(['\"]?)(\w+)\1[^\n]*\n.*?^\s*\2\s*$", re.S | re.M)
# `-p`, `--print`, or a cluster of short flags that holds p, such as `-cp`.
PRINT_FLAG = re.compile(r"--print|-[a-zA-Z]*p[a-zA-Z]*")
# claude as a command word, then a print flag before the next separator.
RAW_PRINT = re.compile(
    r"(?:^|[\s;&|(/])claude(?:\s+[^;&|\n]*?)?\s(?:--print|-[a-zA-Z]*p[a-zA-Z]*)(?:\s|$)"
)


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


def command_word(segment):
    """Return (index, program) of the segment's command word, or None."""
    i = 0
    while i < len(segment):
        word = segment[i]
        name = program(word)
        if word in PREFIXES or ASSIGNMENT.match(word):
            i += 1
        elif name in WRAPPERS or name in WRAPPERS_WITH_OPERAND:
            i += 1
            while i < len(segment) and (
                segment[i].startswith("-") or ASSIGNMENT.match(segment[i])
            ):
                i += 1
            if name in WRAPPERS_WITH_OPERAND:
                i += 1
        else:
            return i, name
    return None


def prints(args):
    for arg in args:
        if arg == "--":
            return False
        if PRINT_FLAG.fullmatch(arg):
            return True
    return False


def runs_print_mode(command):
    for segment in segments(command):
        found = command_word(segment)
        if found is None:
            continue
        i, name = found
        args = segment[i + 1 :]
        if name == "claude" and prints(args):
            return True
        if name in SHELLS and "-c" in args:
            script_at = args.index("-c") + 1
            if script_at < len(args) and runs_print_mode(args[script_at]):
                return True
    return False


def blocked(command):
    if "claude" not in command:
        return False
    try:
        return runs_print_mode(command)
    except ValueError:
        return bool(RAW_PRINT.search(HEREDOC.sub("", command)))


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
