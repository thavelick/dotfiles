import json
import os
import subprocess
import tempfile
import unittest
from pathlib import Path

HOOK = Path(__file__).resolve().parent.parent / "bin" / "writing-skills-check"
UNSLOP = '{"name":"Skill","input":{"skill":"unslop-prose"}}\n'
FOR_AGENTS = '{"name":"Skill","input":{"skill": "pocock-writing-for-agents"}}\n'
# A git hook that runs these tests sets GIT_DIR and GIT_INDEX_FILE, which
# would point the hook under test at this repo instead of the temp one.
ENV = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}


class WritingSkillsCheckTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.repo = self.root / "repo"
        self.repo.mkdir()
        subprocess.run(["git", "init", "-q", str(self.repo)], check=True, env=ENV)
        self.transcript = self.root / "session.jsonl"
        self.transcript.write_text('{"type":"user"}\n')

    def stage(self, name):
        path = self.repo / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("text\n")
        subprocess.run(["git", "-C", str(self.repo), "add", name], check=True, env=ENV)

    def hook(self, command, **extra):
        return self.run_hook("Bash", {"command": command}, **extra)

    def pr_tool(self, **extra):
        tool_input = {"title": "Add a widget", "body": "Adds a widget."}
        return self.run_hook("mcp__t3-code__pull_request_create", tool_input, **extra)

    def run_hook(self, tool_name, tool_input, **extra):
        payload = {
            "tool_name": tool_name,
            "tool_input": tool_input,
            "transcript_path": str(self.transcript),
            "cwd": str(self.repo),
            **extra,
        }
        return subprocess.run(
            [str(HOOK)],
            input=json.dumps(payload),
            capture_output=True,
            text=True,
            env=ENV,
        )

    def assertBlocked(self, result, skill):
        self.assertEqual(result.returncode, 2)
        self.assertIn(skill, result.stderr)

    def test_pr_create_needs_unslop(self):
        self.assertBlocked(self.hook("gh pr create --fill"), "/unslop-prose")
        self.transcript.write_text(UNSLOP)
        self.assertEqual(self.hook("gh pr create --fill").returncode, 0)

    def test_agent_doc_commit_needs_writing_for_agents(self):
        self.stage("CLAUDE.md")
        self.assertBlocked(self.hook("git commit -m x"), "/pocock-writing-for-agents")
        self.transcript.write_text(FOR_AGENTS)
        self.assertEqual(self.hook("git commit -m x").returncode, 0)

    def test_prose_commit_needs_unslop(self):
        self.stage("notes/README.md")
        self.assertBlocked(self.hook("git commit -m x"), "/unslop-prose")

    def test_commit_without_markdown_passes(self):
        self.stage("script.sh")
        self.assertEqual(self.hook("git commit -m x").returncode, 0)

    def test_mention_in_message_passes(self):
        self.assertEqual(self.hook("echo 'then run gh pr create'").returncode, 0)

    def test_override_passes(self):
        result = self.hook("WRITING_SKILLS_DONE=1 gh pr create --fill")
        self.assertEqual(result.returncode, 0)

    def write_subagent_transcript(self):
        subagents = self.root / "session" / "subagents"
        subagents.mkdir(parents=True)
        (subagents / "agent-abc.jsonl").write_text(UNSLOP)

    def test_subagent_transcript_counts(self):
        self.write_subagent_transcript()
        self.assertEqual(self.hook("gh pr create", agent_id="abc").returncode, 0)

    def test_pr_tool_needs_unslop(self):
        result = self.pr_tool()
        self.assertBlocked(result, "/unslop-prose")
        self.assertNotIn("WRITING_SKILLS_DONE", result.stderr)

    def test_pr_tool_passes_after_unslop(self):
        self.transcript.write_text(UNSLOP)
        self.assertEqual(self.pr_tool().returncode, 0)

    def test_pr_tool_subagent_transcript_counts(self):
        self.write_subagent_transcript()
        self.assertEqual(self.pr_tool(agent_id="abc").returncode, 0)


if __name__ == "__main__":
    unittest.main()
