import json
import subprocess
import sys
import unittest
from pathlib import Path

HOOK = Path(__file__).resolve().parent.parent / "bin" / "block-sleep-loop.py"

DENY = [
    "until curl -sf localhost:8080/health; do sleep 5; done",
    "for i in $(seq 100); do test -f out.txt && break; sleep 5; done",
    "while true; do make check && break; sleep 2; done",
    "while ! grep -q ready app.log\ndo\n  sleep 1\ndone",
    "while sleep 10; do gh run view 42; done",
    "for f in a b; do for g in c d; do echo $f$g; done; /bin/sleep 1; done",
    "cd app && until [ -e done.flag ]; do echo waiting; sleep 3; done | tail -1",
    "bash -c 'until test -e x; do sleep 1; done'",
    "for i in 1 2 3; do X=1 sleep 1; done",
    "while true; do make check &&\n  sleep 2; done",
    "while true; do sleep 'unbalanced; done",
]
ALLOW = [
    "sleep 5",
    "sleep 5 && make test",
    "for f in *.md; do wc -l $f; done",
    "while read -r line; do echo $line; done < list.txt; sleep 1",
    "git commit -m 'Block sleep inside while loops'",
    "gh run watch 42 --exit-status",
    "python3 -c 'import time\nfor i in range(3): time.sleep(1)'",
    "cat > notes.md <<'EOF'\nwhile true; do sleep 1; done\nEOF",
    "echo done; sleep 1",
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


class BlockSleepLoopTest(unittest.TestCase):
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

    def test_reason_points_to_background_notification(self):
        reason = json.loads(hook("while true; do sleep 1; done"))["hookSpecificOutput"][
            "permissionDecisionReason"
        ]
        self.assertIn("run_in_background", reason)
        self.assertIn("notifies you", reason)

    def test_allows_unreadable_payload(self):
        self.assertEqual(run_hook("not json"), "")


if __name__ == "__main__":
    unittest.main()
