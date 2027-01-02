"""disk-cleanup.py against real git checkouts in a temporary directory."""
import importlib.util
import os
import pathlib
import shutil
import subprocess
import tempfile
import time
import types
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


class Scan(unittest.TestCase):
    """Checkouts with an empty .git and a git that calls them clean and pushed,
    so that these run where git is not installed."""

    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = pathlib.Path(tmp.name).resolve() / "src"
        self.root.mkdir()
        patch = mock.patch.object(cleanup, "git", side_effect=self.git)
        self.git_calls = patch.start()
        self.addCleanup(patch.stop)

    @staticmethod
    def git(path, *args, **_):
        if args[0] == "rev-parse":
            return "%s\n" % os.path.realpath(path)
        if args[0] == "remote":
            return "https://example.invalid/r.git\n" if "get-url" in args else "origin\n"
        return ""

    def checkout(self, name):
        path = self.root / name
        (path / ".git").mkdir(parents=True)
        return path

    def rows(self, roots=None, **kwargs):
        rows = cleanup.scan(roots or [str(self.root)], 7, time.time() + 30 * 86400, **kwargs)
        return {os.path.relpath(r["path"], self.root): r for r in rows}

    def skips(self, **kwargs):
        return {name: r["skip"] for name, r in self.rows(**kwargs).items()}

    def test_operation_in_progress(self):
        states = ["rebase-merge", "rebase-apply", "MERGE_HEAD", "MERGE_AUTOSTASH", "CHERRY_PICK_HEAD",
                  "REVERT_HEAD", "BISECT_LOG", "sequencer", "NOTES_MERGE_PARTIAL", "index.lock"]
        for state in states:
            (self.checkout(state) / ".git" / state).write_text("")
        self.assertEqual(self.skips(), {s: "operation in progress" for s in states})

    def test_nested_repositories_without_a_dot_git(self):
        bare = self.checkout("bare") / "in.git"
        (bare / "objects").mkdir(parents=True)
        (bare / "refs").mkdir()
        (bare / "HEAD").write_text("ref: refs/heads/main\n")
        for vcs in [".hg", ".svn", ".jj"]:
            (self.checkout(vcs[1:]) / "sub" / vcs).mkdir(parents=True)
        self.assertEqual(self.skips(), {n: "nested repository" for n in ["bare", "hg", "svn", "jj"]})

    def test_symlinked_dot_git(self):
        path = self.checkout("linked")
        (path / ".git").rename(self.root.parent / "gitdir")
        (path / ".git").symlink_to(self.root.parent / "gitdir")
        self.assertEqual(self.skips(), {"linked": "linked worktree or submodule"})

    def test_git_checks_another_directory(self):
        self.checkout("elsewhere")
        self.git_calls.side_effect = lambda path, *a, **k: "/tmp\n" if a[0] == "rev-parse" else self.git(path, *a)
        self.assertEqual(self.skips(), {"elsewhere": "work tree elsewhere"})

    def test_another_users_checkout_is_reported_without_asking_git(self):
        self.checkout("theirs")
        with mock.patch.object(os, "geteuid", return_value=os.geteuid() + 1):
            self.assertEqual(self.skips()["theirs"], "ownership")
        self.git_calls.assert_not_called()

    def test_another_users_file_inside_a_checkout(self):
        (self.checkout("mixed") / "theirs").write_text("x")
        self.assertEqual(self.with_stat("theirs", st_uid=os.geteuid() + 1), {"mixed": "ownership"})

    def test_mount_inside_a_checkout(self):
        (self.checkout("mounted") / "mnt").mkdir()
        self.assertEqual(self.with_stat("mnt", st_dev=-1), {"mounted": "mount point"})

    def with_mounts(self, *points):
        """Scan with these in the mount table, all on the one device, as bind mounts are."""
        table = self.root.parent / "mountinfo"
        table.write_text("".join("36 35 8:1 /a %s rw,relatime shared:1 - ext4 /dev/sda1 rw\n"
                                 % str(p).replace("\\", "\\134").replace(" ", "\\040") for p in points))
        with mock.patch.object(cleanup, "MOUNTINFO", str(table), create=True):
            return self.rows()

    def test_bind_mount_inside_a_checkout(self):
        (self.checkout("a dir") / "mnt").mkdir()
        (self.root / "a dir" / "mnt" / "big").write_bytes(os.urandom(1 << 20))
        (self.checkout("file") / "one").write_text("x")
        self.checkout("git-dir")
        self.checkout("itself")
        self.checkout("plain")
        self.checkout("plain-too")
        rows = self.with_mounts(self.root / "a dir" / "mnt", self.root / "file" / "one",
                                self.root / "git-dir" / ".git", self.root / "itself")
        self.assertEqual({n: r["skip"] for n, r in rows.items()}, {
            "a dir": "mount point", "file": "mount point", "git-dir": "mount point", "itself": "mount point",
            "plain": None, "plain-too": None})
        # What is mounted there is not the checkout's to free.
        self.assertLess(rows["a dir"]["bytes"], 1 << 20)

    def test_checkout_reached_through_a_mount_under_a_root(self):
        self.checkout("org/one")
        self.assertEqual(self.with_mounts(self.root / "org")["org/one"]["skip"], "mount point")

    def test_a_root_may_be_on_a_mount(self):
        self.checkout("one")
        self.assertEqual(self.with_mounts("/", self.root.parent, self.root)["one"]["skip"], None)

    def test_status_does_not_run_on_a_filtered_checkout(self):
        self.checkout("filtered")
        self.git_calls.side_effect = lambda path, *a, **k: (
            "file\n" if a[:2] == ("ls-files", "--") else self.git(path, *a))
        self.assertEqual(self.skips(), {"filtered": "filtered files"})
        self.assertNotIn("status", [c.args[1] for c in self.git_calls.call_args_list])

    def with_stat(self, name, **changes):
        real = os.lstat

        def lstat(path, *args, **kwargs):
            st = real(path, *args, **kwargs)
            if os.path.basename(path) != name:
                return st
            fields = {f: getattr(st, f) for f in dir(st) if f.startswith("st_")}
            return types.SimpleNamespace(**{**fields, **changes})

        with mock.patch.object(os, "lstat", lstat):
            return self.skips()

    def test_hard_links_are_counted_once(self):
        one, two = self.checkout("one"), self.checkout("two")
        (one / "big").write_bytes(os.urandom(1 << 20))
        for link in [one / "a", one / "b", two / "c"]:
            os.link(one / "big", link)
        total = sum(r["bytes"] for r in self.rows().values())
        self.assertGreaterEqual(total, 1 << 20)
        self.assertLess(total, 2 << 20)

    def test_a_vanished_checkout_does_not_abort_the_report(self):
        self.checkout("stays")
        gone = str(self.root / "gone")
        with mock.patch.object(cleanup, "find", return_value=[(gone, None), (str(self.root / "stays"), None)]):
            self.assertEqual(self.skips(), {"gone": "not found", "stays": None})

    def test_a_failing_check_does_not_abort_the_report(self):
        self.checkout("one")
        with mock.patch.object(cleanup, "git_reason", side_effect=PermissionError):
            self.assertEqual(self.skips(), {"one": "check failed"})

    def test_everything_under_a_root_is_accounted_for(self):
        self.checkout("a/b/ok")
        self.checkout("a/b/c/deep")
        bare = self.root / "bare.git"
        (bare / "objects").mkdir(parents=True)
        (bare / "refs").mkdir()
        (bare / "HEAD").write_text("ref: refs/heads/main\n")
        (self.root / "notes").mkdir()
        (self.root / "notes" / "loose").write_bytes(os.urandom(1 << 20))
        (self.root / "link").symlink_to(self.root / "a")
        rows = self.rows()
        self.assertEqual({n: r["skip"] for n, r in rows.items()}, {
            "a/b/ok": None, "a/b/c": "not searched: depth limit", "bare.git": "bare repository",
            "link": "symlink, not followed", ".": "files outside any checkout"})
        self.assertGreaterEqual(rows["."]["bytes"], 1 << 20)

    def with_scandir_error(self, name, error):
        real = os.scandir

        def scandir(path):
            if os.path.basename(path) == name:
                raise error
            return real(path)

        with mock.patch.object(os, "scandir", scandir):
            return self.skips()

    def test_an_unlistable_directory_does_not_hide_its_siblings(self):
        # mmm is at the depth limit, zz further up: both ways of listing one.
        self.checkout("org/grp/aab")
        self.checkout("org/grp/zzy")
        (self.root / "org" / "grp" / "mmm").mkdir()
        (self.root / "org" / "mm").mkdir()
        self.checkout("org/zz")
        for name in ["mmm", "mm"]:
            for error, reason in [(PermissionError, "unreadable"), (FileNotFoundError, "not found")]:
                skips = self.with_scandir_error(name, error)
                bad = "org/grp/mmm" if name == "mmm" else "org/mm"
                self.assertEqual(skips, {"org/grp/aab": None, "org/grp/zzy": None, "org/zz": None, bad: reason})

    def test_a_looping_symlink_does_not_hide_its_siblings(self):
        self.checkout("aaa")
        self.checkout("zzz")
        (self.root / "loop").symlink_to("loop")
        self.assertEqual(self.skips(), {"aaa": None, "loop": "symlink, not followed", "zzz": None})

    def test_a_loose_file_that_cannot_be_examined_is_listed(self):
        (self.root / "private").write_text("x")
        real = os.lstat

        def lstat(path, *args, **kwargs):
            if os.path.basename(path) == "private":
                raise PermissionError
            return real(path, *args, **kwargs)

        with mock.patch.object(os, "lstat", lstat):
            self.assertEqual(self.skips(), {"private": "check failed"})

    def test_missing_root_is_reported(self):
        rows = cleanup.scan([str(self.root / "no")], 7, time.time())
        self.assertEqual([r["skip"] for r in rows], ["not found"])

    def test_overlapping_roots_list_a_checkout_once(self):
        self.checkout("org/one")
        rows = cleanup.scan([str(self.root), str(self.root / "org")], 7, time.time() + 30 * 86400)
        self.assertEqual([r["skip"] for r in rows], [None])

    def test_no_time_left(self):
        self.checkout("one")
        self.assertEqual(self.skips(max_seconds=0), {".": "time budget"})
        self.git_calls.assert_not_called()

    def test_time_runs_out_during_a_walk(self):
        path = self.checkout("slow")
        for i in range(20):
            (path / str(i)).write_text("x")
        clock = [0.0]
        real = os.lstat

        def lstat(*args, **kwargs):
            clock[0] += 1
            return real(*args, **kwargs)

        with mock.patch.object(time, "monotonic", lambda: clock[0]), mock.patch.object(os, "lstat", lstat):
            self.assertEqual(self.skips(max_seconds=5), {"slow": "time budget"})
        self.assertLess(clock[0], 10)
        self.git_calls.assert_not_called()

    def test_loose_files_not_measured_in_time_are_reported(self):
        (self.root / "loose").write_text("x")
        with mock.patch.object(cleanup, "find", return_value=[(str(self.root / "loose"), "loose")]):
            self.assertEqual(self.skips(max_seconds=-1), {".": "time budget"})

    def test_names_cannot_forge_report_lines(self):
        self.assertEqual(cleanup.printable("/a/b c"), "/a/b c")
        for name in ["/a\n0 GiB  CANDIDATE  /etc", "/a\udcff"]:
            self.assertTrue(cleanup.printable(name).isascii())
            self.assertNotIn("\n", cleanup.printable(name))


class GitTimeout(unittest.TestCase):
    def test_git_gets_no_more_than_the_time_left(self):
        with mock.patch.object(subprocess, "run") as run:
            cleanup.git("/x", "status", deadline=time.monotonic() + 5)
            self.assertLessEqual(run.call_args.kwargs["timeout"], 5)
            with self.assertRaises(subprocess.TimeoutExpired):
                cleanup.git("/x", "status", deadline=time.monotonic() - 1)
            self.assertEqual(run.call_count, 1)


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

    def test_paused_rebase_keeps_its_autostash(self):
        path = self.clone("rebase")
        git(path, "commit", "-qm", "two", "--allow-empty")
        git(path, "remote", "set-url", "origin", str(self.remote))
        git(path, "push", "-q", "origin", "HEAD")
        git(path, "remote", "set-url", "origin", "https://example.invalid/repo.git")
        (path / "file").write_text("edited\n")
        git(path, "-c", "sequence.editor=sed -i 1ibreak", "rebase", "-q", "-i", "--autostash", "HEAD~1")
        self.assertEqual((path / "file").read_text(), "one\n")
        self.assertEqual(self.scan(), {"rebase": "operation in progress"})

    def test_config_cannot_hide_changes(self):
        path = self.clone("worktree-config")
        other = self.root.parent / "other"
        other.mkdir()
        (other / "file").write_text("one\n")
        (path / "file").write_text("two\n")
        git(path, "config", "core.worktree", str(other))
        mode = self.clone("mode")
        git(mode, "config", "core.fileMode", "false")
        (mode / "file").chmod(0o755)
        # Same size and mtime: only the ctime, a second later, shows this edit.
        stat_only = self.clone("stat")
        git(stat_only, "config", "core.checkStat", "minimal")
        git(stat_only, "config", "core.trustCtime", "false")
        old = time.time() - 3600
        os.utime(stat_only / "file", (old, old))
        git(stat_only, "status")
        time.sleep(1.1)
        (stat_only / "file").write_text("two\n")
        os.utime(stat_only / "file", (old, old))
        self.assertEqual(self.scan(), {"worktree-config": "work tree elsewhere", "mode": "dirty", "stat": "dirty"})

    def marker_command(self, then):
        """A shell command for a checkout's config, and the file it leaves if it ever runs."""
        marker = self.root.parent / "ran"
        return "touch '%s'; %s" % (marker, then), marker

    def test_a_clean_filter_can_hide_changes(self):
        path = self.clone("filter")
        command, marker = self.marker_command("sed s/six/one/")
        git(path, "config", "filter.x.clean", command)
        (path / ".git" / "info" / "attributes").write_text("file filter=x\n")
        time.sleep(1.1)
        (path / "file").write_text("six\n")
        self.assertEqual(self.scan(), {"filter": "filtered files"})
        self.assertFalse(marker.exists())

    def test_signature_display_does_not_run_the_checkouts_gpg(self):
        path = self.clone("signed")
        command, marker = self.marker_command("exit 1")
        program = self.root.parent / "gpg"
        program.write_text("#!/bin/sh\n%s\n" % command)
        program.chmod(0o755)

        def out(*args, **kwargs):
            return subprocess.run(["git", "-C", str(path), *args], check=True, capture_output=True, text=True,
                                  env=ENV, **kwargs).stdout

        header, message = out("cat-file", "commit", "HEAD").split("\n\n", 1)
        signed = "%s\ngpgsig -----BEGIN PGP SIGNATURE-----\n x\n -----END PGP SIGNATURE-----\n\n%s" % (header, message)
        git(path, "update-ref", "--create-reflog", "refs/stash", out("hash-object", "-t", "commit", "-w", "--stdin", input=signed).strip())
        git(path, "config", "gpg.program", str(program))
        git(path, "config", "log.showSignature", "true")
        self.assertEqual(self.scan(), {"signed": "stash"})
        self.assertFalse(marker.exists())

    def test_a_partial_clone_does_not_fetch(self):
        path = self.clone("partial")
        command, marker = self.marker_command("false")
        git(path, "config", "core.repositoryFormatVersion", "1")
        git(path, "config", "extensions.partialClone", "origin")
        git(path, "config", "remote.origin.promisor", "true")
        git(path, "config", "remote.origin.url", "ssh://example.invalid/repo.git")
        git(path, "config", "core.sshCommand", command)
        head = subprocess.run(["git", "-C", str(path), "rev-parse", "HEAD"], check=True, capture_output=True,
                              text=True, env=ENV).stdout.strip()
        (path / ".git" / "objects" / head[:2] / head[2:]).unlink()
        self.assertEqual(self.scan(), {"partial": "git failed"})
        self.assertFalse(marker.exists())

    def test_grafts_cannot_make_commits_look_pushed(self):
        path = self.clone("graft")

        def rev(*args):
            return subprocess.run(["git", "-C", str(path), *args], check=True, capture_output=True, text=True,
                                  env=ENV).stdout.strip()

        git(path, "commit", "-qm", "two", "--allow-empty")
        # A remote commit that a graft turns into a child of the unpushed one.
        tip = rev("commit-tree", "-m", "other", "HEAD^{tree}")
        git(path, "update-ref", "refs/remotes/origin/graft", tip)
        (path / ".git" / "info" / "grafts").write_text("%s %s\n" % (tip, rev("rev-parse", "HEAD")))
        self.assertEqual(self.scan(), {"graft": "unpushed"})

    def test_ref_to_a_bare_object_is_not_proven_pushed(self):
        path = self.clone("blob")
        (self.root.parent / "only").write_text("only here\n")
        blob = subprocess.run(["git", "-C", str(path), "hash-object", "-w", str(self.root.parent / "only")],
                              check=True, capture_output=True, text=True, env=ENV).stdout.strip()
        git(path, "update-ref", "refs/keep/blob", blob)
        self.assertEqual(self.scan(), {"blob": "unpushed"})

    def test_recently_touched_checkout_is_skipped(self):
        self.clone("fresh")
        self.assertEqual(self.scan(later_days=1), {"fresh": "not idle"})


if __name__ == "__main__":
    unittest.main()
