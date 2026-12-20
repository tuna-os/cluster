#!/usr/bin/env python3
"""sched-opt sampler: per-pod disk IO, node PSI, disk and etcd fsync, every 30 s.

Read-only. Runs node_read.py on karnataka (locally) and on bihar (ssh,
script on stdin), turns the cumulative counters into per-interval deltas
and appends one JSON line per sample to ~/.local/state/hive-lite/sched-io.jsonl:

  {"ts", "dt",
   "nodes": {node: {"psi": {"io": [some%, full%, some_avg60], "cpu": [...], "memory": [...]},
                    "disk": {maj:min: [name, rbytes, wbytes, rios, wios, util]},
                    "fs": {path: [total, avail, maj:min]}}},
   "pods": {uid: [node, {maj:min: [rbytes, wbytes, rios, wios]}, cpu_s, mem_peak,
                  {ctr12: [cpu_s, mem_peak]}]},          # only pods with activity
   "etcd": {"n": fsyncs, "p99_ms": upper bucket bound, "max_ms": highest non-empty bucket}}

PSI some/full % are exact over the interval (from the `total` counters), not
avg10. Pod identity (namespace, labels, steps) goes once per pod uid to
sched-pods.jsonl, so samples map to PipelineRun / repository / pipeline / step.
"""
import json
import os
import re
import subprocess
import sys
import time
import urllib.request

HOME = os.path.expanduser("~")
HERE = os.path.dirname(os.path.abspath(__file__))
STATE = os.path.join(HOME, ".local/state/hive-lite")
OUT = os.path.join(STATE, "sched-io.jsonl")
PODS = os.path.join(STATE, "sched-pods.jsonl")
LAST = os.path.join(HOME, ".cache/sched-opt/last.json")
ETCD = "http://127.0.0.1:2381/metrics"
os.environ["PATH"] = "/home/linuxbrew/.linuxbrew/bin:/usr/local/bin:/usr/bin:/bin:" + os.environ.get("PATH", "")
KEEP_LABELS = ("tekton.dev/pipelineRun", "tekton.dev/pipelineRunUID", "tekton.dev/pipelineTask",
               "tekton.dev/taskRun", "pipelinesascode.tekton.dev/repository",
               "pipelinesascode.tekton.dev/original-prname", "pipelinesascode.tekton.dev/event-type",
               "pipelinesascode.tekton.dev/pull-request", "pipelinesascode.tekton.dev/sha",
               "appstudio.openshift.io/application", "appstudio.openshift.io/component")


def jload(path, default):
    try:
        with open(path) as f:
            return json.load(f)
    except (OSError, ValueError):
        return default


def read_nodes():
    src = open(os.path.join(HERE, "node_read.py")).read()
    out = {}
    r = subprocess.run([sys.executable, "-c", src], capture_output=True, text=True, timeout=30)
    if r.returncode == 0:
        out["karnataka"] = json.loads(r.stdout)
    try:
        r = subprocess.run(["ssh", "-o", "BatchMode=yes", "-o", "ConnectTimeout=8", "bihar", "python3", "-"],
                           input=src, capture_output=True, text=True, timeout=30)
        if r.returncode == 0:
            out["bihar"] = json.loads(r.stdout)
    except subprocess.TimeoutExpired:
        pass
    return out


def etcd_hist():
    try:
        txt = urllib.request.urlopen(ETCD, timeout=5).read().decode()
    except OSError:
        return None
    b = {}
    for m in re.finditer(r'^etcd_disk_wal_fsync_duration_seconds_bucket\{le="([^"]+)"\} (\S+)', txt, re.M):
        b[m.group(1)] = float(m.group(2))
    return b


def etcd_delta(cur, prev):
    if not cur:
        return None
    if not prev or cur.get("+Inf", 0) < prev.get("+Inf", 0):
        prev = {}  # first sample or etcd restarted
    d = {k: cur[k] - prev.get(k, 0) for k in cur}
    n = d.get("+Inf", 0)
    edges = sorted((float(k) if k != "+Inf" else float("inf"), v) for k, v in d.items())
    p99 = mx = None
    lo = 0.0
    for le, cum in edges:
        if p99 is None and n and cum >= 0.99 * n:
            p99 = le
        if cum > lo:
            mx = le
        lo = cum
    ms = lambda v: None if v is None else (v * 1000 if v != float("inf") else 99999)
    return {"n": int(n), "p99_ms": ms(p99) if n else None, "max_ms": ms(mx) if n else None}


def pod_meta():
    r = subprocess.run(["kubectl", "get", "pods", "-A", "--field-selector=status.phase=Running", "-o", "json"], capture_output=True, text=True, timeout=60)
    if r.returncode:
        return {}
    out = {}
    for p in json.loads(r.stdout).get("items", []):
        m, sp, st = p["metadata"], p["spec"], p.get("status", {})
        if not sp.get("nodeName"):
            continue
        lab = m.get("labels", {})
        ctr = {}
        for c in st.get("containerStatuses", []) + st.get("initContainerStatuses", []):
            cid = (c.get("containerID") or "").split("//")[-1][:12]
            if cid:
                ctr[cid] = c["name"]
        req = {c["name"]: [(c.get("resources") or {}).get("requests", {}).get("cpu"),
                           (c.get("resources") or {}).get("requests", {}).get("memory")]
               for c in sp.get("containers", []) + sp.get("initContainers", [])}
        out[m["uid"]] = {"ns": m["namespace"], "name": m["name"], "node": sp["nodeName"],
                         "created": m["creationTimestamp"],
                         "labels": {k: lab[k] for k in KEEP_LABELS if k in lab},
                         "ctr": ctr, "req": req}
    return out


def main():
    os.makedirs(os.path.dirname(LAST), exist_ok=True)
    last = jload(LAST, {})
    now = time.time()
    nodes = read_nodes()
    hist = etcd_hist()
    meta = pod_meta()

    rec = {"ts": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(now)),
           "dt": round(now - last["t"], 1) if last.get("t") else None, "nodes": {}, "pods": {}}
    new_last = {"t": now, "nodes": {}, "pods": {}, "etcd": hist, "seen": last.get("seen", {})}
    for nm, d in nodes.items():
        prev = (last.get("nodes") or {}).get(nm)
        dt_s = (d["t"] - prev["t"]) if prev else None
        nrec = {"fs": d["fs"], "psi": {}, "disk": {}}
        for k, v in d["psi"].items():
            some, full = v.get("some"), v.get("full", [0, 0, 0])
            if prev and dt_s:
                ps, pf = prev["psi"][k]["some"], prev["psi"][k].get("full", [0, 0, 0])
                nrec["psi"][k] = [round((some[2] - ps[2]) / dt_s / 1e4, 2),
                                  round((full[2] - pf[2]) / dt_s / 1e4, 2), some[1]]
            else:
                nrec["psi"][k] = [some[0], full[0], some[1]]
        for dev, v in d["disks"].items():
            pv = (prev or {}).get("disks", {}).get(dev)
            if pv and dt_s:
                nrec["disk"][dev] = [v[0], (v[2] - pv[2]) * 512, (v[4] - pv[4]) * 512,
                                     v[1] - pv[1], v[3] - pv[3], round((v[5] - pv[5]) / 1000 / dt_s, 3)]
        rec["nodes"][nm] = nrec
        new_last["nodes"][nm] = {"t": d["t"], "psi": d["psi"], "disks": d["disks"]}
        for uid, p in d["pods"].items():
            old = (last.get("pods") or {}).get(uid, {})
            io = {}
            for dev, v in p["io"].items():
                o = old.get("io", {}).get(dev, [0, 0, 0, 0])
                dv = [max(0, a - b) for a, b in zip(v, o)]
                if any(dv):
                    io[dev] = dv
            dcpu = max(0, (p["cpu"] or 0) - (old.get("cpu") or 0)) / 1e6
            ctr = {}
            for cid, (cu, mp) in p["ctr"].items():
                oc = old.get("ctr", {}).get(cid, [0, None])
                dc = max(0, (cu or 0) - (oc[0] or 0)) / 1e6
                if dc > 0.01:
                    ctr[cid] = [round(dc, 2), mp]
            if io or dcpu > 0.05:
                rec["pods"][uid] = [nm, io, round(dcpu, 2), p["mpeak"], ctr]
            new_last["pods"][uid] = p
    rec["etcd"] = etcd_delta(hist, last.get("etcd"))

    # pod identity, once per uid (again if its container list grew)
    seen = new_last["seen"]
    with open(PODS, "a") as f:
        for uid, m in meta.items():
            sig = len(m["ctr"])
            if seen.get(uid) != sig:
                f.write(json.dumps(dict(m, uid=uid, ts=rec["ts"]), separators=(",", ":")) + "\n")
                seen[uid] = sig
    live = set(meta) | set(new_last["pods"])
    new_last["seen"] = {k: v for k, v in seen.items() if k in live}

    if rec["dt"] is not None:
        with open(OUT, "a") as f:
            f.write(json.dumps(rec, separators=(",", ":")) + "\n")
    tmp = LAST + ".tmp"
    with open(tmp, "w") as f:
        json.dump(new_last, f)
    os.replace(tmp, LAST)


if __name__ == "__main__":
    main()
