#!/usr/bin/env python3
"""Host-side data for the cluster report, from karnataka into the cluster.

The observer runs in a pod and cannot see the host: memory, swap, PSI and
/var come from `headroom.log`, per-repo CI cost from `ci-cost.md` (both in
~/.local/state/hive-lite, written by other hive-lite timers). This packs the
latest of each into ConfigMap cluster-observer/cluster-observer-host (key
host.json), which the observer CronJob mounts read-only.

    report-host.py            write the ConfigMap (kubectl, the host's kubeconfig)
    report-host.py --print    print host.json only

Only numbers and the tuna-os ci-cost table leave the host: no paths beyond
these two files, no environment, nothing else from the logs.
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
    a = ap.parse_args()
    data = {"generated_at": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
            "headroom": headroom(os.path.join(a.state, "headroom.log")),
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
