#!/usr/bin/env python3
"""Dry run of karnataka's disk cleanup: which checkouts could be removed, and
why the others could not. It deletes nothing; see README.md."""
import argparse
import json
import os
import pathlib
import subprocess
import sys
import time

# How deep under a clone root a checkout is looked for (root/org/group/repo).
DEPTH = 3


def load_policy(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def tier(tiers, free_pct):
    return next(t for t in tiers if free_pct < t["below_free_pct"])


def git(path, *args):
    """Output of a read-only git command. No safe.directory override: a checkout
    another user owns fails here and is reported."""
    env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
    # C locale for the message matched below; no index refresh, so nothing is written.
    env.update(LC_ALL="C", GIT_OPTIONAL_LOCKS="0")
    return subprocess.run(["git", "-c", "core.fsmonitor=false", "-C", path, *args], env=env,
                          capture_output=True, text=True, errors="replace", check=True, timeout=60).stdout


def measure(path):
    """(bytes, newest mtime, holds another repository, all of it was readable)."""
    size, newest, nested, errors = 0, os.lstat(path).st_mtime, False, []
    for parent, dirs, files in os.walk(path, onerror=errors.append):
        nested |= parent != path and (".git" in dirs or ".git" in files)
        for name in dirs + files:
            try:
                st = os.lstat(os.path.join(parent, name))
            except OSError as e:
                errors.append(e)
                continue
            size += st.st_blocks * 512
            newest = max(newest, st.st_mtime)
    return size, newest, nested, not errors


def git_reason(path):
    """Why git cannot show that everything here is also on a network remote."""
    gitdir = os.path.join(path, ".git")
    if not os.path.isdir(gitdir):
        return "linked worktree or submodule"
    if os.path.exists(os.path.join(gitdir, "worktrees")) and os.listdir(os.path.join(gitdir, "worktrees")):
        return "has linked worktrees"
    if os.path.exists(os.path.join(gitdir, "modules")):
        return "has submodules"
    try:
        if git(path, "status", "--porcelain", "--untracked-files=all", "--ignore-submodules=none"):
            return "dirty"
        # Lower case: assume-unchanged. S: skip-worktree. status shows neither.
        if any(l[0].islower() or l[0] == "S" for l in git(path, "ls-files", "-v").splitlines()):
            return "hidden changes"
        if git(path, "stash", "list"):
            return "stash"
        # A remote that is another directory here may be removed as well.
        remotes = [r for r in git(path, "remote").split()
                   if git(path, "remote", "get-url", r).startswith(("https://", "ssh://", "git@"))]
        if not remotes:
            return "no network remote"
        if git(path, "rev-list", "--max-count=1", "--all", "--not", *("--remotes=%s/*" % r for r in remotes)):
            return "unpushed"
    except subprocess.CalledProcessError as e:
        return "ownership" if "dubious ownership" in e.stderr else "git failed"
    except (OSError, subprocess.TimeoutExpired):
        return "git failed"
    return None


def checkouts(root, depth=DEPTH):
    """Directories with a .git under root; symlinks are not followed."""
    try:
        entries = sorted((e for e in os.scandir(root) if e.is_dir(follow_symlinks=False)), key=lambda e: e.path)
    except OSError as e:
        print("cannot read %s: %s" % (root, e.strerror), file=sys.stderr)
        return
    for e in entries:
        if os.path.lexists(os.path.join(e.path, ".git")):
            yield e.path
        elif depth > 1:
            yield from checkouts(e.path, depth - 1)


def scan(roots, idle_days, now, max_seconds=600):
    """One row per checkout; "skip" is None only when removal is proven safe."""
    deadline, rows = time.monotonic() + max_seconds, []
    for root in roots:
        for path in checkouts(os.path.expanduser(root)):
            if time.monotonic() > deadline:
                rows.append({"path": path, "bytes": 0, "skip": "time budget"})
                continue
            size, newest, nested, readable = measure(path)
            skip = ("unreadable" if not readable else "nested repository" if nested else git_reason(path))
            if not skip and now - newest < idle_days * 86400:
                skip = "not idle"
            rows.append({"path": path, "bytes": size, "skip": skip})
    return sorted(rows, key=lambda r: -r["bytes"])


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
                                     r["path"]))
    print("candidates: %d, %.2f GiB" % (sum(not r["skip"] for r in rows),
                                        sum(r["bytes"] for r in rows if not r["skip"]) / 2**30))


if __name__ == "__main__":
    main()
