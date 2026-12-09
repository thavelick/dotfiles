#!/usr/bin/env python3
"""Deny rm and rmdir in favour of trashit, but let git rm through.

Registered as a PreToolUse hook on Bash. An rm or rmdir word anywhere in a
command denies it, which covers `xargs rm`, `sudo rm`, `find -exec rm` and
`/bin/rm`. There are two exceptions:

- An rm that comes after `git` in the same command, as in `git rm` or
  `git -C dir rm`: git can restore a tracked file it deletes, so the trash
  adds no safety.
- A plain rm whose every path is a file in the session's own memory
  directory, `~/.claude/projects/<project>/memory/`, so agents can delete
  stale memories. Paths must be absolute or start with `~` or `$HOME`, and
  may not hold globs or other variables. The project comes from the hook
  payload's transcript_path, which must sit under Claude's projects
  directory (`$CLAUDE_CONFIG_DIR/projects`, or `~/.claude/projects`).

If the hook itself fails, it denies any command containing rm, or every
command when it can't read one: Claude Code runs the command when a hook
crashes.

Tokenizes with shlex, so rm inside a quoted string, such as a commit
message, is part of a longer argument and never matches. Heredoc bodies are
dropped before lexing. A command shlex can't parse (unbalanced quotes) falls
back to a plain word match on the raw text.
"""

import json
import os
import re
import shlex
import sys
from pathlib import Path

DENY_REASON = (
    "Use trashit instead of rm/rmdir — moves items to trash for safety. "
    "git rm is allowed, and so is rm on files in your own memory directory."
)
BLOCKED = {"rm", "rmdir"}
SEPARATORS = {";", "&&", "||", "|", "&", "(", ")", "\n", "|&", ";;"}
# `<<EOF`, `<<-'EOF'` or `<<"EOF"`, then everything up to a line that is
# just that word.
HEREDOC = re.compile(r"<<-?\s*(['\"]?)(\w+)\1[^\n]*\n.*?^\s*\2\s*$", re.S | re.M)
# rm or rmdir as a whole word: start of text or a space or ;&|( before it,
# then a space or end of text after it.
RAW_RM = re.compile(r"(^|[\s;&|(])(rm|rmdir)(\s|$)")
# Flags that can't reach past the named files: force, verbose, interactive.
SAFE_RM_FLAGS = re.compile(r"-[fvi]+")
# `$HOME` or `${HOME}` at the start, then a slash or the end.
HOME_VAR = re.compile(r"^\$(HOME|\{HOME\})(?=/|$)")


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


def projects_root():
    config = os.environ.get("CLAUDE_CONFIG_DIR") or os.path.expanduser("~/.claude")
    return Path(os.path.realpath(config)) / "projects"


def memory_dir(transcript_path):
    """The memory directory of the project that owns the transcript.

    Only a transcript under Claude's own projects directory counts.
    """
    if not transcript_path:
        return None
    root = projects_root()
    try:
        parts = Path(os.path.realpath(transcript_path)).relative_to(root).parts
    except ValueError:
        return None
    # The project directory, then at least the transcript file below it.
    if len(parts) < 2:
        return None
    return root / parts[0] / "memory"


def in_memory_dir(arg, memory):
    path = os.path.expanduser(HOME_VAR.sub("~", arg))
    if not os.path.isabs(path) or re.search(r"[$*?\[]", path):
        return False
    path = Path(os.path.normpath(path))
    # Resolve symlinks in the parent only: rm on a symlink removes the link.
    return Path(os.path.realpath(path.parent)) == memory


def removes_own_memory(segment, memory):
    if memory is None or segment[0] != "rm":
        return False
    args = segment[1:]
    if "--" in args:
        split = args.index("--")
        flags, paths = args[:split], args[split + 1 :]
    else:
        flags = [a for a in args if a.startswith("-")]
        paths = [a for a in args if not a.startswith("-")]
    return (
        bool(paths)
        and all(SAFE_RM_FLAGS.fullmatch(flag) for flag in flags)
        and all(in_memory_dir(path, memory) for path in paths)
    )


def runs_rm(segment, memory):
    if removes_own_memory(segment, memory):
        return False
    seen_git = False
    for token in segment:
        name = program(token)
        if name == "git":
            seen_git = True
        elif name in BLOCKED and not seen_git:
            return True
    return False


def blocked(command, memory=None):
    try:
        return any(runs_rm(segment, memory) for segment in segments(command))
    except ValueError:
        return bool(RAW_RM.search(command))


def should_deny(payload):
    command = payload.get("tool_input", {}).get("command") or ""
    memory = memory_dir(payload.get("transcript_path"))
    return "rm" in command and blocked(command, memory)


def fallback_command(raw):
    """The command from a payload the hook failed on, or None if unreadable."""
    try:
        command = json.loads(raw)["tool_input"]["command"]
    except Exception:
        return None
    return command if isinstance(command, str) else None


def main():
    raw = sys.stdin.read()
    try:
        deny = should_deny(json.loads(raw))
    except Exception:
        # Claude Code runs the command when a hook crashes, so fail closed.
        command = fallback_command(raw)
        deny = command is None or "rm" in command
    if deny:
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
