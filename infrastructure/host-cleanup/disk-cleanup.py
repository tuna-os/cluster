#!/usr/bin/env python3
"""Dry run of karnataka's disk cleanup: which checkouts could be removed, and
why the others could not. It deletes nothing; see README.md."""
import argparse
import json
import os
import pathlib
import re
import stat
import subprocess
import time

# How deep under a clone root a checkout is looked for (root/org/group/repo).
DEPTH = 3

# The kernel's list of what is mounted where. A bind mount of the same
# filesystem has the same device number, so only this list shows it.
MOUNTINFO = "/proc/self/mountinfo"

# Files in .git that mean an operation stopped half way, or is still running. It
# may hold the only copy of some work, such as the autostash of a paused rebase.
IN_PROGRESS = ("rebase-merge", "rebase-apply", "MERGE_HEAD", "MERGE_AUTOSTASH", "CHERRY_PICK_HEAD",
               "REVERT_HEAD", "BISECT_LOG", "sequencer", "NOTES_MERGE_PARTIAL", "index.lock")


def load_policy(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def tier(tiers, free_pct):
    return next(t for t in tiers if free_pct < t["below_free_pct"])


def mount_points():
    with open(MOUNTINFO, "rb") as f:
        # Space, tab, newline and backslash are written as three octal digits.
        return {os.fsdecode(re.sub(rb"\\([0-7]{3})", lambda m: bytes([int(m[1], 8)]), line.split()[4])) for line in f}


def within(path, parent):
    return path == parent or path.startswith(parent.rstrip(os.sep) + os.sep)


def git(path, *args, deadline=None):
    """Output of a read-only git command, which gets no more than the time left."""
    timeout = 60 if deadline is None else min(60, deadline - time.monotonic())
    if timeout <= 0:
        raise subprocess.TimeoutExpired("git", 0)
    env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
    # C locale for the message matched below; no index refresh, so nothing is written.
    # Grafts, like replace refs, can make an unpushed commit look reachable from a remote.
    env.update(LC_ALL="C", GIT_OPTIONAL_LOCKS="0", GIT_NO_REPLACE_OBJECTS="1", GIT_GRAFT_FILE=os.devnull)
    # A partial clone fetches a missing object with whatever its config names, such
    # as core.sshCommand. No transport is allowed, for git too old for NO_LAZY_FETCH.
    env.update(GIT_NO_LAZY_FETCH="1", GIT_ALLOW_PROTOCOL="")
    # Settings under which status could miss a change, or a command could run a
    # program the checkout names (fsmonitor, gpg), whatever the config says.
    config = ("core.fsmonitor=false", "core.untrackedCache=false", "core.fileMode=true",
              "core.symlinks=true", "core.ignoreCase=false", "core.checkStat=default", "core.trustCtime=true",
              "log.showSignature=false")
    return subprocess.run(["git", *(a for c in config for a in ("-c", c)), "-C", path, *args], env=env,
                          capture_output=True, text=True, errors="replace", check=True, timeout=timeout).stdout


def is_bare(path):
    return (os.path.isfile(os.path.join(path, "HEAD")) and os.path.isdir(os.path.join(path, "objects"))
            and os.path.isdir(os.path.join(path, "refs")))


def measure(path, counted, deadline, mounts=frozenset()):
    """(bytes, newest mtime, why what is on disk rules out removal). A hard
    linked file is counted once for all calls that share "counted"."""
    top, euid = os.lstat(path), os.geteuid()
    size, newest, found = 0, top.st_mtime, set()
    gitdir = os.path.join(path, ".git")

    def add(st):
        nonlocal size, newest
        if st.st_uid != euid:
            found.add("ownership")
        newest = max(newest, st.st_mtime)
        if st.st_nlink > 1 and not stat.S_ISDIR(st.st_mode):
            if (st.st_dev, st.st_ino) in counted:
                return
            counted.add((st.st_dev, st.st_ino))
        size += st.st_blocks * 512

    def walk():
        for parent, dirs, files in os.walk(path, onerror=lambda e: found.add("unreadable")):
            if time.monotonic() > deadline:
                return found.add("time budget")
            if parent != path and parent != gitdir and not parent.startswith(gitdir + os.sep):
                if ".git" in dirs + files or ("HEAD" in files and "objects" in dirs and "refs" in dirs):
                    found.add("nested repository")
            if {".hg", ".svn", ".jj"} & set(dirs):
                found.add("nested repository")
            for name in dirs + files:
                if time.monotonic() > deadline:
                    return found.add("time budget")
                try:
                    st = os.lstat(os.path.join(parent, name))
                except OSError:
                    found.add("unreadable")
                    continue
                if st.st_dev != top.st_dev or os.path.join(parent, name) in mounts:
                    found.add("mount point")
                    if name in dirs:
                        dirs.remove(name)
                    continue
                add(st)

    if time.monotonic() > deadline:
        return 0, newest, "time budget"
    add(top)
    if path in mounts:
        found.add("mount point")
    # os.walk would follow a symlink given as its starting point.
    if stat.S_ISDIR(top.st_mode):
        walk()
    order = ("time budget", "ownership", "unreadable", "mount point", "nested repository")
    return size, newest, next((r for r in order if r in found), None)


def git_reason(path, deadline=None):
    """Why git cannot show that everything here is also on a network remote."""
    gitdir = os.path.join(path, ".git")

    def run(*args):
        return git(path, *args, deadline=deadline)

    try:
        # Not left to git: safe.directory in the user's config turns its check off.
        if any(os.lstat(p).st_uid != os.geteuid() for p in (path, gitdir)):
            return "ownership"
        if os.path.islink(gitdir) or not os.path.isdir(gitdir):
            return "linked worktree or submodule"
        if os.path.exists(os.path.join(gitdir, "worktrees")) and os.listdir(os.path.join(gitdir, "worktrees")):
            return "has linked worktrees"
        if os.path.exists(os.path.join(gitdir, "modules")):
            return "has submodules"
        if any(os.path.lexists(os.path.join(gitdir, name)) for name in IN_PROGRESS):
            return "operation in progress"
        # core.worktree makes every command below look at another directory.
        if os.path.realpath(run("rev-parse", "--show-toplevel").rstrip("\n")) != os.path.realpath(path):
            return "work tree elsewhere"
        # status runs the clean filter of a changed file: a program the checkout
        # names, which can also map the edit back to what is committed. No -c turns
        # off a filter of any name, so list the files that have one, and stop first.
        if run("ls-files", "--", ":(exclude,attr:!filter)"):
            return "filtered files"
        if run("status", "--porcelain", "--untracked-files=all", "--ignore-submodules=none"):
            return "dirty"
        # Lower case: assume-unchanged. S: skip-worktree. status shows neither.
        if any(l[0].islower() or l[0] == "S" for l in run("ls-files", "-v").splitlines()):
            return "hidden changes"
        if run("stash", "list"):
            return "stash"
        # A remote that is another directory here may be removed as well.
        remotes = [r for r in run("remote").split()
                   if run("remote", "get-url", r).startswith(("https://", "ssh://", "git@"))]
        if not remotes:
            return "no network remote"
        # rev-list passes over a ref to a file or a tree, so it proves nothing about one.
        kinds = run("for-each-ref", "--format=%(objecttype) %(*objecttype)").split()
        if {"blob", "tree"} & set(kinds) or run(
                "rev-list", "--max-count=1", "--all", "--not", *("--remotes=%s/*" % r for r in remotes)):
            return "unpushed"
    except subprocess.CalledProcessError as e:
        return "ownership" if "dubious ownership" in e.stderr else "git failed"
    except subprocess.TimeoutExpired:
        return "time budget" if deadline is not None and time.monotonic() >= deadline else "git failed"
    except OSError:
        return "git failed"
    return None


def find(root, deadline, depth=DEPTH):
    """(path, reason) for all that is under root. No reason: a checkout, still to
    be checked. "loose": a file outside any checkout. Symlinks are not followed."""
    if depth == DEPTH and os.path.lexists(os.path.join(root, ".git")):
        yield root, None
        return
    if time.monotonic() > deadline:
        yield root, "time budget"
        return
    try:
        with os.scandir(root) as it:
            entries = sorted(it, key=lambda e: e.path)
    except FileNotFoundError:
        yield root, "not found"
        return
    except OSError:
        yield root, "unreadable"
        return
    # Errors are per entry: one bad entry must not drop those after it.
    for e in entries:
        try:
            if e.is_symlink():
                try:
                    to_dir = e.is_dir()
                except OSError:
                    to_dir = True  # a loop, or no access: list it rather than guess
                yield e.path, "symlink, not followed" if to_dir else "loose"
            elif not e.is_dir(follow_symlinks=False):
                yield e.path, "loose"
            elif os.path.lexists(os.path.join(e.path, ".git")):
                yield e.path, None
            elif is_bare(e.path):
                yield e.path, "bare repository"
            elif depth > 1:
                yield from find(e.path, deadline, depth - 1)
            else:
                with os.scandir(e.path) as it:
                    below = list(it)
                if any(b.is_dir(follow_symlinks=False) for b in below):
                    yield e.path, "not searched: depth limit"
                else:
                    yield from ((b.path, "loose") for b in below)
        except FileNotFoundError:
            yield e.path, "not found"
        except OSError:
            yield e.path, "unreadable"


def check(path, reason, counted, idle_days, now, deadline, mounts):
    """(bytes, why not to remove it). One that fails must not end the report."""
    size = 0
    try:
        size, newest, problem = measure(path, counted, deadline, mounts)
        # An unfinished walk means an incomplete size, whatever else the row is.
        reason = problem if problem == "time budget" else reason or problem or git_reason(path, deadline)
        if not reason and now - newest < idle_days * 86400:
            reason = "not idle"
    except FileNotFoundError:
        reason = "not found"
    except OSError:
        reason = "check failed"
    return size, reason


def scan(roots, idle_days, now, max_seconds=600):
    """One row per checkout, and for what else takes space under the roots;
    "skip" is None only for a checkout that passed every check."""
    deadline, rows, listed, counted = time.monotonic() + max_seconds, [], set(), set()
    mounts = mount_points()
    for root in roots:
        root, loose, cut_short = os.path.realpath(os.path.expanduser(root)), 0, False
        # A root may be on a mount. One below it leads to what is kept elsewhere.
        below = [m for m in mounts if m != root and within(m, root)]
        for path, reason in find(root, deadline):
            if path in listed:
                continue
            listed.add(path)
            if reason is None and any(within(path, m) for m in below):
                reason = "mount point"
            size, skip = check(path, reason, counted, idle_days, now, deadline, mounts)
            # A loose file that could not be examined gets its own row.
            if reason == "loose" and skip in ("loose", "time budget"):
                loose += size
                cut_short |= skip == "time budget"
            else:
                rows.append({"path": path, "bytes": size, "skip": skip})
        if loose or cut_short:
            rows.append({"path": root, "bytes": loose,
                         "skip": "time budget" if cut_short else "files outside any checkout"})
    return sorted(rows, key=lambda r: -r["bytes"])


def printable(path):
    """A name with a newline or undecodable bytes must not forge or break a line."""
    return path if path.isprintable() else ascii(path)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--policy", default=pathlib.Path(__file__).with_name("policy.json"))
    policy = load_policy(ap.parse_args().policy)
    st = os.statvfs(policy["filesystem"])
    free_pct = 100 * st.f_bavail / st.f_blocks
    now = tier(policy["tiers"], free_pct)
    print("DRY RUN, nothing is deleted. %s: %.1f GiB free (%.1f%%), tier %s"
          % (policy["filesystem"], st.f_bavail * st.f_frsize / 2**30, free_pct, now["name"]))
    rows = scan(policy["clone_roots"], now["clone_idle_days"], time.time(), policy["max_runtime_seconds"])
    for r in rows:
        print("%8.2f GiB  %s  %s" % (r["bytes"] / 2**30, "SKIP (%s)" % r["skip"] if r["skip"] else "CANDIDATE",
                                     printable(r["path"])))
    print("candidates: %d, %.2f GiB" % (sum(not r["skip"] for r in rows),
                                        sum(r["bytes"] for r in rows if not r["skip"]) / 2**30))


if __name__ == "__main__":
    main()
