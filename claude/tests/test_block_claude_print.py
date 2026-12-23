import json
import subprocess
import sys
import unittest
from pathlib import Path

HOOK = Path(__file__).resolve().parent.parent / "bin" / "block-claude-print.py"

DENY = [
    'claude -p "summarize README.md"',
    "claude --print 'list the TODOs'",
    '/usr/local/bin/claude -p "hello"',
    '~/.local/bin/claude -p "hello"',
    'cd app && claude -p "explain main.py"',
    'claude --model haiku -p "say hi"',
    "claude --model haiku --print 'say hi'",
    "claude -cp 'keep going'",
    "bash -c 'claude -p \"review the diff\"'",
    "sh -c 'cd app; claude --print hi'",
    "CLAUDE_CONFIG_DIR=/tmp/c claude -p hi",
    "timeout 300 claude -p 'run the tests'",
    "env FOO=1 claude -p hi",
    'echo "fix lint" | claude -p',
    "git status\nclaude -p 'what changed?'",
    "claude -p 'unbalanced",
]
ALLOW = [
    "claude --version",
    "claude mcp list",
    "claude auth login",
    "claude",
    "claude 'fix the failing test'",
    "git commit -m 'stop using claude -p'",
    "git commit -m 'Deny claude --print in hooks'",
    "cat > notes.md <<'EOF'\nRun claude -p to get a summary.\nEOF",
    "grep -rn 'claude -p' docs/",
    "tmux new-session -d -s review claude",
    "tmux send-keys -t review 'summarize the diff' Enter",
    "tmux capture-pane -p -t review",
    "claude mcp add demo -- npx demo-server -p 8080",
    "ls -p ~/.claude",
]


def run_hook(stdin):
    result = subprocess.run(
        [sys.executable, str(HOOK)],
        input=stdin,
        capture_output=True,
        text=True,
        check=True,
    )
    return result.stdout


def hook(command):
    return run_hook(json.dumps({"tool_input": {"command": command}}))


class BlockClaudePrintTest(unittest.TestCase):
    def test_denies(self):
        for command in DENY:
            with self.subTest(command=command):
                output = json.loads(hook(command))
                self.assertEqual(
                    output["hookSpecificOutput"]["permissionDecision"], "deny"
                )

    def test_allows(self):
        for command in ALLOW:
            with self.subTest(command=command):
                self.assertEqual(hook(command), "")

    def test_reason_points_to_tmux(self):
        reason = json.loads(hook("claude -p hi"))["hookSpecificOutput"][
            "permissionDecisionReason"
        ]
        self.assertIn("tmux new-session -d", reason)
        self.assertIn("tmux send-keys", reason)
        self.assertIn("tmux capture-pane -p", reason)

    def test_allows_unreadable_payload(self):
        self.assertEqual(run_hook("not json"), "")


if __name__ == "__main__":
    unittest.main()
