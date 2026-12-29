#!/usr/bin/env python3
"""Host-side data for the cluster report, from karnataka into the cluster.

The observer runs in a pod and cannot see the host: memory, swap, PSI and
/var come from `headroom.log`, per-repo CI cost from `ci-cost.md` (both in
~/.local/state/hive-lite, written by other hive-lite timers), and what uses the
scratch disk from the root unit cluster-observer-du. This packs the latest of
each into ConfigMap cluster-observer/cluster-observer-host (key
host.json), which the observer CronJob mounts read-only.

    report-host.py            write the ConfigMap (kubectl, the host's kubeconfig)
    report-host.py --print    print host.json only

Only numbers and the tuna-os ci-cost table leave the host: no paths beyond
these three files and the fixed directory labels below (other entries of the
scratch disk are numbered by size, never named), no environment, nothing
else from the logs.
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
# Unlisted entries of the scratch disk that get a size-only row.
MAX_OTHER = 5
DU_FILE = "/run/cluster-observer-du.txt"
SCRATCH = "/var/lib/tuna-ci-scratch"
# Directory -> report label. Fixed: the report is public, so no other name on
# the disk may reach it. cluster-observer-du.service measures the same list.
DU_DIRS = {SCRATCH + "/local-path": "local_path", SCRATCH + "/konflux-scratch": "konflux_scratch",
           SCRATCH + "/konflux-cache": "konflux_cache", SCRATCH + "/k3s-etcd": "etcd",
           SCRATCH + "/pool": "pool", SCRATCH + "/gufo-models": "gufo_models",
           "/var/lib/rancher/k3s/agent/containerd": "containerd", "/var/lib/kubelet": "kubelet"}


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


def du(path):
    """cluster-observer-du.service's output (du -sB1 lines, then df's used and
    target) -> GiB per known directory; "other" is the rest of the disk. Its
    largest top-level entries are numbered by size: their names stay on the host."""
    try:
        with open(path, encoding="utf-8", errors="replace") as f:
            text = f.read()
            mtime = os.fstat(f.fileno()).st_mtime
    except OSError:
        return None
    sizes = {p: int(n) for n, p in re.findall(r"^ *(\d{1,18})[ \t]+(/.+)$", text, re.M)}
    dirs = {label: sizes[p] for p, label in DU_DIRS.items() if p in sizes}
    if not dirs:
        return None
    gib = lambda n: round(n / 2**30, 1)
    out = {"disk_du_measured_at": dt.datetime.fromtimestamp(mtime, dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")}
    if SCRATCH in sizes:
        out["disk_used_gib"] = gib(sizes[SCRATCH])
        out["disk_other_gib"] = gib(max(0, sizes[SCRATCH] - sum(dirs.values())))
    out.update(("disk_%s_gib" % label, gib(n)) for label, n in dirs.items())
    other = sorted((n for p, n in sizes.items()
                    if os.path.dirname(p) == SCRATCH and p not in DU_DIRS and n >= 2**30), reverse=True)
    out.update(("disk_other_%d_gib" % i, gib(n)) for i, n in enumerate(other[:MAX_OTHER], 1))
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
    a = ap.parse_args()
    head = headroom(os.path.join(a.state, "headroom.log"))
    if head is not None:
        # In "headroom" so the observer's report table shows it as it is.
        head.update(du(a.du_file) or {})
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
