#!/usr/bin/env python3
"""Point the agent at the file the harness saved for an oversized Bash output.

Registered as a PostToolUse hook on Bash. When an output passes the
harness's limit, the harness saves all of it to a file and shows the agent
only part. Agents tend to miss the file and run the same command again in
slices. The Bash tool_response carries persistedOutputPath and
persistedOutputSize only in that case, so this hook adds a note naming the
file whenever they're present.
"""

import json
import sys


def note(response):
    if not isinstance(response, dict):
        return None
    path = response.get("persistedOutputPath")
    if not isinstance(path, str) or not path:
        return None
    size = response.get("persistedOutputSize")
    size_text = f"{size:,} bytes" if isinstance(size, int) else "too long"
    return (
        f"This output was {size_text}, so you saw only part of it. The harness "
        f"saved all of it to {path}. Read that file with the Read tool, using "
        "offset and limit to take it in ranges, rather than running the "
        "command again."
    )


def main():
    try:
        response = json.load(sys.stdin)["tool_response"]
    except Exception:
        return
    text = note(response)
    if text:
        print(
            json.dumps(
                {
                    "hookSpecificOutput": {
                        "hookEventName": "PostToolUse",
                        "additionalContext": text,
                    }
                }
            )
        )


if __name__ == "__main__":
    main()
