"""sched-opt data layer: load run history, IO samples, and build profiles.

Sources (all read-only):
  ~/.cache/ci-cost/cluster.json     PaC PipelineRun/TaskRun records (ci-cost sampler, survives PaC pruning)
  ~/.cache/ci-cost/kubelet.json     cumulative CPU per PaC pod
  ~/.cache/sched-opt/dt-history.json  default-tenant (Konflux utah-packages) runs, accumulated here
  ~/.local/state/hive-lite/sched-io.jsonl / sched-pods.jsonl   this tool's IO sampler
  ~/.local/state/hive-lite/headroom.log   karnataka host IO PSI (5 min) and /var free
  journalctl -u k3s                 etcd "slow fdatasync" warnings (crash calibration)
  ~/.cache/ci-cost/gh/repos.json    required checks per repository (ci-cost, from rulesets)
"""
import collections
import datetime as dt
import json
import os
import re
import statistics
import subprocess

HOME = os.path.expanduser("~")
STATE = os.path.join(HOME, ".local/state/hive-lite")
CACHE = os.path.join(HOME, ".cache/sched-opt")
CICOST = os.path.join(HOME, ".cache/ci-cost")
os.environ["PATH"] = "/home/linuxbrew/.linuxbrew/bin:/usr/local/bin:/usr/bin:/bin:" + os.environ.get("PATH", "")

NODES = ("karnataka", "bihar")
# Device classes. karnataka: root NVMe (/var: container layers, emptyDir,
# /var/lib/k3s-fast PVs) and the scratch NVMe (dm-0: local-path PVCs and,
# since 2026-12-20 15:51Z, etcd). bihar: one QLC NVMe for everything.
DEVS = {"karnataka": {"259:0": "root", "252:0": "scratch"}, "bihar": {"259:0": "root"}}
ETCD_DEV_TIMELINE = [(0, ("karnataka", "root")), (1797781860, ("karnataka", "scratch"))]  # etcd moved 2026-12-20T15:51Z
PAC_REPOS = ("cluster", "gtk-office-suite", "hive-lite", "installer", "spindle", "tuna-desktop", "tunaos",
             "tunaos-packages")
GH_NAME = {"tunaos": "tunaOS"}
UTAH = "utah-packages"


def P(s):
    return dt.datetime.fromisoformat(s.replace("Z", "+00:00")).timestamp() if s else None


def iso(t):
    return dt.datetime.fromtimestamp(t, dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def jload(path, default):
    try:
        with open(path) as f:
            return json.load(f)
    except (OSError, ValueError):
        return default


def jsave(path, obj):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    tmp = path + ".tmp"
    with open(tmp, "w") as f:
        json.dump(obj, f, separators=(",", ":"))
    os.replace(tmp, path)


def pct(xs, f):
    xs = sorted(x for x in xs if x is not None)
    if not xs:
        return None
    i = f * (len(xs) - 1)
    lo = int(i)
    hi = min(lo + 1, len(xs) - 1)
    return xs[lo] + (xs[hi] - xs[lo]) * (i - lo)


def cpu(v):
    v = str(v or "0")
    if v.endswith("m"):
        return float(v[:-1]) / 1000
    return float(v)


def kget(*args):
    r = subprocess.run(["kubectl", *args, "-o", "json"], capture_output=True, text=True, timeout=120)
    if r.returncode:
        raise RuntimeError("kubectl %s: %s" % (" ".join(args), r.stderr.strip()[:200]))
    return json.loads(r.stdout or "{}")


# ------------------------------------------------------------------ runs ---

def stage_tasks(tasks):
    """Tekton creates a stage's TaskRuns together once its dependencies finish."""
    tasks.sort(key=lambda t: t["created"])
    stage, anchor = -1, None
    for t in tasks:
        if anchor is None or t["created"] - anchor > 20:
            stage += 1
            anchor = t["created"]
        t["stage"] = stage
    return tasks


def refresh_dt_history():
    """Accumulate default-tenant PipelineRuns/TaskRuns (utah-packages) in our own cache."""
    path = os.path.join(CACHE, "dt-history.json")
    db = jload(path, {"prs": {}, "trs": {}})
    try:
        prs = kget("-n", "default-tenant", "get", "pipelineruns")["items"]
        trs = kget("-n", "default-tenant", "get", "taskruns")["items"]
        pods = kget("-n", "default-tenant", "get", "pods")["items"]
    except (RuntimeError, subprocess.TimeoutExpired):
        return db
    podinfo = {}
    for p in pods:
        tr = p["metadata"].get("labels", {}).get("tekton.dev/taskRun")
        if tr:
            req = max([sum(cpu((c.get("resources") or {}).get("requests", {}).get("cpu")) for c in p["spec"]["containers"])] +
                      [cpu((c.get("resources") or {}).get("requests", {}).get("cpu")) for c in p["spec"].get("initContainers", [])])
            podinfo[tr] = {"uid": p["metadata"]["uid"], "node": p["spec"].get("nodeName"), "req": req}
    for pr in prs:
        m, st = pr["metadata"], pr.get("status", {})
        lab = m.get("labels", {})
        cond = (st.get("conditions") or [{}])[0]
        db["prs"][m["uid"]] = {
            "name": m["name"], "repo": lab.get("pipelinesascode.tekton.dev/repository") or lab.get(
                "appstudio.openshift.io/application") or "?",
            "prname": lab.get("pipelinesascode.tekton.dev/original-prname") or re.sub(r"-[a-z0-9]{5}$", "", m["name"]),
            "event": lab.get("pipelinesascode.tekton.dev/event-type") or "manual",
            "pr": lab.get("pipelinesascode.tekton.dev/pull-request"),
            "created": m["creationTimestamp"], "start": st.get("startTime"), "done": st.get("completionTime"),
            "reason": cond.get("reason") if st.get("completionTime") else "Running"}
    for t in trs:
        m, st = t["metadata"], t.get("status", {})
        lab = m.get("labels", {})
        starts = [P((s.get("terminated") or s.get("running") or {}).get("startedAt")) for s in st.get("steps", [])]
        starts = [s for s in starts if s]
        cond = (st.get("conditions") or [{}])[0]
        pod = podinfo.get(m["name"], {})
        old = db["trs"].get(m["uid"], {})
        db["trs"][m["uid"]] = {
            "name": m["name"], "pr_uid": lab.get("tekton.dev/pipelineRunUID"), "task": lab.get("tekton.dev/pipelineTask"),
            "created": m["creationTimestamp"], "first": iso(min(starts)) if starts else None,
            "done": st.get("completionTime"), "reason": cond.get("reason"),
            "req": pod.get("req", old.get("req")), "node": pod.get("node", old.get("node")),
            "pod_uid": pod.get("uid", old.get("pod_uid"))}
    jsave(path, db)
    return db


def load_runs(refresh=True):
    """All PipelineRuns we know of as run dicts with staged tasks (times in epoch seconds)."""
    pac = jload(os.path.join(CICOST, "cluster.json"), {"prs": {}, "trs": {}})
    kub = jload(os.path.join(CICOST, "kubelet.json"), {"pods": {}})["pods"]
    dtdb = refresh_dt_history() if refresh else jload(os.path.join(CACHE, "dt-history.json"), {"prs": {}, "trs": {}})
    runs = []
    for ns, db in (("pac", pac), ("dt", dtdb)):
        bypr = collections.defaultdict(list)
        for t in db["trs"].values():
            bypr[t["pr_uid"]].append(t)
        for uid, p in db["prs"].items():
            tasks = []
            for t in bypr.get(uid, []):
                first, done = P(t.get("first")), P(t.get("done"))
                k = kub.get(t.get("pod_uid") or "", {})
                used = None
                if k.get("cns") and first and done and done > first:
                    used = k["cns"] / 1e9 / (done - first)
                tasks.append({"task": t["task"] or "?", "created": P(t["created"]), "first": first, "done": done,
                              "node": t.get("node"), "req": t.get("req"), "used": used, "pod_uid": t.get("pod_uid"),
                              "reason": t.get("reason")})
            repo = p["repo"] if ns == "pac" else UTAH
            runs.append({
                "uid": uid, "ns": ns, "repo": repo, "pipeline": p["prname"], "event": p["event"],
                "pr": p.get("pr"), "created": P(p["created"]), "admit": P(p.get("start")),
                "done": P(p.get("done")), "reason": p.get("reason"), "ws_gib": p.get("ws_gib") or 0,
                "tasks": stage_tasks(tasks)})
    runs.sort(key=lambda r: r["created"])
    return runs


# -------------------------------------------------------------------- io ---

def load_io():
    """Per pod: IO bytes per device class, active seconds, CPU; per node: device series and PSI."""
    meta = {}
    try:
        with open(os.path.join(STATE, "sched-pods.jsonl")) as f:
            for line in f:
                m = json.loads(line)
                meta[m["uid"]] = m
    except OSError:
        pass
    pods = collections.defaultdict(lambda: {"bytes": collections.Counter(), "ios": collections.Counter(),
                                            "secs": 0.0, "cpu": 0.0, "iv": [], "mpeak": 0, "ctr": collections.defaultdict(list),
                                            "node": None})
    series = []
    try:
        f = open(os.path.join(STATE, "sched-io.jsonl"))
    except OSError:
        f = []
    for line in f:
        try:
            s = json.loads(line)
        except ValueError:
            continue
        t, dts = P(s["ts"]), s["dt"] or 30
        attributed = collections.Counter()
        for uid, (node, io, dcpu, mpeak, ctr) in s["pods"].items():
            ci = meta.get(uid, {}).get("ns") in ("pac-tuna-os", "default-tenant")
            p = pods[uid]
            p["node"] = node
            p["secs"] += dts
            p["cpu"] += dcpu
            p["iv"].append(dcpu / dts)
            p["mpeak"] = max(p["mpeak"], mpeak or 0)
            for dev, v in io.items():
                cls = DEVS.get(node, {}).get(dev)
                if cls:
                    p["bytes"][cls] += v[0] + v[1]
                    p["ios"][cls] += v[2] + v[3]
                    if ci:
                        attributed[(node, cls)] += v[0] + v[1]
            for cid, (c, mp) in ctr.items():
                p["ctr"][cid].append((c / dts, mp))
        row = {"t": t, "dt": dts, "etcd": s.get("etcd"), "nodes": {}}
        for node, n in s["nodes"].items():
            d = {}
            for dev, v in n.get("disk", {}).items():
                cls = DEVS.get(node, {}).get(dev)
                if cls:
                    d[cls] = {"bps": (v[1] + v[2]) / dts, "iops": (v[3] + v[4]) / dts, "util": min(1.0, v[5]),
                              "ci_bps": attributed[(node, cls)] / dts}
            free = {k: v[1] / v[0] for k, v in n.get("fs", {}).items() if v[0]}
            row["nodes"][node] = {"psi_io": n["psi"]["io"][0], "psi_io60": n["psi"]["io"][2],
                                  "psi_cpu": n["psi"]["cpu"][0], "dev": d, "free": free}
        series.append(row)
    return meta, pods, series


def load_headroom():
    """karnataka host IO PSI (avg10 snapshot) and /var free GiB, every 5 min since 2026-12-19."""
    out = []
    try:
        f = open(os.path.join(STATE, "headroom.log"))
    except OSError:
        return out
    for line in f:
        m = re.match(r"(\S+Z) .*var=\s*(\d+)G psi\(mem=([\d.]+) io=([\d.]+)\)", line)
        if m:
            out.append((P(m.group(1)), float(m.group(4)), float(m.group(2))))
    return out


def load_fsync_events():
    """Minutes with >=3 etcd 'slow fdatasync' warnings (>1 s each) from the k3s journal."""
    def jctl(*extra):
        r = subprocess.run(["sudo", "-n", "journalctl", "-u", "k3s", "--no-pager", "-o", "short-iso", *extra],
                           capture_output=True, text=True, timeout=180)
        return r.stdout
    per_min = collections.Counter(line[:16] for line in jctl("--grep", "slow fdatasync").splitlines())
    head = jctl("-n", "+1", "--output-fields=MESSAGE").splitlines()[:1] or jctl().splitlines()[:1]
    first = P(head[0][:19] + "Z") if head and head[0][:4].isdigit() else None
    bad = sorted(P(k + ":00Z") for k, v in per_min.items() if v >= 3)
    return {"bad_minutes": bad, "journal_from": first}


def required_checks():
    repos = jload(os.path.join(CICOST, "gh", "repos.json"), {}).get("repos", {})
    out = {}
    for r in PAC_REPOS:
        req = repos.get(GH_NAME.get(r, r), {}).get("required") or []
        pl = sorted(c.split(" / ", 1)[1] for c in req if c.startswith("Pipelines as Code CI / "))
        if pl:
            out[r] = pl
    return out


# -------------------------------------------------------------- profiles ---

def task_key(run, task):
    return "%s/%s" % (run["pipeline"] if run["ns"] == "pac" else UTAH, task["task"])


def norm_pipeline(run):
    """Collapse hand-made variants (gtk-office-suite-test-warm, ...) onto their base pipeline."""
    return run["pipeline"] if run["ns"] == "pac" else UTAH


def io_profiles(runs, pods, meta):
    """Per task type: bytes/s and IOPS per device class while running, CPU cores, memory peak, per step."""
    bytask = collections.defaultdict(lambda: {"bps": collections.defaultdict(list), "iops": collections.defaultdict(list),
                                              "cores": [], "mpeak": [], "nodes": collections.Counter(),
                                              "steps": collections.defaultdict(lambda: {"cores": [], "mpeak": []})})
    uid2task = {}
    for r in runs:
        for t in r["tasks"]:
            if t.get("pod_uid"):
                uid2task[t["pod_uid"]] = (r, t)
    for uid, p in pods.items():
        if p["secs"] < 60:
            continue
        m = meta.get(uid, {})
        if uid in uid2task:
            r, t = uid2task[uid]
            key = task_key(r, t)
        else:
            lab = m.get("labels", {})
            if not lab.get("tekton.dev/pipelineTask"):
                continue
            pl = lab.get("pipelinesascode.tekton.dev/original-prname") or "?"
            key = "%s/%s" % (UTAH if m.get("ns") == "default-tenant" else pl, lab["tekton.dev/pipelineTask"])
        b = bytask[key]
        node = p["node"]
        b["nodes"][node] += 1
        for cls in DEVS.get(node, {}).values():
            b["bps"][node + ":" + cls].append(p["bytes"][cls] / p["secs"])
            b["iops"][node + ":" + cls].append(p["ios"][cls] / p["secs"])
        b["cores"].append(p["cpu"] / p["secs"])
        b["iv"] = b.get("iv", []) + p["iv"]
        b["mpeak"].append(p["mpeak"])
        names = m.get("ctr", {})
        for cid, xs in p["ctr"].items():
            step = names.get(cid, "?")
            if step.startswith("step-"):
                b["steps"][step]["cores"] += [c for c, _ in xs]
                b["steps"][step]["mpeak"] += [mp or 0 for _, mp in xs]
    return bytask


def arrivals_by_hour(runs, t0, t1):
    days = max((t1 - t0) / 86400, 1e-9)
    out = collections.defaultdict(lambda: [0.0] * 24)
    for r in runs:
        if t0 <= r["created"] < t1:
            out[norm_pipeline(r)][dt.datetime.fromtimestamp(r["created"], dt.timezone.utc).hour] += 1 / days
    return out


# ------------------------------------------------------- PR throughput ---

MERGE_QUEUE = ("tunaos", "tuna-desktop")   # hive-lite logs "enqueued in the merge queue" for these


def merged_log_per_hour():
    """James's metric: hive-lite ': merged PR' lines per UTC hour (school + reef), plus merge-queue enqueues."""
    per = collections.Counter()
    per_repo = collections.defaultdict(collections.Counter)
    for name in ("school.log", "reef.log"):
        try:
            f = open(os.path.join(STATE, name), errors="ignore")
        except OSError:
            continue
        for line in f:
            if ": merged PR" not in line:
                continue
            m = re.match(r"(\d{4})/(\d\d)/(\d\d) (\d\d):\S+ ([^#\s]+)#", line)
            if m:
                h = "%s-%s-%sT%s" % m.groups()[:4]
                per[h] += 1
                per_repo[m.group(5).split("/")[-1].lower()][h] += 1
    return per, per_repo


def gh_pulls(repo, hours=48):
    """Closed/open PRs of a PaC repo touched in the window (cached 1 h): created, merged, closed."""
    path = os.path.join(CACHE, "gh-pulls-%s.json" % repo)
    c = jload(path, None)
    import time as _t
    if c and _t.time() - c["t"] < 3600:
        return c["prs"]
    out = []
    since = _t.time() - hours * 3600
    for state in ("closed", "open"):
        for page in (1, 2, 3):
            r = subprocess.run(["gh", "api", "-X", "GET", "repos/tuna-os/%s/pulls?state=%s&sort=updated&direction=desc&per_page=100&page=%d"
                                % (GH_NAME.get(repo, repo), state, page)], capture_output=True, text=True, timeout=60)
            if r.returncode:
                break
            d = json.loads(r.stdout or "[]")
            out += [{"n": p["number"], "created": P(p["created_at"]), "merged": P(p.get("merged_at")),
                     "closed": P(p.get("closed_at")), "bot": p["user"]["login"].endswith("[bot]")} for p in d]
            if len(d) < 100 or P(d[-1]["updated_at"]) < since:
                break
    jsave(path, {"t": _t.time(), "prs": out})
    return out
