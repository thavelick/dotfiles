import json
import subprocess
import sys
import unittest
from pathlib import Path

HOOK = Path(__file__).resolve().parent.parent / "bin" / "block-rm.py"

DENY = [
    "rm -rf build",
    "ls && rmdir tmp",
    "git rm a.txt; rm b.txt",
    "find . -name '*.tmp' | xargs rm",
    "find . -name '*.tmp' -exec rm {} \\;",
    "sudo rm -r /opt/old",
    "/bin/rm notes.txt",
    "echo $(rm x)",
    "echo `rm x`",
    "(cd dist && rm app.js)",
    "rm 'unbalanced",
]
ALLOW = [
    "git rm -r --cached cache/",
    "git rm old.txt",
    "git  rm x",
    "git -C repo rm old.txt",
    "trashit build",
    "echo firmware",
    "git commit -m 'stop using rm here'",
    "cat > notes.md <<'EOF'\nrm is blocked\nEOF",
]


def run_hook(command):
    payload = json.dumps({"tool_input": {"command": command}})
    result = subprocess.run(
        [sys.executable, str(HOOK)],
        input=payload,
        capture_output=True,
        text=True,
        check=True,
    )
    return result.stdout


class BlockRmTest(unittest.TestCase):
    def test_denies(self):
        for command in DENY:
            with self.subTest(command=command):
                output = json.loads(run_hook(command))
                self.assertEqual(
                    output["hookSpecificOutput"]["permissionDecision"], "deny"
                )

    def test_allows(self):
        for command in ALLOW:
            with self.subTest(command=command):
                self.assertEqual(run_hook(command), "")


if __name__ == "__main__":
    unittest.main()
