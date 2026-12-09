import json
import os
import subprocess
import sys
import tempfile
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


# Commands run by a session of project `proj`, with HOME as the fake home.
OWN_MEMORY_ALLOW = [
    "rm ~/.claude/projects/proj/memory/stale.md",
    "rm -f $HOME/.claude/projects/proj/memory/a.md ${HOME}/.claude/projects/proj/memory/b.md",
    "rm -- '{home}/.claude/projects/proj/memory/-odd.md'",
    "rm {home}/.claude/projects/proj/memory/a.md && echo done",
]
OWN_MEMORY_DENY = [
    "rm ~/.claude/projects/other/memory/a.md",
    "rm -rf ~/.claude/projects/proj/memory",
    "rm -r ~/.claude/projects/proj/memory/a.md",
    "rm ~/.claude/projects/proj/memory/../proj.jsonl",
    "rm ~/.claude/projects/proj/memory/*.md",
    "rm $TMP/.claude/projects/proj/memory/a.md",
    "rm memory/a.md",
    "rm ~/.claude/projects/proj/memory/a.md notes.txt",
    "rm ~/.claude/projects/proj/memory/a.md; rm notes.txt",
    "sudo rm ~/.claude/projects/proj/memory/a.md",
    "rmdir ~/.claude/projects/proj/memory/sub",
]


def run_hook(command, transcript_path=None, home=None):
    payload = {"tool_input": {"command": command}}
    if transcript_path:
        payload["transcript_path"] = transcript_path
    env = {k: v for k, v in os.environ.items() if k != "CLAUDE_CONFIG_DIR"}
    if home:
        env["HOME"] = home
    result = subprocess.run(
        [sys.executable, str(HOOK)],
        input=json.dumps(payload),
        capture_output=True,
        text=True,
        check=True,
        env=env,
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


class OwnMemoryTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.home = os.path.realpath(tmp.name)
        self.transcript = f"{self.home}/.claude/projects/proj/session.jsonl"

    def hook(self, command):
        return run_hook(
            command.replace("{home}", self.home),
            transcript_path=self.transcript,
            home=self.home,
        )

    def test_allows_own_memory(self):
        for command in OWN_MEMORY_ALLOW:
            with self.subTest(command=command):
                self.assertEqual(self.hook(command), "")

    def test_denies_outside_own_memory(self):
        for command in OWN_MEMORY_DENY:
            with self.subTest(command=command):
                self.assertIn('"deny"', self.hook(command))

    def test_subagent_transcript_maps_to_project(self):
        self.transcript = (
            f"{self.home}/.claude/projects/proj/sess/subagents/agent-1.jsonl"
        )
        self.assertEqual(self.hook("rm ~/.claude/projects/proj/memory/a.md"), "")

    def test_denies_transcript_outside_claude_projects(self):
        self.transcript = f"{self.home}/elsewhere/projects/proj/session.jsonl"
        self.assertIn(
            '"deny"', self.hook("rm {home}/elsewhere/projects/proj/memory/a.md")
        )

    def test_denies_on_malformed_transcript(self):
        for transcript in [123, ["a"], {"a": 1}]:
            with self.subTest(transcript=transcript):
                self.transcript = transcript
                self.assertIn(
                    '"deny"', self.hook("rm ~/.claude/projects/proj/memory/a.md")
                )

    def test_denies_without_transcript(self):
        output = run_hook("rm ~/.claude/projects/proj/memory/a.md", home=self.home)
        self.assertIn('"deny"', output)


class FailClosedTest(unittest.TestCase):
    def raw_hook(self, stdin):
        result = subprocess.run(
            [sys.executable, str(HOOK)],
            input=stdin,
            capture_output=True,
            text=True,
            check=True,
        )
        return result.stdout

    def test_denies_unreadable_payload(self):
        self.assertIn('"deny"', self.raw_hook("not json"))

    def test_allows_non_rm_command_after_failure(self):
        payload = {"tool_input": {"command": "ls"}, "transcript_path": 123}
        self.assertEqual(self.raw_hook(json.dumps(payload)), "")


if __name__ == "__main__":
    unittest.main()
