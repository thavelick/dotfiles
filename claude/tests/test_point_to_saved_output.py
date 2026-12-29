import json
import subprocess
import sys
import unittest
from pathlib import Path

HOOK = Path(__file__).resolve().parent.parent / "bin" / "point-to-saved-output.py"
SAVED = "/home/user/.claude/projects/p/s/tool-results/b1.txt"


def run_hook(stdin):
    result = subprocess.run(
        [sys.executable, str(HOOK)],
        input=stdin,
        capture_output=True,
        text=True,
        check=True,
    )
    return result.stdout


def hook(response):
    payload = {
        "hook_event_name": "PostToolUse",
        "tool_name": "Bash",
        "tool_input": {"command": "git diff main"},
        "tool_response": response,
    }
    return run_hook(json.dumps(payload))


class PointToSavedOutputTest(unittest.TestCase):
    def test_names_saved_file_and_size(self):
        output = json.loads(
            hook(
                {
                    "stdout": "x" * 30000,
                    "stderr": "",
                    "persistedOutputPath": SAVED,
                    "persistedOutputSize": 156000,
                }
            )
        )["hookSpecificOutput"]
        self.assertEqual(output["hookEventName"], "PostToolUse")
        self.assertIn(SAVED, output["additionalContext"])
        self.assertIn("156,000 bytes", output["additionalContext"])
        self.assertIn("Read tool", output["additionalContext"])
        self.assertIn("grep", output["additionalContext"])
        self.assertIn("separate calls", output["additionalContext"])

    def test_names_saved_file_without_size(self):
        output = json.loads(hook({"stdout": "", "persistedOutputPath": SAVED}))
        self.assertIn(SAVED, output["hookSpecificOutput"]["additionalContext"])

    def test_silent_for_small_output(self):
        self.assertEqual(hook({"stdout": "small", "stderr": ""}), "")

    def test_silent_for_unexpected_response(self):
        self.assertEqual(hook("plain text"), "")
        self.assertEqual(hook({"persistedOutputPath": ""}), "")

    def test_silent_for_unreadable_payload(self):
        self.assertEqual(run_hook("not json"), "")


if __name__ == "__main__":
    unittest.main()
