import contextlib
import importlib.util
import io
import os
import subprocess
import sys
import tempfile
import time
import unittest
from importlib.machinery import SourceFileLoader
from pathlib import Path
from unittest import mock

SCRIPT = Path(__file__).resolve().parent.parent / "bin" / "clean-scratch"
DAY = 24 * 60 * 60


def load_script():
    loader = SourceFileLoader("clean_scratch", str(SCRIPT))
    module = importlib.util.module_from_spec(
        importlib.util.spec_from_loader(loader.name, loader)
    )
    with mock.patch.object(sys, "dont_write_bytecode", True):
        loader.exec_module(module)
    return module


clean_scratch = load_script()


class CleanScratchTest(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.home = Path(folder.name).resolve()
        self.projects = self.home / "Projects"
        self.trash = self.home / (
            ".Trash" if sys.platform == "darwin" else ".cache/trash"
        )
        self.trash.mkdir(parents=True)

    def write(self, path, days_old=0):
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(path.name)
        edited = time.time() - days_old * DAY
        os.utime(path, (edited, edited))
        return path

    def run_script(self, *args, days_later=0):
        """Run as if days_later days had passed, since a test can't backdate a move."""
        self.output = io.StringIO()
        with (
            mock.patch.dict(os.environ, {"HOME": str(self.home)}),
            contextlib.redirect_stdout(self.output),
            contextlib.redirect_stderr(self.output),
        ):
            return clean_scratch.main(list(args), now=time.time() + days_later * DAY)

    def trashed(self):
        return sorted(path.name for path in self.trash.iterdir())

    def test_moves_old_scratch_items_and_keeps_recent_ones(self):
        old = self.write(self.projects / "app/scratch/old.txt", days_old=31)
        recent = self.write(self.projects / "app/scratch/recent.txt", days_old=29)
        self.assertEqual(self.run_script(), 0)
        self.assertFalse(old.exists())
        self.assertTrue(recent.exists())
        self.assertEqual(self.trashed(), ["app-old.txt"])

    def test_one_recent_file_keeps_its_whole_folder(self):
        old = self.write(self.projects / "app/scratch/1/a/old.txt", days_old=90)
        self.write(self.projects / "app/scratch/1/b/recent.txt", days_old=1)
        self.run_script()
        self.assertTrue(old.exists())

    def test_scratch_item_is_deleted_thirty_days_after_its_move(self):
        self.write(self.projects / "app/scratch/1/old.txt", days_old=90)
        self.run_script()
        self.run_script(days_later=29)
        self.assertEqual(self.trashed(), ["app-1"])
        self.run_script(days_later=31)
        self.assertEqual(self.trashed(), [])

    def test_old_file_trashed_today_stays(self):
        old = self.write(self.home / "old.txt", days_old=400)
        old.rename(self.trash / "old.txt")
        self.run_script()
        self.assertEqual(self.trashed(), ["old.txt"])

    def test_deletes_from_project_trash(self):
        item = self.write(self.projects / "app/.Trash/old.txt")
        self.run_script(days_later=31)
        self.assertFalse(item.exists())

    def test_covers_worktrees_but_not_deeper_scratch_folders(self):
        items = [
            self.write(self.projects / path, days_old=60)
            for path in (
                "app-worktrees/one/scratch/a",
                "app-wt/two/scratch/b",
                "app/build/scratch/c",
            )
        ]
        self.run_script()
        self.assertEqual([item.exists() for item in items], [False, False, True])

    def test_leaves_project_cache_folder_alone(self):
        item = self.write(self.projects / "app/.cache/state/a.json", days_old=400)
        self.run_script(days_later=400)
        self.assertTrue(item.exists())

    def test_name_clash_keeps_both_items(self):
        self.write(self.trash / "app-1/first.txt")
        self.write(self.projects / "app/scratch/1/second.txt", days_old=60)
        self.run_script()
        self.assertEqual(self.trashed(), ["app-1", "app-1-2"])

    def git(self, *args):
        env = clean_scratch.env_without_git()
        subprocess.run(["git", *args], check=True, env=env)

    def make_repo_with_tracked_file(self):
        project = self.projects / "app"
        tracked = self.write(project / "scratch/kept/a.txt", days_old=60)
        self.git("init", "-q", project)
        self.git("-C", project, "add", tracked)
        return tracked

    def test_leaves_items_that_git_tracks(self):
        tracked = self.make_repo_with_tracked_file()
        untracked = self.write(self.projects / "app/scratch/b.txt", days_old=60)
        self.run_script()
        self.assertTrue(tracked.exists())
        self.assertFalse(untracked.exists())

    def test_leaves_tracked_items_when_run_from_a_git_hook(self):
        tracked = self.make_repo_with_tracked_file()
        self.git("init", "-q", self.home / "other")
        with mock.patch.dict(os.environ, {"GIT_DIR": str(self.home / "other/.git")}):
            self.run_script()
        self.assertTrue(tracked.exists())

    def test_leaves_scratch_alone_when_git_fails(self):
        item = self.write(self.projects / "app/scratch/a.txt", days_old=60)
        (self.projects / "app/.git").write_text("gitdir: /nowhere")
        self.assertEqual(self.run_script(), 1)
        self.assertTrue(item.exists())

    def test_symlink_goes_and_its_target_stays(self):
        target = self.write(self.home / "keep/a.txt", days_old=90)
        (self.trash / "link").symlink_to(target.parent)
        (self.projects / "app").mkdir(parents=True)
        (self.projects / "app/scratch").symlink_to(target.parent)
        self.run_script(days_later=31)
        self.assertEqual(self.trashed(), [])
        self.assertTrue(target.exists())

    def test_deletes_folder_without_write_permission(self):
        item = self.write(self.trash / "locked/a.txt")
        item.parent.chmod(0o555)
        self.assertEqual(self.run_script(days_later=31), 0)
        self.assertEqual(self.trashed(), [])

    def test_dry_run_lists_items_and_changes_nothing(self):
        scratch = self.write(self.projects / "app/scratch/old.txt", days_old=90)
        trashed = self.write(self.trash / "gone.txt")
        self.assertEqual(self.run_script("--dry-run", days_later=31), 0)
        self.assertTrue(scratch.exists() and trashed.exists())
        self.assertIn(str(scratch), self.output.getvalue())
        self.assertIn(str(trashed), self.output.getvalue())

    def test_reports_a_failure_and_cleans_the_rest(self):
        self.write(self.trash / "a-stuck.txt")
        self.write(self.trash / "b-fine.txt")
        real_delete = clean_scratch.delete

        def delete(item):
            if item.name == "a-stuck.txt":
                raise PermissionError("stuck")
            real_delete(item)

        with mock.patch.object(clean_scratch, "delete", delete):
            self.assertEqual(self.run_script(days_later=31), 1)
        self.assertEqual(self.trashed(), ["a-stuck.txt"])
        self.assertIn("stuck", self.output.getvalue())


if __name__ == "__main__":
    unittest.main()
