#!/usr/bin/env python3
"""Host-side data for the cluster report, from karnataka into the cluster.

The observer runs in a pod and cannot see the host: memory, swap, PSI and
/var come from `headroom.log`, per-repo CI cost from `ci-cost.md` (both in
~/.local/state/hive-lite, written by other hive-lite timers), and what uses the
scratch disk and /var from the root unit cluster-observer-du, and why k3s restarted from
the journal lines the root unit cluster-observer-k3s keeps. This packs the latest
of each, with a live memory reading (/proc and cgroup v2), into ConfigMap
cluster-observer/cluster-observer-host (key host.json), which the observer
CronJob mounts read-only.

    report-host.py            write the ConfigMap (kubectl, the host's kubeconfig)
    report-host.py --print    print host.json only

Only timestamps, numbers and the tuna-os ci-cost table leave the host: no paths,
only fixed k3s result and OOM labels, the fixed directory and cgroup labels below (other entries of the scratch disk and
of /var are numbered by size, never named; no process, unit or user names), no
environment, nothing else from the logs.
"""
import argparse
import datetime as dt
import json
import os
import re
import subprocess
import sys

STATE = os.path.expanduser("~/.local/state/hive-lite")
NAME, NS = "cluster-observer-host", "cluster-observer"
MAX_ROWS = 40
# Unlisted entries of the scratch disk, and of /var, that get a size-only row.
MAX_OTHER = 5
DU_FILE = "/run/cluster-observer-du.txt"
SCRATCH = "/var/lib/tuna-ci-scratch"
# Directory -> report label. Fixed: the report is public, so no other name on
# the disk may reach it. cluster-observer-du.service measures the same list.
DU_DIRS = {SCRATCH + "/local-path": "local_path", SCRATCH + "/konflux-scratch": "konflux_scratch",
           SCRATCH + "/konflux-cache": "konflux_cache", SCRATCH + "/k3s-etcd": "etcd",
           SCRATCH + "/pool": "pool", SCRATCH + "/gufo-models": "gufo_models",
           "/var/lib/rancher/k3s/agent/containerd": "containerd", "/var/lib/kubelet": "kubelet"}
# PaC cache volume on /var -> report label, not part of the scratch disk.
CACHE_DIRS = {"/var/lib/tuna-ci-cache/tuna-desktop": "tuna_desktop",
              "/var/lib/tuna-ci-cache/gtk-office-suite": "gtk_office_suite"}
# Volumes on /var that this repository declares -> report label.
VAR_DIRS = {"/var/lib/k3s-fast/pac-tunaos-ci-cache": "tunaos_ci_cache",
            "/var/lib/k3s-fast/hive-lite-reef-data": "hive_lite_reef_data",
            "/var/lib/k3s-fast/hive-lite-cache": "hive_lite_cache"}
# Directories of /var that are reported by what is in them, not as one entry.
VAR_PARENTS = ("/var", "/var/lib", "/var/lib/k3s-fast")
# What already has a row, so it is not counted in another one: VAR_DIRS, and the
# PaC caches (tuna-desktop's is a symlink, its data is in k3s-fast).
VAR_ROWED = [*VAR_DIRS, "/var/lib/k3s-fast/pac-tuna-desktop-cache",
             "/var/lib/tuna-ci-cache/gtk-office-suite"]
K3S_FILE = "/run/cluster-observer-k3s.txt"
# The collector runs every 15 minutes; after three missed runs its file is stale.
K3S_STALE = dt.timedelta(minutes=45)
MAX_STARTS = 5
# A kernel OOM kill this long before a k3s start is shown with it.
OOM_WINDOW = dt.timedelta(minutes=15)
# systemd's service results that may be named; any other is "other".
K3S_RESULTS = {"success", "exit-code", "signal", "oom-kill", "timeout", "watchdog", "core-dump"}
# Top-level cgroup -> report label, fixed like DU_DIRS. The kubelet's is
# "kubepods.slice" with the systemd cgroup driver, "kubepods" with cgroupfs.
CGROUPS = {"user.slice": "user", "system.slice": "system", "machine.slice": "machine",
           "kubepods.slice": "kubepods", "kubepods": "kubepods"}
# A sample is kept as "high pressure" past headroom.sh's warning thresholds.
HIGH_AVAILABLE_GIB, HIGH_PSI = 16, 10
MEMORY_KEYS = {"available_gib", "psi_some_avg10", "mem_shmem_gib"} | {
    "cgroup_%s%s_gib" % (label, kind) for label in CGROUPS.values() for kind in ("", "_anon", "_swap")}


def headroom(path):
    """Last line of headroom.log -> fields. Format (headroom.sh):
    <ts> avail=<M>M swap=<used>/<total>M tmp=<n>% var= <n>G psi(mem=<x> io=<y>) <node> cpu=..; ... WARN ..."""
    try:
        with open(path, encoding="utf-8", errors="replace") as f:
            lines = [l for l in f.read().splitlines() if l.strip()]
    except OSError:
        return None
    if not lines:
        return None
    line = lines[-1]
    g = lambda pat: (re.search(pat, line) or [None, None])[1]
    avail = g(r"avail=(\d{1,12})M")  # bounded: an absurd number would overflow the division
    out = {"measured_at": line.split()[0],
           "mem_available_gib": round(int(avail) / 1024, 1) if avail else None,
           "swap_used_mib": g(r"swap=(\d+)/"), "swap_total_mib": g(r"swap=\d+/(\d+)M"),
           "tmp_used_pct": g(r"tmp=(\d+)%"), "var_free_gib": g(r"var=\s*(\d+)G"),
           "psi_mem_some_avg10": g(r"psi\(mem=([\d.]+)"), "psi_io_some_avg10": g(r"io=([\d.]+)\)"),
           "warnings": (line.split("WARN", 1)[1].split() if "WARN" in line else [])}
    for node, cpu, mem in re.findall(r"(\w[\w.-]*) cpu=([^ ;]+) mem=([^ ;]+);", line):
        out["node_%s" % node] = "cpu %s, mem %s" % (cpu, mem)
    return out


def var_others(sizes):
    """Sizes of the entries of /var that have no row of their own, from the du
    walk (each size includes what is under it). For a VAR_PARENTS directory,
    that is each directory in it, and the files directly in it as one more."""
    if "/var" not in sizes:
        return []
    # Not on /var: the scratch disk's own du (and df) lines.
    seen = {p: n for p, n in sizes.items() if p not in DU_DIRS and p != SCRATCH}
    entries = []
    for parent in VAR_PARENTS:
        if parent not in seen:
            continue
        children = {p: n for p, n in seen.items() if os.path.dirname(p) == parent}
        entries.append(seen[parent] - sum(children.values()))
        entries.extend(n - sum(seen.get(r, 0) for r in VAR_ROWED if r.startswith(p + "/"))
                       for p, n in children.items() if p not in VAR_PARENTS and p not in VAR_ROWED)
    return entries


def du(path):
    """cluster-observer-du.service's output (du -B1 lines, then df's used and
    target) -> GiB per known directory; "other" is the rest of the disk. Its
    largest top-level entries are numbered by size: their names stay on the host.
    The PaC caches (CACHE_DIRS) and VAR_DIRS are on /var, another disk, and only
    get their own rows; /var's other entries are numbered the same way."""
    try:
        with open(path, encoding="utf-8", errors="replace") as f:
            text = f.read()
            mtime = os.fstat(f.fileno()).st_mtime
    except OSError:
        return None
    sizes = {p: int(n) for n, p in re.findall(r"^ *(\d{1,18})[ \t]+(/.+)$", text, re.M)}
    dirs = {label: sizes[p] for p, label in DU_DIRS.items() if p in sizes}
    caches = {label: sizes[p] for p, label in CACHE_DIRS.items() if p in sizes}
    var = {label: sizes[p] for p, label in VAR_DIRS.items() if p in sizes}
    var_other = var_others(sizes)
    if not (dirs or caches or var or var_other):
        return None
    gib = lambda n: round(n / 2**30, 1)
    largest = lambda ns: enumerate(sorted((n for n in ns if n >= 2**30), reverse=True)[:MAX_OTHER], 1)
    out = {"disk_du_measured_at": dt.datetime.fromtimestamp(mtime, dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")}
    out.update(("cache_%s_gib" % label, gib(n)) for label, n in caches.items())
    out.update(("var_%s_gib" % label, gib(n)) for label, n in var.items())
    out.update(("var_other_%d_gib" % i, gib(n)) for i, n in largest(var_other))
    if not dirs:
        return out
    if SCRATCH in sizes:
        out["disk_used_gib"] = gib(sizes[SCRATCH])
        out["disk_other_gib"] = gib(max(0, sizes[SCRATCH] - sum(dirs.values())))
    out.update(("disk_%s_gib" % label, gib(n)) for label, n in dirs.items())
    out.update(("disk_other_%d_gib" % i, gib(n)) for i, n in largest(
        n for p, n in sizes.items() if os.path.dirname(p) == SCRATCH and p not in DU_DIRS))
    return out


def journal(text):
    """(time, boot, message) of each usable `journalctl -o json` line."""
    for line in text.split("\n"):
        if len(line) > 16384:
            continue
        try:
            e = json.loads(line)
        except (ValueError, RecursionError):
            continue
        if not isinstance(e, dict):
            continue
        usec, message = str(e.get("__REALTIME_TIMESTAMP")), e.get("MESSAGE")
        if re.fullmatch(r"[0-9]{1,16}", usec) and isinstance(message, str):
            yield (dt.datetime.fromtimestamp(int(usec) // 10**6, dt.timezone.utc),
                   str(e.get("_BOOT_ID", "")), message)


def k3s(path, now):
    """cluster-observer-k3s.service's journal lines (systemd's about k3s.service,
    and the kernel's OOM kills) -> rows for the latest k3s starts, 1 the newest:
    how the run before ended, whether the host booted in between, and what the
    kernel OOM-killed just before. The messages stay on the host. A missing or
    stale file says so and has no rows: it does not mean "no restart"."""
    try:
        with open(path, encoding="utf-8", errors="replace") as f:
            text = f.read()
            mtime = os.fstat(f.fileno()).st_mtime
    except OSError:
        return {"k3s_data": "missing"}
    stamp = lambda t: t.strftime("%Y-%m-%dT%H:%M:%SZ")
    collected = dt.datetime.fromtimestamp(mtime, dt.timezone.utc)
    out = {"k3s_collected_at": stamp(collected)}
    if now - collected > K3S_STALE:
        return {**out, "k3s_data": "stale"}
    starts, ooms, boot_before = [], [], None
    end = {}  # how the run since the previous start ended
    for at, boot, message in sorted(journal(text), key=lambda e: e[0]):
        if message.startswith("oom-kill:constraint="):
            m = re.search(r",task_memcg=([^,]{1,4096}),", message)
            cgroup = m[1] if m else ""
            ooms.append((at, "k3s" if re.match(r"/system\.slice/k3s\.service(/|$)", cgroup) else
                         "kubepods" if re.match(r"/kubepods(\.slice)?/", cgroup) else "other"))
            # The kernel's line, not about a k3s run: it may be from the boot of the next start.
            continue
        if message.startswith("Starting "):
            booted = "unknown" if boot_before is None else "yes" if boot != boot_before else "no"
            starts.append((at, booted, end))
            boot_before, end = boot, {}
            continue
        # Any other systemd line is about the run before the next start, in that run's boot.
        boot_before = boot
        if message.startswith("Stopping "):
            # A stop job: systemctl stop or restart, or the host shutting down.
            end.setdefault("result", "stopped")
            # Kept when a failure replaces the result: the stop was still requested.
            end["stop_requested"] = "yes"
        elif message.startswith("k3s.service: Deactivated successfully"):
            # Ended cleanly; with no stop job before it, by itself.
            end.setdefault("result", "success")
        elif m := re.match(r"k3s\.service: Failed with result '([a-z-]{1,32})'", message):
            end["result"] = m[1] if m[1] in K3S_RESULTS else "other"
        elif m := re.match(r"k3s\.service: Main process exited, code=(exited|killed|dumped), status=([0-9]{1,3})/",
                           message):
            end["status" if m[1] == "exited" else "signal"] = int(m[2])
    for i, (at, booted, end) in enumerate(reversed(starts[-MAX_STARTS:]), 1):
        before = {label for t, label in ooms if at - OOM_WINDOW <= t <= at}
        row = {"at": stamp(at), "prev_result": end.pop("result", "unknown"),
               **{"prev_" + k: v for k, v in end.items()}, "host_booted": booted,
               "oom_before": next((l for l in ("k3s", "kubepods", "other") if l in before), "none")}
        out.update(("k3s_start_%d_%s" % (i, k), v) for k, v in row.items())
    return out


def number(path, pattern):
    """First match of pattern in the file, as a float; None if there is none."""
    try:
        with open(path, encoding="utf-8", errors="replace") as f:
            m = re.search(pattern, f.read(), re.M)
    except OSError:
        return None
    return float(m[1]) if m else None


def memory(proc, cgroup_root, high_file, save):
    """What holds memory now (shmem includes tmpfs; a cgroup's total includes
    page cache, "anon" does not), plus the last high-pressure sample as high_mem_*
    rows: the report is published hours apart and would miss a short spike."""
    proc, cgroup_root = str(proc), str(cgroup_root)
    meminfo = lambda key: number(os.path.join(proc, "meminfo"), r"^%s: +(\d{1,18}) kB$" % key)
    gib = lambda n, unit=1: None if n is None else round(n * unit / 2**30, 1)
    now = {"mem_shmem_gib": gib(meminfo("Shmem"), 1024)}
    for name, label in CGROUPS.items():
        for kind, file, pattern in [("", "memory.current", r"\A(\d{1,18})$"),
                                    ("_anon", "memory.stat", r"^anon (\d{1,18})$"),
                                    ("_swap", "memory.swap.current", r"\A(\d{1,18})$")]:
            n = number(os.path.join(cgroup_root, name, file), pattern)
            if n is not None:
                now["cgroup_%s%s_gib" % (label, kind)] = gib(n)
    now = {k: v for k, v in now.items() if v is not None}
    stamp = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    out = {**now, "memory_measured_at": stamp} if now else {}

    available = gib(meminfo("MemAvailable"), 1024)
    psi = number(os.path.join(proc, "pressure", "memory"), r"^some avg10=(\d{1,3}\.\d+) ")
    if (available is not None and available < HIGH_AVAILABLE_GIB) or (psi is not None and psi > HIGH_PSI):
        high = {**now, "available_gib": available, "psi_some_avg10": psi, "measured_at": stamp}
        if save:
            try:
                with open(high_file, "w", encoding="utf-8") as f:
                    json.dump(high, f)
            except OSError as e:
                print("cannot keep the high-pressure sample: %s" % e.strerror, file=sys.stderr)
    else:
        try:
            with open(high_file, encoding="utf-8") as f:
                high = json.load(f)
        except (OSError, ValueError):
            high = None
    if isinstance(high, dict):
        # Only known labels with numbers, and a timestamp, reach the public report.
        kept = {k: v for k, v in high.items() if k in MEMORY_KEYS and isinstance(v, (int, float))}
        if kept and re.fullmatch(r"[\d-]{10}T[\d:]{8}Z", str(high.get("measured_at"))):
            kept["measured_at"] = high["measured_at"]
            out.update(("high_mem_" + k.removeprefix("mem_"), v) for k, v in kept.items())
    return out


def ci_cost(path):
    """The '## Per repo' table of ci-cost.md -> columns, rows."""
    try:
        with open(path, encoding="utf-8", errors="replace") as f:
            text = f.read()
    except OSError:
        return None
    gen = re.search(r"Generated (\d{4}-\d\d-\d\dT[\d:]+Z)", text)
    sec = re.search(r"^## Per repo[^\n]*\n(.*?)(?=^## |\Z)", text, re.S | re.M)
    if not sec:
        return None
    tab = [l for l in sec.group(1).splitlines() if l.startswith("|")]
    if len(tab) < 2:
        return None
    cells = lambda l: [c.strip() for c in l.strip().strip("|").split("|")]
    cols = cells(tab[0])
    # strict=False: a ragged row in the generated table must not stop the report.
    rows = [dict(zip(cols, cells(l), strict=False)) for l in tab[2:2 + MAX_ROWS]]
    return {"generated_at": gen.group(1) if gen else None, "columns": cols, "rows": rows,
            "rows_total": len(tab) - 2}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--print", action="store_true")
    ap.add_argument("--state", default=STATE)
    ap.add_argument("--du-file", default=DU_FILE)
    ap.add_argument("--k3s-file", default=K3S_FILE)
    ap.add_argument("--proc", default="/proc")
    ap.add_argument("--cgroup-root", default="/sys/fs/cgroup")
    a = ap.parse_args()
    head = headroom(os.path.join(a.state, "headroom.log"))
    if head is not None:
        # In "headroom" so the observer's report table shows it as it is.
        head.update(du(a.du_file) or {})
        head.update(k3s(a.k3s_file, dt.datetime.now(dt.timezone.utc)))
        head.update(memory(a.proc, a.cgroup_root, os.path.join(a.state, "memory-high.json"), not a.print))
    data = {"generated_at": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
            "headroom": head,
            "ci_cost": ci_cost(os.path.join(a.state, "ci-cost.md"))}
    blob = json.dumps(data, indent=1, sort_keys=True)
    if a.print:
        print(blob)
        return 0
    cm = {"apiVersion": "v1", "kind": "ConfigMap",
          "metadata": {"name": NAME, "namespace": NS, "labels": {"app.kubernetes.io/name": "cluster-observer"}},
          "data": {"host.json": blob}}
    r = subprocess.run(["kubectl", "apply", "--server-side", "--field-manager=cluster-observer-host", "-f", "-"],
                       input=json.dumps(cm), text=True, capture_output=True)
    sys.stdout.write(r.stdout)
    sys.stderr.write(r.stderr)
    return r.returncode


if __name__ == "__main__":
    sys.exit(main())
