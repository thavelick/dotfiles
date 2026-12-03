#!/usr/bin/env python3
"""Deny rm and rmdir in favour of trashit, but let git rm through.

Registered as a PreToolUse hook on Bash. An rm or rmdir word anywhere in a
command denies it, which covers `xargs rm`, `sudo rm`, `find -exec rm` and
`/bin/rm`. The exception is an rm that comes after `git` in the same
command, as in `git rm` or `git -C dir rm`: git can restore a tracked file
it deletes, so the trash adds no safety.

Tokenizes with shlex, so rm inside a quoted string, such as a commit
message, is part of a longer argument and never matches. Heredoc bodies are
dropped before lexing. A command shlex can't parse (unbalanced quotes) falls
back to a plain word match on the raw text.
"""

import json
import re
import shlex
import sys

DENY_REASON = (
    "Use trashit instead of rm/rmdir — moves items to trash for safety. "
    "git rm is allowed."
)
BLOCKED = {"rm", "rmdir"}
SEPARATORS = {";", "&&", "||", "|", "&", "(", ")", "\n", "|&", ";;"}
# `<<EOF`, `<<-'EOF'` or `<<"EOF"`, then everything up to a line that is
# just that word.
HEREDOC = re.compile(r"<<-?\s*(['\"]?)(\w+)\1[^\n]*\n.*?^\s*\2\s*$", re.S | re.M)
# rm or rmdir as a whole word: start of text or a space or ;&|( before it,
# then a space or end of text after it.
RAW_RM = re.compile(r"(^|[\s;&|(])(rm|rmdir)(\s|$)")


def segments(command):
    lexer = shlex.shlex(HEREDOC.sub("", command), posix=True, punctuation_chars=True)
    lexer.whitespace_split = True
    lexer.commenters = ""
    segment = []
    for token in lexer:
        if token in SEPARATORS:
            if segment:
                yield segment
            segment = []
        else:
            segment.append(token.strip("`"))
    if segment:
        yield segment


def program(token):
    return token.rsplit("/", 1)[-1]


def runs_rm(segment):
    seen_git = False
    for token in segment:
        name = program(token)
        if name == "git":
            seen_git = True
        elif name in BLOCKED and not seen_git:
            return True
    return False


def blocked(command):
    try:
        return any(runs_rm(segment) for segment in segments(command))
    except ValueError:
        return bool(RAW_RM.search(command))


def main():
    payload = json.load(sys.stdin)
    command = payload.get("tool_input", {}).get("command") or ""
    if "rm" in command and blocked(command):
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
