"""disk-cleanup.py against real git checkouts in a temporary directory."""
import importlib.util
import os
import pathlib
import shutil
import subprocess
import tempfile
import time
import unittest
from unittest import mock

HERE = pathlib.Path(__file__).parent
spec = importlib.util.spec_from_file_location("disk_cleanup", HERE / "disk-cleanup.py")
cleanup = importlib.util.module_from_spec(spec)
spec.loader.exec_module(cleanup)

ENV = {**os.environ, "GIT_CONFIG_GLOBAL": "/dev/null", "GIT_CONFIG_SYSTEM": "/dev/null",
       "GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t", "GIT_COMMITTER_NAME": "t", "GIT_COMMITTER_EMAIL": "t"}


def git(path, *args):
    subprocess.run(["git", "-C", str(path), *args], check=True, capture_output=True, env=ENV)


class Policy(unittest.TestCase):
    def test_tiers_follow_free_space(self):
        tiers = cleanup.load_policy(HERE / "policy.json")["tiers"]
        for free, name in [(40, "normal"), (14, "elevated"), (6, "critical"), (1.2, "emergency")]:
            self.assertEqual(cleanup.tier(tiers, free)["name"], name)

    def test_another_users_checkout_is_reported(self):
        error = subprocess.CalledProcessError(128, "git", stderr="fatal: detected dubious ownership")
        with tempfile.TemporaryDirectory() as path, mock.patch.object(cleanup, "git", side_effect=error):
            os.mkdir(os.path.join(path, ".git"))
            self.assertEqual(cleanup.git_reason(path), "ownership")


# The cluster-validate test image (python:3.12-slim) has no git.
@unittest.skipUnless(shutil.which("git"), "needs git")
class Checkouts(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = pathlib.Path(tmp.name) / "src"
        self.remote = pathlib.Path(tmp.name) / "remote.git"
        subprocess.run(["git", "init", "-q", "--bare", str(self.remote)], check=True, env=ENV)

    def clone(self, name):
        """A clean, pushed checkout whose origin looks like a network remote."""
        path = self.root / name
        path.mkdir(parents=True)
        git(path, "init", "-q", "-b", name.replace("/", "-"))
        (path / "file").write_text("one\n")
        git(path, "add", "file")
        git(path, "commit", "-qm", "one")
        git(path, "remote", "add", "origin", str(self.remote))
        git(path, "push", "-q", "origin", "HEAD")
        git(path, "remote", "set-url", "origin", "https://example.invalid/repo.git")
        return path

    def scan(self, idle_days=7, later_days=30):
        rows = cleanup.scan([str(self.root)], idle_days, time.time() + later_days * 86400)
        return {os.path.relpath(r["path"], self.root): r["skip"] for r in rows}

    def test_only_clean_pushed_idle_checkouts_are_candidates(self):
        self.clone("org/clean")
        (self.clone("dirty") / "file").write_text("two\n")
        (self.clone("untracked") / "new").write_text("x")
        git(self.clone("unpushed"), "commit", "-qm", "two", "--allow-empty")
        side = self.clone("side-branch")
        git(side, "checkout", "-qb", "side")
        git(side, "commit", "-qm", "two", "--allow-empty")
        git(side, "checkout", "-q", "side-branch")
        stash = self.clone("stash")
        (stash / "file").write_text("two\n")
        git(stash, "stash")
        hidden = self.clone("hidden")
        git(hidden, "update-index", "--assume-unchanged", "file")
        (hidden / "file").write_text("two\n")
        git(self.clone("local-remote"), "remote", "set-url", "origin", str(self.remote))
        git(self.clone("worktree"), "worktree", "add", "-q", str(self.root.parent / "linked"))
        outer = self.clone("nested")
        (outer / ".git" / "info" / "exclude").write_text("inner/\n")
        git(outer, "init", "-q", "inner")
        (self.clone("broken") / ".git" / "HEAD").write_text("junk\n")
        self.assertEqual(self.scan(), {
            "org/clean": None, "dirty": "dirty", "untracked": "dirty", "unpushed": "unpushed",
            "side-branch": "unpushed", "stash": "stash", "hidden": "hidden changes",
            "local-remote": "no network remote", "worktree": "has linked worktrees",
            "nested": "nested repository", "broken": "git failed"})
        # Nothing was deleted.
        self.assertEqual(len(list(self.root.glob("**/file"))), 11)

    def test_recently_touched_checkout_is_skipped(self):
        self.clone("fresh")
        self.assertEqual(self.scan(later_days=1), {"fresh": "not idle"})


if __name__ == "__main__":
    unittest.main()
