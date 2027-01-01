#!/usr/bin/env python3
"""cluster-observer: deterministic health checks for the tuna-os k3s cluster.

Reads the cluster (read-only), turns hard signals into findings with stable
fingerprints, and keeps exactly one GitHub issue open per fingerprint. An
issue is labelled for hive-lite (stage/010-actionable, hive-lite/actionable)
so its agents fix the cause by pull request; once the signal has been clear
for `close_after_clear_runs` runs the observer closes the issue itself. An
issue whose signal another finding covers is closed as a duplicate of that
finding's issue, never as clear.

No AI here: detection is code and thresholds (config.json, tuned by PR).
Python 3 standard library only.

    observer.py --dry-run                     print findings and issue bodies
    observer.py --dry-run --state-file s.json run locally through kubectl
    observer.py                               in-cluster: file/update/close issues
    observer.py --dry-run --no-github --report-dir out/   render reports/ locally

Every run also renders a cluster report (current findings plus key numbers:
PaC queue and admission wait, runs per repo, pending pods, node and quota use, PVCs, pods,
Flux, k3s restarts, host headroom and CI cost from the host-side ConfigMap).
It goes to the job log and the ConfigMap cluster-observer-report, and, with a
token, to tuna-os/cluster `reports/` by a squash-merged pull request.
"""

import argparse
import base64
import collections
import datetime as dt
import hashlib
import json
import os
import re
import ssl
import statistics
import subprocess
import sys
import urllib.error
import urllib.parse
import urllib.request

UTC = dt.timezone.utc
MARKER = "<!-- cluster-observer fingerprint: %s -->"
MARKER_RE = re.compile(r"<!-- cluster-observer fingerprint: (\S+) -->")
SA_DIR = "/var/run/secrets/kubernetes.io/serviceaccount"
TOKEN_FILE = "/var/run/secrets/github/token"
STATE_NAME = "cluster-observer-state"
REPORT_NAME = "cluster-observer-report"
HOST_FILE = "/etc/cluster-observer-host/host.json"


# ---------------------------------------------------------------- helpers

def now_utc():
    return dt.datetime.now(UTC).replace(microsecond=0)


def ts(s):
    return dt.datetime.fromisoformat(s.replace("Z", "+00:00")) if s else None


def iso(t):
    return t.strftime("%Y-%m-%dT%H:%M:%SZ")


def qty(v):
    """Kubernetes quantity -> float (cores for CPU, bytes for memory)."""
    if v is None or v == "":
        return 0.0
    s = str(v)
    for suf, mul in (("Ki", 2**10), ("Mi", 2**20), ("Gi", 2**30), ("Ti", 2**40), ("Pi", 2**50), ("Ei", 2**60)):
        if s.endswith(suf):
            return float(s[:-2]) * mul
    for suf, mul in (("n", 1e-9), ("u", 1e-6), ("m", 1e-3), ("k", 1e3), ("M", 1e6), ("G", 1e9), ("T", 1e12), ("P", 1e15), ("E", 1e18)):
        if s.endswith(suf):
            return float(s[:-1]) * mul
    return float(s)


def qstats(vals):
    return {"n": len(vals), "p50": round(quantile(vals, .5), 1), "p90": round(quantile(vals, .9), 1),
            "max": round(max(vals), 1) if vals else 0.0}


def quantile(vals, q):
    if not vals:
        return 0.0
    v = sorted(vals)
    return v[min(len(v) - 1, int(round(q * (len(v) - 1))))]


SECRET_PATTERNS = [
    re.compile(r"gh[pousr]_[A-Za-z0-9]{20,}"),
    re.compile(r"github_pat_[A-Za-z0-9_]{20,}"),
    re.compile(r"(?i)(bearer|token|password|passwd|secret|api[_-]?key)([\"']?\s*[:=]\s*|\s+)[^\s\"']{6,}"),
    re.compile(r"AKIA[0-9A-Z]{16}"),
    re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----"),
    re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}"),
    re.compile(r"https?://[^/\s:@]+:[^/\s@]+@"),
]


def redact(line):
    # Repeat until nothing matches: a replacement can complete another match
    # ("https://a:https://b:c@x@h"). It ends because each replacement shortens
    # the line or removes an "@"; a new pattern must not match "[redacted]".
    before = None
    while line != before:
        before = line
        for p in SECRET_PATTERNS:
            line = p.sub("[redacted]", line)
    return line


ANSI = re.compile(r"\x1b\[[0-9;]*[A-Za-z]")


def short(s, n=300):
    s = ANSI.sub("", str(s)).replace("`", "'").strip()
    return s if len(s) <= n else s[: n - 1] + "…"


class Finding:
    def __init__(self, fp, title, repo, evidence, done_when, namespace=None):
        self.fp = fp                    # "<collector>/<key>", stable across runs
        self.title = title
        self.repo = repo                # owner repo, "org/name"
        self.evidence = evidence        # list of markdown lines
        self.done_when = done_when
        self.namespace = namespace      # None: cluster-level

    @property
    def collector(self):
        return collector_of(self.fp)

    def to_dict(self):
        return dict(fp=self.fp, title=self.title, repo=self.repo, namespace=self.namespace,
                    evidence=self.evidence, done_when=self.done_when)


# ------------------------------------------------------------- kubernetes

class Kube:
    """GET-only Kubernetes access: in-cluster with the ServiceAccount token, or
    through `kubectl get --raw` when run from a workstation."""

    def __init__(self):
        self.incluster = bool(os.environ.get("KUBERNETES_SERVICE_HOST")) and os.path.exists(SA_DIR + "/token")
        if self.incluster:
            host = os.environ["KUBERNETES_SERVICE_HOST"]
            port = os.environ.get("KUBERNETES_SERVICE_PORT", "443")
            self.base = "https://%s:%s" % (host if ":" not in host else "[%s]" % host, port)
            self.ctx = ssl.create_default_context(cafile=SA_DIR + "/ca.crt")
            self.ns = open(SA_DIR + "/namespace").read().strip()

    def _token(self):
        return open(SA_DIR + "/token").read().strip()

    def request(self, method, path, body=None, raw=False):
        if not self.incluster:
            if method != "GET":
                raise RuntimeError("writes only run in-cluster")
            r = subprocess.run(["kubectl", "get", "--raw", path], capture_output=True, text=True)
            if r.returncode:
                raise RuntimeError("kubectl get --raw %s: %s" % (path, r.stderr.strip()[:300]))
            return r.stdout if raw else json.loads(r.stdout)
        data = json.dumps(body).encode() if body is not None else None
        req = urllib.request.Request(self.base + path, data=data, method=method)
        req.add_header("Authorization", "Bearer " + self._token())
        req.add_header("Accept", "application/json" if not raw else "*/*")
        if data is not None:
            req.add_header("Content-Type", "application/json")
        with urllib.request.urlopen(req, context=self.ctx, timeout=60) as r:
            out = r.read().decode("utf-8", "replace")
        return out if raw else json.loads(out)

    def get(self, path, raw=False):
        return self.request("GET", path, raw=raw)

    def items(self, path):
        out, cont = [], None
        while True:
            sep = "&" if "?" in path else "?"
            p = path + sep + "limit=500" + ("&continue=" + urllib.parse.quote(cont) if cont else "")
            d = self.get(p)
            out += d.get("items", [])
            cont = d.get("metadata", {}).get("continue")
            if not cont:
                return out


# ------------------------------------------------------------------ state

class State:
    """Small JSON blob kept between runs: clear streaks, restart samples, CPU
    usage samples, node restarts, PaC queue and admission waits and run history. In-cluster it lives in
    ConfigMap cluster-observer-state (its own namespace, not in git)."""

    def __init__(self, kube, path=None, write=True):
        self.kube, self.path, self.write = kube, path, write
        self.data = {}
        self.backend = "none"
        try:
            if path:
                self.backend = "file"
                if os.path.exists(path):
                    self.data = json.load(open(path))
            elif kube.incluster:
                self.backend = "configmap"
                try:
                    cm = kube.get("/api/v1/namespaces/%s/configmaps/%s" % (kube.ns, STATE_NAME))
                    self.data = json.loads(cm.get("data", {}).get("state.json", "{}"))
                except urllib.error.HTTPError as e:
                    if e.code != 404:
                        raise
        except Exception as e:  # a broken state must not stop the checks
            print("state: could not load (%s); starting empty" % e, file=sys.stderr)
            self.data = {}
        for k in ("clear", "restarts", "node_usage", "node_starts", "pac_history", "first_seen"):
            self.data.setdefault(k, {})

    def save(self):
        if not self.write or self.backend == "none":
            return
        blob = json.dumps(self.data, sort_keys=True, separators=(",", ":"))
        if self.backend == "file":
            with open(self.path, "w") as f:
                f.write(blob)
            return
        path = "/api/v1/namespaces/%s/configmaps" % self.kube.ns
        body = {"apiVersion": "v1", "kind": "ConfigMap",
                "metadata": {"name": STATE_NAME, "namespace": self.kube.ns,
                             "labels": {"app.kubernetes.io/name": "cluster-observer"}},
                "data": {"state.json": blob}}
        try:
            self.kube.request("PUT", path + "/" + STATE_NAME, body)
        except urllib.error.HTTPError as e:
            if e.code != 404:
                raise
            self.kube.request("POST", path, body)


# ------------------------------------------------------------- collectors

class Observer:
    def __init__(self, kube, cfg, state, now=None, host_file=HOST_FILE):
        self.k, self.cfg, self.st = kube, cfg, state
        self.host_file = host_file
        self.now = now or now_utc()
        self.findings = []
        self.killswitch_hits = []       # (node, volume, pct) at or above disk.killswitch_pct
        self.covered = {}        # fingerprint still firing but not filed -> the finding that covers it
        self.ok = set()          # collectors that ran to completion this run
        self.errors = {}
        self.notes = []          # what we could not see, printed in the summary
        self.m = {}              # report metrics, public namespaces only
        self._pods = None

    # -- scope ---------------------------------------------------------
    def public(self, ns):
        if ns is None:
            return True
        c = self.cfg
        return ns in c["public_namespaces"] or any(ns.startswith(p) for p in c.get("public_namespace_prefixes", []))

    def add(self, f):
        self.findings.append(f)

    def pods(self):
        if self._pods is None:
            self._pods = self.k.items("/api/v1/pods")
        return self._pods

    def pac_repo(self, labels, annotations=None):
        """Owner repo of a PaC object, or the cluster repo."""
        org = labels.get("pipelinesascode.tekton.dev/url-org")
        name = labels.get("pipelinesascode.tekton.dev/url-repository")
        if org and name and org in self.cfg["github"]["app_orgs"]:
            return "%s/%s" % (org, name)
        return self.cfg["github"]["cluster_repo"]

    def repo_label(self, labels):
        """org/repo of a PaC object for the report; repos outside app_orgs are
        not named."""
        org = labels.get("pipelinesascode.tekton.dev/url-org")
        name = labels.get("pipelinesascode.tekton.dev/url-repository")
        if not (org and name):
            return "(no repo)"
        return "%s/%s" % (org, name) if org in self.cfg["github"]["app_orgs"] else "(other org)"

    def workload(self, pod):
        """Stable name for the thing that owns a pod (pods churn, owners don't)."""
        m = pod["metadata"]
        lab = m.get("labels", {}) or {}
        if "tekton.dev/pipelineTask" in lab or "tekton.dev/taskRun" in lab:
            repo = lab.get("pipelinesascode.tekton.dev/repository")
            pr = lab.get("pipelinesascode.tekton.dev/original-prname") or re.sub(r"-[a-z0-9]{5}$", "", lab.get("tekton.dev/pipelineRun", m["name"]))
            task = lab.get("tekton.dev/pipelineTask") or lab.get("tekton.dev/task", "task")
            return "pipeline/%s%s/%s" % (repo + "/" if repo else "", pr, task)
        for o in m.get("ownerReferences", []) or []:
            kind, name = o.get("kind"), o.get("name", "")
            if kind == "ReplicaSet":
                h = lab.get("pod-template-hash")
                return "deployment/" + (name[: -len(h) - 1] if h and name.endswith("-" + h) else name)
            if kind == "Job":
                return "cronjob/" + name.rsplit("-", 1)[0] if re.search(r"-\d{6,}$", name) else "job/" + name
            if kind:
                return "%s/%s" % (kind.lower(), name)
        return "pod/" + m["name"]

    def run(self):
        for name in self.cfg.get("collectors", COLLECTORS):
            try:
                fn = getattr(self, "c_" + name.replace("-", "_"))
                fn()
                self.ok.add(name)
            except Exception as e:
                self.errors[name] = "%s: %s" % (type(e).__name__, e)
                print("collector %s failed: %s" % (name, self.errors[name]), file=sys.stderr)
        return self.findings

    # -- PaC/Tekton queue ------------------------------------------------
    def c_pac_queue(self):
        c = self.cfg["pac"]
        win = dt.timedelta(minutes=c["queue_window_minutes"])
        day = dt.timedelta(hours=24)
        qhist = self.st.data.setdefault("queue", {})
        rep = self.m.setdefault("pac_queue", {})
        for ns in c["namespaces"]:
            waits, waiting_now = [], []
            hist = qhist.setdefault(ns, {})   # TaskRun uid[:12] -> [first step, epoch minute; wait min; repo]
            now_waits = []
            for t in self.k.items("/apis/tekton.dev/v1/namespaces/%s/taskruns" % ns):
                created = ts(t["metadata"]["creationTimestamp"])
                st = t.get("status", {}) or {}
                starts = [ts((x.get("terminated") or x.get("running") or {}).get("startedAt"))
                          for x in st.get("steps", []) or []]
                starts = [s for s in starts if s]
                done = any(x.get("type") == "Succeeded" and x.get("status") != "Unknown" for x in st.get("conditions", []) or [])
                repo = self.repo_label(t["metadata"].get("labels", {}) or {})
                if starts:
                    first = min(starts)
                    w = (first - created).total_seconds() / 60
                    if self.now - first <= win:
                        waits.append(w)
                    if self.now - first <= day:
                        key = (t["metadata"].get("uid") or t["metadata"]["name"])[:12]
                        hist[key] = [int(first.timestamp() // 60), round(w, 1), repo]
                elif not done and self.now - created <= dt.timedelta(hours=6):
                    # still queued: count the wait so far, or a stuck queue looks healthy
                    w = (self.now - created).total_seconds() / 60
                    waits.append(w)
                    waiting_now.append((w, t["metadata"]["name"]))
                    now_waits.append((w, repo))
            # report: 24 h kept in state (PaC prunes TaskRuns), plus the ones waiting now
            cut, hour = [int((self.now - d).timestamp() // 60) for d in (day, dt.timedelta(hours=1))]
            for k in [k for k, v in hist.items() if v[0] < cut]:
                del hist[k]
            by_repo = {}
            for v in hist.values():
                by_repo.setdefault(v[2], []).append(v[1])
            for w, r in now_waits:
                by_repo.setdefault(r, []).append(w)
            rep[ns] = {"last_1h": qstats([v[1] for v in hist.values() if v[0] >= hour] + [w for w, _ in now_waits]),
                       "last_24h": qstats([v[1] for v in hist.values()] + [w for w, _ in now_waits]),
                       "waiting_now": len(now_waits),
                       "history_from_at": iso(dt.datetime.fromtimestamp(min(v[0] for v in hist.values()) * 60, UTC)) if hist else None,
                       "by_repo_24h": {r: qstats(v) for r, v in sorted(by_repo.items())}}
            if len(waits) < c["queue_min_samples"]:
                continue
            p50, p90 = quantile(waits, 0.5), quantile(waits, 0.9)
            if p90 <= c["queue_p90_minutes"]:
                continue
            waiting_now.sort(reverse=True)
            ev = ["TaskRun queue time (creation to first step) over the last %d min, %d TaskRuns: "
                  "p50 **%.1f min**, p90 **%.1f min**, max %.1f min (threshold: p90 > %s min)."
                  % (c["queue_window_minutes"], len(waits), p50, p90, max(waits), c["queue_p90_minutes"]),
                  "TaskRuns with no step started yet: %d%s" % (len(waiting_now), (", longest: " + ", ".join(
                      "`%s` %.0f min" % (n, w) for w, n in waiting_now[:5])) if waiting_now else "")]
            ev += self._quota_line(ns)
            self.add(Finding("pac-queue/%s" % ns,
                             "PaC queue in %s: TaskRun p90 wait %.0f min (over %s min)" % (ns, p90, c["queue_p90_minutes"]),
                             self.cfg["github"]["cluster_repo"], ev,
                             "TaskRun p90 queue time in `%s` stays at or under %s min over a %d-minute window."
                             % (ns, c["queue_p90_minutes"], c["queue_window_minutes"]), ns))

    def _quota_line(self, ns):
        out = []
        try:
            for q in self.k.items("/api/v1/namespaces/%s/resourcequotas" % ns):
                st = q.get("status", {}) or {}
                parts = ["%s %s/%s" % (r, st.get("used", {}).get(r, "?"), h) for r, h in sorted(st.get("hard", {}).items())
                         if r in ("requests.cpu", "requests.memory", "pods")]
                out.append("ResourceQuota `%s`: %s" % (q["metadata"]["name"], ", ".join(parts)))
        except Exception:
            pass
        return out

    # -- PaC PipelineRun admission ---------------------------------------
    def c_pac_admission(self):
        """PipelineRun creation to status.startTime, per repo. A run held
        pending by admission has no TaskRuns, so pac-queue cannot see it."""
        c = self.cfg["pac"]
        win = c["admission_window_minutes"]
        rep = self.m.setdefault("pac_admission", {})
        for ns in c["namespaces"]:
            # PipelineRun uid[:12] -> [start, epoch minute; wait min; repo]
            hist = self.st.data.setdefault("admission", {}).setdefault(ns, {})
            pending = []  # (age min, name, repo)
            for p in self.k.items("/apis/tekton.dev/v1/namespaces/%s/pipelineruns" % ns):
                m, st = p["metadata"], p.get("status", {}) or {}
                created, started = ts(m["creationTimestamp"]), ts(st.get("startTime"))
                cond = [x for x in st.get("conditions", []) or [] if x.get("type") == "Succeeded"]
                done = bool(cond) and cond[0].get("status") != "Unknown"
                # Tekton also sets startTime on a run cancelled while pending: no TaskRun, never started
                if done and cond[0].get("reason") in self.CANCELLED and not st.get("childReferences"):
                    continue
                repo = self.repo_label(m.get("labels", {}) or {})
                if started:
                    hist[(m.get("uid") or m["name"])[:12]] = [
                        int(started.timestamp() // 60), round((started - created).total_seconds() / 60, 1), repo]
                elif not done:
                    pending.append(((self.now - created).total_seconds() / 60, m["name"], repo))
            day, hour, recent = [int((self.now - dt.timedelta(minutes=x)).timestamp() // 60) for x in (24 * 60, 60, win)]
            for k in [k for k, v in hist.items() if v[0] < day]:
                del hist[k]

            def waits(since, hist=hist, pending=pending):
                out = {}
                for t, w, r in hist.values():
                    out.setdefault(r, []).extend([w] if t >= since else [])
                for w, _, r in pending:
                    out.setdefault(r, []).append(w)
                return out

            last_1h, last_24h = waits(hour), waits(day)
            rep[ns] = {"history_from_at": iso(dt.datetime.fromtimestamp(min(v[0] for v in hist.values()) * 60, UTC)) if hist else None,
                       "by_repo": {r: {"pending_now": sum(x[2] == r for x in pending),
                                       "oldest_pending_min": round(max([x[0] for x in pending if x[2] == r] or [0])),
                                       "last_1h": qstats(last_1h[r]), "last_24h": qstats(last_24h[r])}
                                   for r in sorted(last_24h)}}
            slow = {r: v for r, v in waits(recent).items() if v and quantile(v, .9) > c["admission_p90_minutes"]}
            stuck = sorted((x for x in pending if x[0] > c["admission_pending_minutes"]), reverse=True)
            if not (slow or stuck):
                continue
            repos = sorted(set(slow) | {x[2] for x in stuck})
            ev = ["PipelineRun admission wait (creation to `status.startTime`; pending runs count with their age). "
                  "Thresholds: per-repository p90 > %s min over the last %d min, or a run pending > %s min."
                  % (c["admission_p90_minutes"], win, c["admission_pending_minutes"])]
            ev += ["- %s: p90 **%.1f min**, max %.1f min, %d run(s)" % (r, quantile(v, .9), max(v), len(v))
                   for r, v in sorted(slow.items())]
            if stuck:
                ev.append("Pending over %s min: %d, longest: %s" % (c["admission_pending_minutes"], len(stuck), ", ".join(
                    "`%s` (%s) %.0f min" % (n, r, w) for w, n, r in stuck[:5])))
            ev += self._quota_line(ns)
            self.add(Finding("pac-admission/%s" % ns,
                             "PaC admission wait in %s: %s" % (ns, ", ".join(repos)),
                             self.cfg["github"]["cluster_repo"], ev,
                             "In `%s`, every repository's PipelineRun p90 admission wait over %d min is at or under %s min, "
                             "and no run is pending longer than %s min."
                             % (ns, win, c["admission_p90_minutes"], c["admission_pending_minutes"]), ns))

    # -- Pending pods and why --------------------------------------------
    PENDING_REASONS = [
        ("insufficient-cpu", lambda m: "Insufficient cpu" in m),
        ("insufficient-memory", lambda m: "Insufficient memory" in m),
        ("pvc-node-pin", lambda m: "volume node affinity" in m or "PersistentVolume's node affinity" in m),
        ("pvc-missing", lambda m: "unbound immediate PersistentVolumeClaims" in m or "persistentvolumeclaim" in m.lower()),
        ("taint", lambda m: "untolerated taint" in m),
        ("node-selector", lambda m: "didn't match Pod's node affinity" in m),
    ]

    @classmethod
    def pending_reason(cls, msg):
        """Every scheduler complaint in the message, e.g. insufficient-cpu+pvc-node-pin
        (one node is full, the other cannot reach the pod's PVC)."""
        found = [name for name, hit in cls.PENDING_REASONS if hit(msg or "")]
        return "+".join(found) or "other"

    def c_pac_pending(self):
        c = self.cfg["pac"]
        min_age = dt.timedelta(minutes=c["pending_min_age_minutes"])
        rep = self.m.setdefault("pending", {})
        for p in self.pods():  # report: every Pending pod in a public namespace, any age
            m = p["metadata"]
            if p.get("status", {}).get("phase") != "Pending" or not self.public(m["namespace"]):
                continue
            cond = [x for x in p["status"].get("conditions", []) or [] if x.get("type") == "PodScheduled" and x.get("status") == "False"]
            why = self.pending_reason(cond[0].get("message")) if cond else "scheduled, starting"
            e = rep.setdefault(m["namespace"], {}).setdefault(why, {"pods": 0, "oldest_min": 0})
            e["pods"] += 1
            e["oldest_min"] = max(e["oldest_min"], round((self.now - ts(m["creationTimestamp"])).total_seconds() / 60))
        for ns in c["namespaces"]:
            groups = {}
            for p in self.pods():
                m = p["metadata"]
                if m["namespace"] != ns or p.get("status", {}).get("phase") != "Pending":
                    continue
                if self.now - ts(m["creationTimestamp"]) < min_age:
                    continue
                cond = [x for x in p["status"].get("conditions", []) or [] if x.get("type") == "PodScheduled" and x.get("status") == "False"]
                if not cond:
                    continue  # scheduled, pulling or initialising: not a queue problem
                why = self.pending_reason(cond[0].get("message"))
                groups.setdefault(why, []).append((ts(m["creationTimestamp"]), m["name"], cond[0].get("message", "")))
            for why, lst in sorted(groups.items()):
                lst.sort()
                oldest = (self.now - lst[0][0]).total_seconds() / 60
                ev = ["%d pod(s) in `%s` unschedulable for over %d min, reason **%s**; oldest waiting %.0f min."
                      % (len(lst), ns, c["pending_min_age_minutes"], why, oldest)]
                ev += ["- `%s` (%.0f min): %s" % (n, (self.now - t0).total_seconds() / 60, short(msg, 240)) for t0, n, msg in lst[:6]]
                ev += self._quota_line(ns)
                self.add(Finding("pac-pending/%s/%s" % (ns, why),
                                 "PaC pods Pending in %s: %s (%d pods, oldest %.0f min)" % (ns, why, len(lst), oldest),
                                 self.cfg["github"]["cluster_repo"], ev,
                                 "No pod in `%s` stays unschedulable for reason `%s` longer than %d min."
                                 % (ns, why, c["pending_min_age_minutes"]), ns))

    # -- Node CPU reserved vs used ---------------------------------------
    @staticmethod
    def pod_request(pod, res):
        sp = pod.get("spec", {})
        main = sum(qty(((x.get("resources") or {}).get("requests") or {}).get(res)) for x in sp.get("containers", []) or [])
        init = max([qty(((x.get("resources") or {}).get("requests") or {}).get(res)) for x in sp.get("initContainers", []) or []] or [0])
        return max(main, init) + qty((sp.get("overhead") or {}).get(res))

    @classmethod
    def pod_cpu_request(cls, pod):
        return cls.pod_request(pod, "cpu")

    def c_node_cpu(self):
        c = self.cfg["nodes"]
        use, mem_use = {}, {}
        try:
            for n in self.k.get("/apis/metrics.k8s.io/v1beta1/nodes").get("items", []):
                use[n["metadata"]["name"]] = qty(n["usage"]["cpu"])
                mem_use[n["metadata"]["name"]] = qty(n["usage"].get("memory"))
        except Exception as e:
            self.notes.append("node-cpu: metrics API unavailable (%s); used CPU unknown" % short(e, 120))
        samples = self.st.data["node_usage"]
        win = dt.timedelta(minutes=c["usage_window_minutes"])
        for n in self.k.items("/api/v1/nodes"):
            name = n["metadata"]["name"]
            alloc = qty(n["status"]["allocatable"]["cpu"])
            malloc = qty(n["status"]["allocatable"].get("memory"))
            by_ns, req, mreq = {}, 0.0, 0.0
            for p in self.pods():
                if p.get("spec", {}).get("nodeName") != name or p.get("status", {}).get("phase") in ("Succeeded", "Failed"):
                    continue
                r = self.pod_cpu_request(p)
                req += r
                mreq += self.pod_request(p, "memory")
                ns = p["metadata"]["namespace"]
                key = ns if self.public(ns) else "(other namespaces)"
                by_ns[key] = by_ns.get(key, 0) + r
            reserved = 100 * req / alloc if alloc else 0
            hist = [s for s in samples.get(name, []) if self.now - ts(s[0]) <= win]
            if name in use:
                hist.append([iso(self.now), round(100 * use[name] / alloc, 1)])
            samples[name] = hist
            self.m.setdefault("nodes", {})[name] = {
                "cpu_alloc_cores": round(alloc, 1), "cpu_requested_cores": round(req, 1), "cpu_requested_pct": round(reserved),
                "cpu_used_pct": round(100 * use[name] / alloc) if name in use and alloc else None,
                "cpu_used_mean_pct": round(statistics.mean(s[1] for s in hist)) if hist else None,
                "cpu_used_window_min": c["usage_window_minutes"],
                "mem_alloc_gib": round(malloc / 2**30, 1), "mem_requested_gib": round(mreq / 2**30, 1),
                "mem_requested_pct": round(100 * mreq / malloc) if malloc else None,
                "mem_used_gib": round(mem_use[name] / 2**30, 1) if name in mem_use else None,
                "mem_used_pct": round(100 * mem_use[name] / malloc) if name in mem_use and malloc else None,
                "cpu_requests_by_namespace": {k: round(v, 1) for k, v in sorted(by_ns.items(), key=lambda kv: -kv[1])[:6]}}
            if not hist:
                continue
            used = statistics.mean(s[1] for s in hist)
            if reserved > c["reserved_pct"] and used < c["used_pct"]:
                top = sorted(by_ns.items(), key=lambda kv: -kv[1])[:6]
                self.add(Finding("node-cpu/%s" % name,
                                 "Node %s CPU over-reserved: %d%% requested, %d%% used" % (name, reserved, used),
                                 self.cfg["github"]["cluster_repo"],
                                 ["Allocatable %.1f cores; requested %.1f cores (**%.0f%%**); used **%.0f%%** "
                                  "(mean of %d sample(s) over %d min). Thresholds: requested > %s%% and used < %s%%."
                                  % (alloc, req, reserved, used, len(hist), c["usage_window_minutes"], c["reserved_pct"], c["used_pct"]),
                                  "Requests by namespace: " + ", ".join("`%s` %.1f" % kv for kv in top),
                                  "Pods that request far more CPU than they use block scheduling (see Pending pods) while the node idles."],
                                 "On `%s`, requested CPU is at or under %s%% of allocatable, or measured use is at or over %s%%."
                                 % (name, c["reserved_pct"], c["used_pct"])))

    # -- ResourceQuota near its ceiling ----------------------------------
    def c_quota(self):
        c = self.cfg["quota"]
        for q in self.k.items("/api/v1/resourcequotas"):
            ns, name = q["metadata"]["namespace"], q["metadata"]["name"]
            if self.public(ns):
                qs = q.get("status", {}) or {}
                self.m.setdefault("quota", []).append({"namespace": ns, "name": name, "resources": {
                    r: {"used": (qs.get("used") or {}).get(r, "0"), "hard": h,
                        "pct": round(100 * qty((qs.get("used") or {}).get(r, "0")) / qty(h)) if qty(h) else None}
                    for r, h in sorted((qs.get("hard") or {}).items())}})
            if ns not in c.get("namespaces", []) and not (c.get("namespaces") == ["*"] and self.public(ns)):
                continue
            st = q.get("status", {}) or {}
            over = []
            for r, h in sorted((st.get("hard") or {}).items()):
                hv, uv = qty(h), qty((st.get("used") or {}).get(r, "0"))
                if hv and 100 * uv / hv >= c["used_pct"]:
                    over.append("`%s` %s / %s (%.0f%%)" % (r, st["used"].get(r), h, 100 * uv / hv))
            if over:
                blocked = 0
                try:
                    for t in self.k.items("/apis/tekton.dev/v1/namespaces/%s/taskruns" % ns):
                        blocked += any(x.get("type") == "Succeeded" and x.get("status") == "Unknown" and
                                       x.get("reason") == "ExceededResourceQuota"
                                       for x in (t.get("status", {}) or {}).get("conditions", []) or [])
                except Exception:
                    pass
                if blocked:
                    over.append("TaskRuns waiting now with ExceededResourceQuota (no pod created yet): **%d**" % blocked)
                self.add(Finding("quota/%s/%s" % (ns, name),
                                 "ResourceQuota %s/%s at its ceiling (%s)" % (ns, name, ", ".join(o.split("`")[1] for o in over if o.startswith("`"))),
                                 self.cfg["github"]["cluster_repo"],
                                 ["ResourceQuota `%s` in `%s` is at or over %s%% of:" % (name, ns, c["used_pct"])] + ["- " + o for o in over]
                                 + ["New pods past the ceiling are refused (TaskRuns report ExceededResourceQuota) and wait."],
                                 "Every resource of ResourceQuota `%s/%s` is under %s%% used." % (ns, name, c["used_pct"]), ns))

    # -- A required PaC check red on every run, default branch red ---------
    def _pac_runs(self, ns):
        """Completed PaC PipelineRuns, merged into the history kept in state
        (PaC prunes runs past max-keep-runs, so the cluster alone forgets)."""
        hist = self.st.data["pac_history"]
        live = {}
        for p in self.k.items("/apis/tekton.dev/v1/namespaces/%s/pipelineruns" % ns):
            m = p["metadata"]
            lab, ann = m.get("labels", {}) or {}, m.get("annotations", {}) or {}
            if "pipelinesascode.tekton.dev/original-prname" not in lab:
                continue
            cond = [x for x in (p.get("status", {}) or {}).get("conditions", []) or [] if x.get("type") == "Succeeded"]
            if not cond or cond[0].get("status") == "Unknown" or not p["status"].get("completionTime"):
                continue
            key = "%s:%s:%s" % (self.pac_repo(lab), lab["pipelinesascode.tekton.dev/original-prname"],
                                "push" if lab.get("pipelinesascode.tekton.dev/event-type") == "push" else "pr")
            rec = {"name": m["name"], "done": p["status"]["completionTime"], "reason": cond[0].get("reason", ""),
                   "pr": lab.get("pipelinesascode.tekton.dev/pull-request", ""),
                   "sha": lab.get("pipelinesascode.tekton.dev/sha", "")[:12],
                   "branch": ann.get("pipelinesascode.tekton.dev/branch", ""),
                   "event": lab.get("pipelinesascode.tekton.dev/event-type", "")}
            live.setdefault(key, []).append(rec)
            self._live_runs[m["name"]] = p
            self.st.data.setdefault("runs24", {})[m["name"]] = [
                rec["done"], self.repo_label(lab), lab["pipelinesascode.tekton.dev/original-prname"],
                "push" if rec["event"] == "push" else "pr", rec["reason"]]
        keep = self.cfg["pac"].get("history_keep", 20)
        for key, recs in live.items():
            merged = {r["name"]: r for r in hist.get(key, [])}
            merged.update({r["name"]: r for r in recs})
            hist[key] = sorted(merged.values(), key=lambda r: r["done"])[-keep:]
        cutoff = self.now - dt.timedelta(days=7)
        for key in list(hist):
            hist[key] = [r for r in hist[key] if ts(r["done"]) >= cutoff]
            if not hist[key]:
                del hist[key]
        return hist

    CANCELLED = ("Cancelled", "PipelineRunCancelled", "CancelledRunningFinally", "StoppedRunningFinally", "Stopped")
    FAILED = ("Failed", "PipelineRunTimeout", "TaskRunTimeout", "CouldntGetPipeline", "CouldntGetTask",
              "PipelineValidationFailed", "InvalidTaskResultReference", "Timeout")

    @classmethod
    def red_streak(cls, runs, n, min_prs, failed=None):
        """The last n non-cancelled completed runs, if all failed across at
        least min_prs distinct pull requests; else None."""
        real = [r for r in runs if r["reason"] not in cls.CANCELLED]
        last = real[-n:]
        if len(last) < n or any(r["reason"] not in (failed or cls.FAILED) for r in last):
            return None
        if len({r["pr"] or r["sha"] for r in last}) < min_prs:
            return None
        return last

    def failing_step(self, ns, prun):
        """(task, step, log excerpt) of the first failed step of a PipelineRun."""
        pat = re.compile(self.cfg["pac"]["log_match"])
        for ref in (prun.get("status", {}) or {}).get("childReferences", []) or []:
            if ref.get("kind") != "TaskRun":
                continue
            try:
                tr = self.k.get("/apis/tekton.dev/v1/namespaces/%s/taskruns/%s" % (ns, ref["name"]))
            except Exception:
                continue
            st = tr.get("status", {}) or {}
            cond = [x for x in st.get("conditions", []) or [] if x.get("type") == "Succeeded"]
            if not cond or cond[0].get("status") != "False":
                continue
            bad = [s for s in st.get("steps", []) or [] if (s.get("terminated") or {}).get("exitCode", 0) != 0]
            step = bad[0] if bad else None
            lines = []
            if step and st.get("podName"):
                try:
                    log = self.k.get("/api/v1/namespaces/%s/pods/%s/log?container=%s&tailLines=%d"
                                     % (ns, st["podName"], step.get("container", "step-" + step["name"]),
                                        self.cfg["pac"]["log_tail_lines"]), raw=True)
                    hits = [l for l in log.splitlines() if pat.search(l)]
                    lines = [short(redact(l), 300) for l in hits[-self.cfg["pac"]["log_lines"]:]]
                    if not lines:
                        lines = ["(no line matched; last lines:)"] + [short(redact(l), 300) for l in log.splitlines()[-5:]]
                except Exception as e:
                    lines = ["(log not available: %s)" % short(e, 120)]
            msg = short(redact(cond[0].get("message", "")), 300)
            return ref.get("pipelineTaskName", ref["name"]), (step or {}).get("name", "?"), \
                (step or {}).get("terminated", {}).get("exitCode"), msg, lines
        return None

    def c_pac_red(self):
        c = self.cfg["pac"]
        self._live_runs = {}
        for ns in c["namespaces"]:
            hist = self._pac_runs(ns)
            self._report_runs()
            for key, runs in sorted(hist.items()):
                repo, pipeline, kind = key.rsplit(":", 2)
                if kind == "pr":
                    last = self.red_streak(runs, c["red_last_n"], c["red_min_distinct_prs"], c.get("red_reasons"))
                    if not last:
                        continue
                    span = "%s to %s" % (last[0]["done"], last[-1]["done"])
                    ev = ["The last %d completed pull-request runs of PaC pipeline `%s` all failed (cancelled runs not counted), "
                          "across %d pull requests, %s. A check that fails on every PR usually means the default branch is broken, "
                          "or the check itself is." % (len(last), pipeline, len({r["pr"] for r in last}), span),
                          "", "| PipelineRun | PR | sha | finished | result |", "|---|---|---|---|---|"]
                    ev += ["| `%s` | #%s | `%s` | %s | %s |" % (r["name"], r["pr"], r["sha"], r["done"], r["reason"]) for r in last]
                    ev += self._step_evidence(ns, last)
                    self.add(Finding("pac-red/%s/%s" % (repo, pipeline),
                                     "PaC check %s failed on the last %d PR runs" % (pipeline, len(last)),
                                     repo, ev,
                                     "A pull-request run of `%s` completes successfully (fix the default branch or the check, "
                                     "not the PRs)." % pipeline, ns))
                else:
                    pushes = [r for r in runs if r["reason"] not in self.CANCELLED and
                              (r["branch"].replace("refs/heads/", "") in c["default_branches"])]
                    last = pushes[-c["push_red_consecutive"]:]
                    if len(last) < c["push_red_consecutive"] or any(r["reason"] not in c.get("red_reasons", self.FAILED) for r in last):
                        continue
                    branch = last[-1]["branch"].replace("refs/heads/", "")
                    ev = ["The last %d push runs of PaC pipeline `%s` on `%s` failed:" % (len(last), pipeline, branch),
                          "", "| PipelineRun | sha | finished | result |", "|---|---|---|---|"]
                    ev += ["| `%s` | `%s` | %s | %s |" % (r["name"], r["sha"], r["done"], r["reason"]) for r in last]
                    ev += self._step_evidence(ns, last)
                    self.add(Finding("pac-push-red/%s/%s/%s" % (repo, pipeline, branch),
                                     "Default branch %s is red: PaC %s failed on the last %d pushes" % (branch, pipeline, len(last)),
                                     repo, ev, "A push run of `%s` on `%s` completes successfully." % (pipeline, branch), ns))

    TIMEOUT = ("PipelineRunTimeout", "TaskRunTimeout", "Timeout")

    @classmethod
    def run_class(cls, reason):
        if reason in ("Succeeded", "Completed"):
            return "ok"
        if reason in cls.CANCELLED:
            return "cancelled"
        return "timeout" if reason in cls.TIMEOUT else "failed"

    def _report_runs(self):
        """Completed PaC runs per repo over 24 h (state keeps them past PaC's
        pruning). Rates are of non-cancelled runs."""
        runs = self.st.data.setdefault("runs24", {})
        for k in [k for k, v in runs.items() if self.now - ts(v[0]) > dt.timedelta(hours=24)]:
            del runs[k]
        out = {}
        for _done, repo, _pipeline, _event, reason in runs.values():
            e = out.setdefault(repo, {"runs": 0, "ok": 0, "failed": 0, "timeout": 0, "cancelled": 0})
            e["runs"] += 1
            e[self.run_class(reason)] += 1
        for e in out.values():
            real = e["runs"] - e["cancelled"]
            for k in ("ok", "failed", "timeout"):
                e[k + "_pct"] = round(100 * e[k] / real) if real else None
        self.m["pac_runs_24h"] = dict(sorted(out.items(), key=lambda kv: (-kv[1]["runs"], kv[0])))

    def _step_evidence(self, ns, last):
        for r in reversed(last):
            p = self._live_runs.get(r["name"])
            if not p:
                continue
            fs = self.failing_step(ns, p)
            if not fs:
                continue
            task, step, code, msg, lines = fs
            ev = ["", "Latest failure, `%s`: task `%s`, step `%s`, exit code %s." % (r["name"], task, step, code)]
            if msg:
                ev.append("Tekton: %s" % msg)
            if lines:
                ev += ["", "```text"] + lines + ["```"]
            return ev
        return ["", "(The failing runs' pods were already pruned: no step log available.)"]

    # -- Pods: stuck, OOMKilled, restarting --------------------------------
    def _route(self, pod):
        lab = pod["metadata"].get("labels", {}) or {}
        if "pipelinesascode.tekton.dev/original-prname" in lab:
            return self.pac_repo(lab)
        return self.cfg["github"]["cluster_repo"]

    def c_pods(self):
        c = self.cfg["pods"]
        stuck_min = dt.timedelta(minutes=c["stuck_min_minutes"])
        oom_win = dt.timedelta(minutes=c["oom_window_minutes"])
        rwin = dt.timedelta(minutes=60)
        samples = self.st.data["restarts"]
        seen_keys = set()
        stuck, ooms, restarts, report_pods = {}, {}, {}, {}
        for p in self.pods():
            m, st = p["metadata"], p.get("status", {}) or {}
            ns = m["namespace"]
            if ns in c["exclude_namespaces"]:
                continue
            wl = self.workload(p)
            age = self.now - ts(m["creationTimestamp"])
            for cs in (st.get("initContainerStatuses") or []) + (st.get("containerStatuses") or []):
                cname = cs["name"]
                wait = (cs.get("state") or {}).get("waiting") or {}
                if wait.get("reason") in c["stuck_reasons"] and age >= stuck_min:
                    if wait["reason"] != "CrashLoopBackOff" or cs.get("restartCount", 0) >= c["crashloop_min_restarts"]:
                        stuck.setdefault((ns, wl, cname, wait["reason"]), []).append((m["name"], age, cs.get("restartCount", 0), wait.get("message", ""), p))
                for t in ((cs.get("state") or {}).get("terminated"), (cs.get("lastState") or {}).get("terminated")):
                    if t and t.get("reason") == "OOMKilled" and t.get("finishedAt") and self.now - ts(t["finishedAt"]) <= oom_win:
                        ooms.setdefault((ns, wl, cname), []).append((m["name"], t["finishedAt"], p))
                        break
                key = "%s/%s/%s" % (ns, m["name"], cname)
                seen_keys.add(key)
                cnt = cs.get("restartCount", 0)
                hist = [s for s in samples.get(key, []) if self.now - ts(s[0]) <= rwin + dt.timedelta(minutes=15)]
                base = None
                older = [s for s in hist if self.now - ts(s[0]) >= dt.timedelta(minutes=45)]
                if older:
                    base = older[-1][1]
                elif age <= rwin:
                    base = 0
                if cnt or hist:
                    hist.append([iso(self.now), cnt])
                    samples[key] = hist[-6:]
                if self.public(ns):  # report: restarting, OOMKilled (24 h) or waiting badly now
                    d1h = cnt - base if base is not None else None
                    oom = [t["finishedAt"] for t in ((cs.get("state") or {}).get("terminated"), (cs.get("lastState") or {}).get("terminated"))
                           if t and t.get("reason") == "OOMKilled" and t.get("finishedAt") and self.now - ts(t["finishedAt"]) <= dt.timedelta(hours=24)]
                    bad = wait.get("reason") if wait.get("reason") in c["stuck_reasons"] else None
                    if bad or oom or (d1h or 0) > 0:
                        r = report_pods.setdefault((ns, wl, cname), {"namespace": ns, "workload": wl, "container": cname, "pods": 0,
                                                                     "restarts_1h": 0, "restarts_total": 0, "waiting": [], "oom_last_at": None})
                        r["pods"] += 1
                        r["restarts_1h"] += max(d1h or 0, 0)
                        r["restarts_total"] += cnt
                        if bad and bad not in r["waiting"]:
                            r["waiting"].append(bad)
                        if oom:
                            r["oom_last_at"] = max([x for x in [r["oom_last_at"]] + oom if x])
                if base is not None and cnt - base > c["restarts_per_hour"]:
                    restarts.setdefault((ns, wl, cname), []).append((m["name"], cnt - base, cnt, p))
        for k in list(samples):
            if k not in seen_keys or not samples[k]:
                del samples[k]
        self.m["pods"] = sorted(report_pods.values(), key=lambda r: (not r["waiting"], not r["oom_last_at"], -r["restarts_1h"],
                                                                     r["namespace"], r["workload"]))
        for (ns, wl, cname, reason), lst in sorted(stuck.items(), key=lambda kv: kv[0]):
            ev = ["%d pod(s) of `%s` in `%s`, container `%s`, waiting in **%s** (threshold: pod older than %d min%s):"
                  % (len(lst), wl, ns, cname, reason, c["stuck_min_minutes"],
                     ", %d+ restarts" % c["crashloop_min_restarts"] if reason == "CrashLoopBackOff" else "")]
            ev += ["- `%s`: age %s, restarts %d. %s" % (n, _age(a), r, short(redact(msg), 240)) for n, a, r, msg, _ in lst[:5]]
            self.add(Finding("pod-stuck/%s/%s/%s/%s" % (ns, wl, cname, reason),
                             "%s: %s/%s container %s" % (reason, ns, wl, cname), self._route(lst[0][4]), ev,
                             "No pod of `%s` in `%s` has container `%s` waiting in `%s`." % (wl, ns, cname, reason), ns))
        for (ns, wl, cname), lst in sorted(ooms.items(), key=lambda kv: kv[0]):
            lim = _container_limit(lst[0][2], cname)
            ev = ["Container `%s` of `%s` in `%s` was OOMKilled %d time(s) in the last %d min (memory limit %s):"
                  % (cname, wl, ns, len(lst), c["oom_window_minutes"], lim or "none")]
            ev += ["- `%s` at %s" % (n, f) for n, f, _ in lst[:6]]
            self.add(Finding("oom/%s/%s/%s" % (ns, wl, cname), "OOMKilled: %s/%s container %s" % (ns, wl, cname),
                             self._route(lst[0][2]), ev,
                             "No OOMKilled termination of `%s` container `%s` within %d min (raise the limit or cut the memory use)."
                             % (wl, cname, c["oom_window_minutes"]), ns))
        for (ns, wl, cname), lst in sorted(restarts.items(), key=lambda kv: kv[0]):
            ev = ["Container `%s` of `%s` in `%s` restarted more than %d times in about an hour:"
                  % (cname, wl, ns, c["restarts_per_hour"])]
            ev += ["- `%s`: +%d in the last hour (total %d)" % (n, d, t) for n, d, t, _ in lst[:6]]
            self.add(Finding("restarts/%s/%s/%s" % (ns, wl, cname), "Restarting: %s/%s container %s" % (ns, wl, cname),
                             self._route(lst[0][3]), ev,
                             "Container `%s` of `%s` restarts at most %d times an hour."
                             % (cname, wl, c["restarts_per_hour"]), ns))

    # -- Flux ------------------------------------------------------------
    FLUX = [("kustomize.toolkit.fluxcd.io/v1", "kustomizations", "Kustomization"),
            ("helm.toolkit.fluxcd.io/v2", "helmreleases", "HelmRelease"),
            ("source.toolkit.fluxcd.io/v1", "gitrepositories", "GitRepository"),
            ("source.toolkit.fluxcd.io/v1", "helmrepositories", "HelmRepository"),
            ("source.toolkit.fluxcd.io/v1", "ocirepositories", "OCIRepository")]

    def c_flux(self):
        c = self.cfg["flux"]
        private = set(c["private_sources"])
        rep = self.m.setdefault("flux", {"ready": 0, "not_ready": 0, "suspended": 0, "not_ready_objects": []})
        for api, plural, kind in self.FLUX:
            try:
                objs = self.k.items("/apis/%s/%s" % (api, plural))
            except Exception as e:
                if "404" in str(e) or "NotFound" in str(e) or "the server could not find" in str(e):
                    continue
                raise
            for o in objs:
                m, sp = o["metadata"], o.get("spec", {}) or {}
                if not self.public(m["namespace"]):
                    continue
                src = sp.get("sourceRef") or ((sp.get("chart") or {}).get("spec") or {}).get("sourceRef") or {}
                if m["name"] in private or src.get("name") in private:
                    continue  # James's private repository: never reported publicly
                if sp.get("suspend"):
                    rep["suspended"] += 1
                    continue
                ready = [x for x in (o.get("status", {}) or {}).get("conditions", []) or [] if x.get("type") == "Ready"]
                if ready and ready[0].get("status") == "True":
                    rep["ready"] += 1
                    continue
                since = ts(ready[0]["lastTransitionTime"]) if ready and ready[0].get("lastTransitionTime") else ts(m["creationTimestamp"])
                mins = (self.now - since).total_seconds() / 60
                rep["not_ready"] += 1
                rep["not_ready_objects"].append({"kind": kind, "namespace": m["namespace"], "name": m["name"],
                                                 "reason": (ready[0] if ready else {}).get("reason", "?"), "minutes": round(mins)})
                if mins < c["not_ready_minutes"]:
                    continue
                r = ready[0] if ready else {}
                self.add(Finding("flux/%s/%s/%s" % (kind, m["namespace"], m["name"]),
                                 "Flux %s %s/%s not Ready for %.0f min" % (kind, m["namespace"], m["name"], mins),
                                 self.cfg["github"]["cluster_repo"],
                                 ["Flux %s `%s/%s`: Ready=%s, reason **%s**, since %s (%.0f min; threshold %s min)."
                                  % (kind, m["namespace"], m["name"], r.get("status", "missing"), r.get("reason", "?"),
                                     iso(since), mins, c["not_ready_minutes"]),
                                  "", "```text", short(redact(r.get("message", "(no message)")), 800), "```",
                                  "Check: `flux get %s -n %s %s`" % (plural, m["namespace"], m["name"])],
                                 "Flux %s `%s/%s` is Ready." % (kind, m["namespace"], m["name"]), m["namespace"]))

    # -- PVC usage ---------------------------------------------------------
    def c_pvc(self):
        c = self.cfg["pvc"]
        # A volume that reports a filesystem a disk/ signal already watches (at
        # no higher a threshold) is not filed again for its bytes.
        d_cfg = self.cfg.get("disk") or {}
        disk_on = "disk" in self.cfg["collectors"] and d_cfg.get("used_pct", 101) <= c["used_pct"]
        scratch = {(p["metadata"]["namespace"], p["metadata"]["name"])
                   for p in (self.k.items("/api/v1/persistentvolumeclaims") if disk_on else [])
                   if (p.get("spec") or {}).get("storageClassName") == d_cfg["scratch_storage_class"]}
        seen = {}
        for n in self.k.items("/api/v1/nodes"):
            name = n["metadata"]["name"]
            try:
                d = self.k.get("/api/v1/nodes/%s/proxy/stats/summary" % name)
            except Exception as e:
                self.notes.append("pvc: kubelet stats on %s unavailable (%s)" % (name, short(e, 120)))
                continue
            node_fs = ((d.get("node") or {}).get("fs") or {}).get("capacityBytes")
            for p in d.get("pods", []) or []:
                for v in p.get("volume", []) or []:
                    ref = v.get("pvcRef")
                    if not ref or not v.get("capacityBytes"):
                        continue
                    key = (ref["namespace"], ref["name"])
                    shared = disk_on and (key in scratch or v["capacityBytes"] == node_fs)
                    seen[key] = (name, v, shared)
        rep = self.m.setdefault("pvc", [])
        for (ns, pvc), (node, v, shared) in sorted(seen.items()):
            if not self.public(ns):
                continue
            pct = 100 * v.get("usedBytes", 0) / v["capacityBytes"]
            ipct = 100 * v.get("inodesUsed", 0) / v["inodes"] if v.get("inodes") else 0
            rep.append({"namespace": ns, "name": pvc, "node": node, "used_gib": round(v.get("usedBytes", 0) / 2**30, 1),
                        "capacity_gib": round(v["capacityBytes"] / 2**30, 1), "used_pct": round(pct), "inodes_pct": round(ipct)})
            # the disk/ signals do not check inodes
            if (shared or pct < c["used_pct"]) and ipct < c["used_pct"]:
                continue
            self.add(Finding("pvc/%s/%s" % (ns, pvc), "PVC %s/%s %.0f%% full" % (ns, pvc, max(pct, ipct)),
                             self.cfg["github"]["cluster_repo"],
                             ["PVC `%s` in `%s` on node `%s`: %.1f GiB used of %.1f GiB (**%.0f%%**), inodes %.0f%% "
                              "(threshold %s%%). Measured by the kubelet (stats/summary); a hostPath-backed volume reports its "
                              "filesystem, which may be shared." % (pvc, ns, node, v.get("usedBytes", 0) / 2**30,
                                                                     v["capacityBytes"] / 2**30, pct, ipct, c["used_pct"])],
                             "PVC `%s/%s` is under %s%% used (bytes and inodes)." % (ns, pvc, c["used_pct"]), ns))

    # -- Node disk: root filesystem and the tuna-ci-scratch volume ------------
    def c_disk(self):
        """Read-only. Root: node.fs of the kubelet stats/summary. Scratch: the
        filesystem behind PVCs of the scratch storage class (local-path, one
        directory on the scratch mount, so a volume reports the mount's usage);
        it is only measurable on a node while such a PVC is mounted there."""
        c = self.cfg["disk"]
        scratch = {(p["metadata"]["namespace"], p["metadata"]["name"]) for p in self.k.items("/api/v1/persistentvolumeclaims")
                   if (p.get("spec") or {}).get("storageClassName") == c["scratch_storage_class"]}
        rep = self.m.setdefault("disk", [])
        for n in self.k.items("/api/v1/nodes"):
            node = n["metadata"]["name"]
            try:
                d = self.k.get("/api/v1/nodes/%s/proxy/stats/summary" % node)
            except Exception as e:
                self.notes.append("disk: kubelet stats on %s unavailable (%s)" % (node, short(e, 120)))
                continue
            fs = (d.get("node") or {}).get("fs") or {}
            vols = [v for p in d.get("pods", []) or [] for v in p.get("volume", []) or []
                    if v.get("capacityBytes") and (v.get("pvcRef") or {}).get("namespace") is not None
                    and (v["pvcRef"]["namespace"], v["pvcRef"]["name"]) in scratch]
            usage = {}
            if fs.get("capacityBytes"):
                usage["root"] = fs
            if vols:
                usage["tuna-ci-scratch"] = max(vols, key=lambda v: v.get("usedBytes", 0) / v["capacityBytes"])
            # A scratch volume the size of the root filesystem is that filesystem:
            # when root is filed, do not file the same disk a second time.
            covered = ("root" in usage and "tuna-ci-scratch" in usage
                       and 100 * fs.get("usedBytes", 0) / fs["capacityBytes"] >= c["used_pct"]
                       and usage["tuna-ci-scratch"]["capacityBytes"] == fs["capacityBytes"])
            for kind, v in sorted(usage.items()):
                pct = 100 * v.get("usedBytes", 0) / v["capacityBytes"]
                rep.append({"node": node, "volume": kind, "used_gib": round(v.get("usedBytes", 0) / 2**30, 1),
                            "capacity_gib": round(v["capacityBytes"] / 2**30, 1), "used_pct": round(pct)})
                ks = killswitch_on(c) and node in c.get("killswitch_nodes", []) and pct >= c["killswitch_pct"]
                if ks:
                    self.killswitch_hits.append((node, kind, round(pct)))
                if pct < c["used_pct"]:
                    continue
                if covered and kind == "tuna-ci-scratch":
                    self.covered["disk/%s/%s" % (node, kind)] = "disk/%s/root" % node
                    continue
                self.add(Finding("disk/%s/%s" % (node, kind), "Disk %s on %s %.0f%% full" % (kind, node, pct),
                                 self.cfg["github"]["cluster_repo"],
                                 ["Node `%s` %s: %.1f GiB used of %.1f GiB (**%.0f%%**, alert threshold %s%%). Measured by the "
                                  "kubelet (stats/summary).%s%s"
                                  % (node, "root filesystem" if kind == "root" else "tuna-ci-scratch volume",
                                     v.get("usedBytes", 0) / 2**30, v["capacityBytes"] / 2**30, pct, c["used_pct"],
                                     KILLSWITCH_NOTE % (c["killswitch_pct"], c["killswitch_branch"]) if ks else
                                     " Alert only below %s%%." % c["killswitch_pct"] if killswitch_on(c) and node in c.get("killswitch_nodes", [])
                                     else " Alert only.",
                                     " The tuna-ci-scratch volume is on the same filesystem and is covered by this finding."
                                     if covered and kind == "root" else "")],
                                 "Node `%s` %s is under %s%% used." % (node, kind, c["used_pct"])))

    # -- karnataka /var, from the host data ---------------------------------
    def c_var(self):
        """The pod cannot see karnataka's /var, so this reads what the host
        reports. Raises on missing or stale data: a collector that errored does
        not count as clear. headroom.log can stop while the ConfigMap stays
        fresh, so both timestamps are checked."""
        stale = (self.cfg.get("report") or {}).get("host_stale_minutes", 60)
        host = load_host(self.host_file, self.now, stale)
        if not host:
            raise RuntimeError("no host data")
        head = host.get("headroom") or {}
        measured = ts(head.get("measured_at"))
        if host["stale"] or not measured or self.now - measured > dt.timedelta(minutes=stale):
            raise RuntimeError("host data is stale")
        if head.get("var_free_gib") is None:
            raise RuntimeError("host data has no var_free_gib")
        free, least = int(head["var_free_gib"]), self.cfg["var"]["min_free_gib"]
        if free < least:
            self.add(Finding("var/karnataka", "/var on karnataka has %d GiB free" % free,
                             self.cfg["github"]["cluster_repo"],
                             ["Node `karnataka` `/var`: **%d GiB free** (alert below %s GiB), from `headroom.log` at %s. "
                              "Neither kubelet image GC nor eviction protects this disk (see `docs/control-plane.md`)."
                              % (free, least, head["measured_at"])],
                             "`/var` on karnataka has at least %s GiB free." % least))

    # -- karnataka's PaC cache volumes, from the pruner's log -----------------
    def pruner_pod(self, node):
        """The newest pod of the node's pruner Jobs, or None."""
        prefix = "pac-cache-pruner-%s-" % node
        mine = [p for p in self.pods() if p["metadata"].get("namespace") == "pac-tuna-os" and any(
            o.get("kind") == "Job" and str(o.get("name")).startswith(prefix)
            for o in p["metadata"].get("ownerReferences") or [])]
        return max(mine, key=lambda p: p["metadata"]["creationTimestamp"], default=None)

    def pruner_log(self, pod):
        return self.k.get("/api/v1/namespaces/pac-tuna-os/pods/%s/log?container=pruner&limitBytes=%d"
                          % (pod["metadata"]["name"], RUN_LOG_BYTES), raw=True)

    def c_cache(self):
        """Sizes karnataka's newest pruner pod logged, against the pruner's
        caps. A Failed pod counts: the pruner exits 1 on an unmet cap. Like
        c_var, raises on missing or stale data; a cache that was measured is
        still filed when another one's size is missing."""
        c = self.cfg["cache"]
        pod = self.pruner_pod("karnataka")
        if not pod:
            raise RuntimeError("no karnataka pruner pod")
        created = pod["metadata"]["creationTimestamp"]
        if self.now - ts(created) > dt.timedelta(hours=c["pod_stale_hours"]):
            raise RuntimeError("the newest karnataka pruner pod is stale (created %s)" % created)
        log = self.pruner_log(pod)
        if log_cut_off(log):
            raise RuntimeError("the pruner log is cut off")
        # The whole log, not the report's last lines; the last size line wins.
        sizes = {m[1]: int(m[2]) for m in map(PRUNER_SIZE_RE.fullmatch, log.split("\n")) if m}
        missing = []
        for name, cap in c["caps_gib"].items():
            volume = "%s-cache" % name
            if volume not in sizes:
                missing.append(volume)
                continue
            size, most = sizes[volume] / 2**20, cap + c["margin_gib"]
            if size > most:
                self.add(Finding("cache/%s" % name, "PaC cache %s on karnataka is over its %d GiB cap" % (name, cap),
                                 self.cfg["github"]["cluster_repo"],
                                 ["PaC cache `%s` on `karnataka`: **%.1f GiB**, cap %d GiB (alert above %d GiB), measured by "
                                  "`du` in the pruner pod created %s. The CronJob `pac-cache-pruner-karnataka` "
                                  "(`infrastructure/pac-tuna-os/cache-pruner.yaml`) should hold it under the cap."
                                  % (name, size, cap, most, created)],
                                 "PaC cache `%s` is at most %d GiB." % (name, most)))
        if missing:
            raise RuntimeError("the pruner log has no size for %s" % ", ".join(missing))

    # -- what the PaC cache pruner did (report only) --------------------------
    def c_cache_pruner(self):
        """State and summary lines of each node's newest pruner pod. Files
        nothing: it is how the report shows a pod that does not start and how
        full each capped volume is."""
        rows = []
        for node in ("karnataka", "bihar"):
            pod = self.pruner_pod(node)
            if not pod:
                rows.append({"node": node, "created_at": None, "phase": None, "reasons": [], "log": []})
                continue
            st = pod.get("status") or {}
            reasons = []
            for c in st.get("containerStatuses") or []:
                state = c.get("state") or {}
                why = (state.get("waiting") or state.get("terminated") or {}).get("reason")
                if why:
                    reasons.append(short(redact("%s: %s" % (c.get("name"), why)), 100))
            try:
                lines = pruner_lines(self.pruner_log(pod))
            except Exception as e:
                lines = ["(log not available: %s)" % short(redact(str(e)), 120)]
            rows.append({"node": node, "created_at": pod["metadata"].get("creationTimestamp"),
                         "phase": st.get("phase"), "reasons": reasons, "log": lines})
        self.m["cache_pruner"] = rows  # unset if the pods cannot be listed

    # -- Nodes: conditions and k3s/kubelet restarts --------------------------
    def c_nodes(self):
        c = self.cfg["nodes"]
        starts = self.st.data["node_starts"]
        for e in self.k.items("/api/v1/events?fieldSelector=involvedObject.kind%3DNode,reason%3DStarting"):
            if (e.get("source") or {}).get("component") != "kubelet" and e.get("reportingComponent") != "kubelet":
                continue  # kube-proxy says Starting too
            node = e["involvedObject"]["name"]
            t = e.get("eventTime") or e.get("lastTimestamp") or e.get("firstTimestamp") or e["metadata"].get("creationTimestamp")
            if t:
                minute = t[:16]  # kubelet and kube-proxy both say Starting: one restart per minute
                if minute not in starts.setdefault(node, []):
                    starts[node].append(minute)
        win = dt.timedelta(hours=c["restart_window_hours"])
        for n in self.k.items("/api/v1/nodes"):
            name = n["metadata"]["name"]
            lst = sorted(m for m in starts.get(name, []) if self.now - ts(m + ":00Z") <= win)
            # A node that left and joined again under its old name (the AWS spot machine) has a new
            # Node object: a start from before it was created was a join, not a restart of this one.
            # The kubelet says Starting just before it registers, hence the margin.
            created = n["metadata"].get("creationTimestamp")
            if created:
                lst = [m for m in lst if ts(m + ":00Z") >= ts(created) - dt.timedelta(minutes=5)]
            starts[name] = lst
            k3s = self.m.setdefault("k3s", {})
            k3s[name] = {"starts_24h": len([m for m in lst if self.now - ts(m + ":00Z") <= dt.timedelta(hours=24)]),
                         "last_start_at": lst[-1] + ":00Z" if lst else None, "conditions_bad": []}
            if len(lst) >= c["restarts_threshold"]:
                self.add(Finding("node-restart/%s" % name,
                                 "k3s on %s restarted %d times in %dh" % (name, len(lst), c["restart_window_hours"]),
                                 self.cfg["github"]["cluster_repo"],
                                 ["Kubelet `Starting` events for node `%s` (one per k3s start) in the last %d h: %d (threshold %d):"
                                  % (name, c["restart_window_hours"], len(lst), c["restarts_threshold"]),
                                  ", ".join(m + "Z" for m in lst[-10:]),
                                  "Events expire, so the count is kept in observer state too. The host journal is "
                                  "not visible from a pod: why it restarted must be read on the host (`journalctl -u k3s`)."],
                                 "Node `%s` has fewer than %d k3s starts in %d h." % (name, c["restarts_threshold"], c["restart_window_hours"])))
            for cond in n.get("status", {}).get("conditions", []) or []:
                bad = (cond["type"] == "Ready" and cond["status"] != "True") or \
                      (cond["type"] in ("MemoryPressure", "DiskPressure", "PIDPressure", "NetworkUnavailable") and cond["status"] == "True")
                if bad:
                    k3s[name]["conditions_bad"].append("%s=%s" % (cond["type"], cond["status"]))
                    self.add(Finding("node-condition/%s/%s" % (name, cond["type"]),
                                     "Node %s: %s=%s" % (name, cond["type"], cond["status"]),
                                     self.cfg["github"]["cluster_repo"],
                                     ["Node `%s` condition `%s`=%s since %s, reason %s: %s"
                                      % (name, cond["type"], cond["status"], cond.get("lastTransitionTime"),
                                         cond.get("reason"), short(cond.get("message", ""), 300))],
                                     "Node `%s` condition `%s` is healthy." % (name, cond["type"])))
        for k in list(starts):
            if not starts[k]:
                del starts[k]


# The report is public and the pruner's log holds file paths: only lines that
# match one of these whole are copied. No shape can hold a "/".
_VOL = r"[a-z0-9][a-z0-9-]{0,62}"
PRUNER_RE = re.compile(
    r"%(v)s: (?:[0-9]{1,15} KiB used, cap [0-9]{1,6} GiB, max age [0-9]{1,4} d"
    r"|[0-9]{1,15} KiB after (?:age|cap) prune"
    r"|remains over cap \([0-9]{1,15} KiB\)(?:, stopped because volume became busy|, locked slots skipped)?"
    r"|in use by (?:[a-z0-9.-]{1,253} )+, (?:skipped|stopped)"
    r"|not mounted, skipped"
    r"|in use, stopped|slots-locked|cannot list pods, nothing deleted)"
    r"|total (?:delete failures|unmet caps): [0-9]{1,9}" % {"v": _VOL})
# This one carries a slot path: only the volume and a count are reported.
PRUNER_LOCKED_RE = re.compile(r"(%s): (/.*) locked by a run, skipped" % _VOL)
PRUNER_LINES = 40  # per node
# A volume's size: the "used", "after age prune" and "after cap prune" lines.
PRUNER_SIZE_RE = re.compile(r"(%s): ([0-9]{1,15}) KiB (?:used, cap [0-9]{1,6} GiB, max age [0-9]{1,4} d"
                            r"|after (?:age|cap) prune)" % _VOL)


def log_cut_off(log):
    """The read hit limitBytes, so the log's end is missing."""
    return len(log.encode("utf-8", "replace")) >= RUN_LOG_BYTES


def pruner_lines(log):
    """The pruner's per-volume summary lines, rebuilt without file paths."""
    out, locked = [], {}
    for line in log.split("\n"):
        if PRUNER_RE.fullmatch(line):
            out.append(line.replace(" , ", ", "))
            continue
        m = PRUNER_LOCKED_RE.fullmatch(line)
        if m:  # the age and the cap pass both name a slot: count it once
            locked.setdefault(m[1], set()).add(m[2])
    out += ["%s: %d slots locked by a run, skipped" % (v, len(p)) for v, p in locked.items()]
    out = [short(redact(line), 200) for line in out]
    if len(out) > PRUNER_LINES:  # the totals are at the end
        out = ["(earlier lines not shown)"] + out[-PRUNER_LINES:]
    if log_cut_off(log):
        out.append("(log cut off: its end is not shown)")
    return out


COLLECTORS = ["pac-queue", "pac-admission", "pac-pending", "node-cpu", "quota", "pac-red", "pods", "flux", "pvc", "disk", "var", "cache", "cache-pruner", "nodes"]
# fingerprint prefix -> the collector that emits it (a clear streak only
# advances when that collector ran cleanly)
FP_COLLECTOR = {"pac-push-red": "pac-red", "pod-stuck": "pods", "oom": "pods", "restarts": "pods",
                "node-restart": "nodes", "node-condition": "nodes"}


def collector_of(fp):
    c = fp.split("/", 1)[0]
    return FP_COLLECTOR.get(c, c)


def _age(d):
    m = int(d.total_seconds() // 60)
    return "%dm" % m if m < 120 else "%dh" % (m // 60) if m < 2880 else "%dd" % (m // 1440)


def _container_limit(pod, cname):
    sp = pod.get("spec", {})
    for x in (sp.get("containers") or []) + (sp.get("initContainers") or []):
        if x["name"] == cname:
            return ((x.get("resources") or {}).get("limits") or {}).get("memory")
    return None


# ------------------------------------------------- successful-run comments

RUN_MARKER = "<!-- cluster-observer run-log: %s -->"
# The log is written partly by pull request code. Only whole lines of these
# shapes are used, and the comment is rebuilt from their numbers. They search
# the log in place: splitting it would cost an object per line.
DISK_RE = re.compile(r"^==> disk I/O at end: rbytes=([0-9]{1,12}) MB wbytes=([0-9]{1,12}) MB$", re.M)
SLOT_RE = re.compile(r"^(?:target slot [0-9]|all target slots busy; building in a private target directory)$", re.M)
KEPT_RE = re.compile(r"^([0-9]{1,9}) of ([0-9]{1,9}) paths are unchanged since this target directory's last build$", re.M)
# The phase name is the one piece of log text that is copied: short, and without
# the characters of mentions, links or a closing code fence.
WRITTEN_RE = re.compile(r"^(?:==> )?written by ([A-Za-z0-9 _.+()-]{1,40}): ([0-9]{1,12}) MB$", re.M)
WRITTEN_MAX = 20  # phases
# Per request. The slot and unchanged-paths lines come early in the log and the
# disk line at its end; the decoded text can take four bytes per character.
RUN_LOG_BYTES = 2 * 2**20


def run_log_lines(head, tail):
    """The reported lines. The slot line is printed before any pull request
    code runs, so the first match counts. The unchanged-paths line comes from
    a script in the pull request's own checkout: its number is no more
    trustworthy than the rest of the log. Disk I/O is printed last, so the last
    match counts. There is one written-by line per phase, the last one; head
    and tail are both searched, so a long log can lose those in between."""
    written, more = {}, False
    for text in (head, tail):
        for m in WRITTEN_RE.finditer(text):
            if m[1] in written or len(written) < WRITTEN_MAX:
                written[m[1]] = int(m[2])
            else:
                more = True
    disk = collections.deque(DISK_RE.finditer(tail), maxlen=1)
    slot, kept = SLOT_RE.search(head), KEPT_RE.search(head)
    return ["==> disk I/O at end: rbytes=%d MB wbytes=%d MB" % tuple(map(int, disk[0].groups()))
            if disk else "(no disk I/O line in the log)",
            slot.group() if slot else "(no target slot line in the log)",
            "%d of %d paths are unchanged since this target directory's last build" % tuple(map(int, kept.groups()))
            if kept else "(no unchanged-paths line in the log)",
            *(["written by %s: %d MB" % x for x in written.items()] or ["(no written-by line in the log)"]),
            *(["(more written-by phases not shown)"] if more else [])]


def _run_log(kube, ns, prun, task, step):
    """(start, end) of the step's log; None when the run skipped the task."""
    for ref in prun["status"].get("childReferences", []) or []:
        if ref.get("kind") == "TaskRun" and ref.get("pipelineTaskName") == task:
            tr = kube.get("/apis/tekton.dev/v1/namespaces/%s/taskruns/%s" % (ns, ref["name"]))
            url = "/api/v1/namespaces/%s/pods/%s/log?container=step-%s&limitBytes=%d" % (
                ns, tr["status"]["podName"], step, RUN_LOG_BYTES)
            return kube.get(url, raw=True), kube.get(url + "&tailLines=200", raw=True)
    return None


def run_comments(gh, cfg, kube, state, now, dry, log):
    """One comment per pull request with the lines of its newest successful run
    of the configured pipeline, posted with the observer's own token: the
    PipelineRun, which runs pull request code, gets none."""
    c = cfg.get("run_comment")
    if not c:
        return
    ns, repo, marker = c["namespace"], c["repo"], RUN_MARKER % c["pipeline"]
    org, name = repo.split("/")
    newest = {}  # PR number -> (completionTime, PipelineRun)
    for p in kube.items("/apis/tekton.dev/v1/namespaces/%s/pipelineruns" % ns):
        lab, st = p["metadata"].get("labels", {}) or {}, p.get("status", {}) or {}
        want = {"url-org": org, "url-repository": name, "original-prname": c["pipeline"]}
        pr = lab.get("pipelinesascode.tekton.dev/pull-request", "")
        done = st.get("completionTime")
        if (not all(lab.get("pipelinesascode.tekton.dev/" + k) == v for k, v in want.items())
                or not pr.isdigit() or not done
                or not any(x.get("type") == "Succeeded" and x.get("status") == "True" for x in st.get("conditions", []))):
            continue
        if pr not in newest or done > newest[pr][0]:
            newest[pr] = (done, p)
    reported = state.data.setdefault("run_comments", {})  # PR number -> completionTime
    for k in [k for k, v in reported.items() if (now - ts(v)).days > 30]:
        del reported[k]
    me = None
    for pr, (done, p) in sorted(newest.items()):
        if done <= reported.get(pr, ""):
            continue
        run = p["metadata"]["name"]
        try:
            logs = _run_log(kube, ns, p, c["task"], c["step"])
            if logs:
                sha = p["metadata"]["labels"].get("pipelinesascode.tekton.dev/sha", "")
                body = "\n".join([marker, "**%s** succeeded: run `%s`, head `%s`." % (
                    c["pipeline"], run, sha if re.fullmatch(r"[0-9a-f]{40}", sha) else "unknown"),
                    "", "```text"] + run_log_lines(*logs) + ["```"])
                if dry:
                    log("run comment: would comment on %s#%s for %s (dry run)" % (repo, pr, run))
                    continue
                me = me or gh.login()
                old = next((x for x in gh.comments(repo, int(pr))
                            if (x.get("user") or {}).get("login") == me and (x.get("body") or "").startswith(marker)), None)
                if not old:
                    gh.comment(repo, int(pr), body)
                elif old["body"] != body:
                    gh.edit_comment(repo, old["id"], body)
                log("run comment: %s#%s reports %s" % (repo, pr, run))
            if not dry:
                reported[pr] = done
        except Exception as e:  # not marked: the next run retries
            log("run comment: %s#%s %s: %s: %s" % (repo, pr, run, type(e).__name__, short(e, 200)))


# ---------------------------------------------------------------- GitHub

class GitHub:
    API = "https://api.github.com"

    def __init__(self, token):
        self.token = token

    def call(self, method, path, body=None):
        url = path if path.startswith("http") else self.API + path
        req = urllib.request.Request(url, data=json.dumps(body).encode() if body is not None else None, method=method)
        req.add_header("Accept", "application/vnd.github+json")
        req.add_header("X-GitHub-Api-Version", "2022-11-28")
        req.add_header("User-Agent", "cluster-observer")
        if self.token:
            req.add_header("Authorization", "Bearer " + self.token)
        with urllib.request.urlopen(req, timeout=30) as r:
            link = r.headers.get("Link", "")
            data = r.read()
        return (json.loads(data) if data else None), link

    def issues(self, repo, label, since):
        """Issues (open, and closed since `since`) carrying `label`."""
        out = []
        url = "/repos/%s/issues?state=all&per_page=100&labels=%s&since=%s" % (repo, urllib.parse.quote(label), iso(since))
        while url:
            data, link = self.call("GET", url)
            out += [i for i in data if "pull_request" not in i]
            m = re.search(r'<([^>]+)>; rel="next"', link)
            url = m.group(1) if m else None
        return out

    def create(self, repo, title, body, labels):
        return self.call("POST", "/repos/%s/issues" % repo, {"title": title, "body": body, "labels": labels})[0]

    def edit(self, repo, num, **fields):
        return self.call("PATCH", "/repos/%s/issues/%d" % (repo, num), fields)[0]

    def comment(self, repo, num, body):
        return self.call("POST", "/repos/%s/issues/%d/comments" % (repo, num), {"body": body})[0]

    def login(self):
        return self.call("GET", "/user")[0]["login"]

    def comments(self, repo, num):
        """The comments, one page in memory at a time."""
        url = "/repos/%s/issues/%d/comments?per_page=100" % (repo, num)
        while url:
            data, link = self.call("GET", url)
            yield from data
            m = re.search(r'<([^>]+)>; rel="next"', link)
            url = m.group(1) if m else None

    def edit_comment(self, repo, cid, body):
        self.call("PATCH", "/repos/%s/issues/comments/%d" % (repo, cid), {"body": body})

    def ensure_label(self, repo, name, color, desc):
        try:
            self.call("POST", "/repos/%s/labels" % repo, {"name": name, "color": color, "description": desc})
        except urllib.error.HTTPError as e:
            if e.code != 422:  # 422: exists already
                raise

    # -- reports/ pull request (Git data API: no clone, one commit) -------
    def get(self, path):
        return self.call("GET", path)[0]

    def list_dir(self, repo, path, ref):
        try:
            return [x["name"] for x in self.get("/repos/%s/contents/%s?ref=%s" % (repo, path, ref)) or [] if x.get("type") == "file"]
        except urllib.error.HTTPError as e:
            if e.code == 404:
                return []
            raise

    def commit_files(self, repo, base, files, message):
        """One commit on top of `base` (branch name) writing `files` (path ->
        text, None = delete). Returns (commit sha, changed?)."""
        head = self.get("/repos/%s/git/ref/heads/%s" % (repo, base))["object"]["sha"]
        tree = self.get("/repos/%s/git/commits/%s" % (repo, head))["tree"]["sha"]
        entries = [{"path": p, "mode": "100644", "type": "blob", "content": c} if c is not None else
                   {"path": p, "mode": "100644", "type": "blob", "sha": None} for p, c in sorted(files.items())]
        new_tree = self.call("POST", "/repos/%s/git/trees" % repo, {"base_tree": tree, "tree": entries})[0]["sha"]
        if new_tree == tree:
            return head, False
        sha = self.call("POST", "/repos/%s/git/commits" % repo, {"message": message, "tree": new_tree, "parents": [head]})[0]["sha"]
        return sha, True

    def force_branch(self, repo, branch, sha):
        try:
            self.call("PATCH", "/repos/%s/git/refs/heads/%s" % (repo, branch), {"sha": sha, "force": True})
        except urllib.error.HTTPError as e:
            if e.code not in (404, 422):  # the branch was deleted after the last merge
                raise
            self.call("POST", "/repos/%s/git/refs" % repo, {"ref": "refs/heads/" + branch, "sha": sha})

    def open_pr(self, repo, branch):
        owner = repo.split("/")[0]
        prs = self.get("/repos/%s/pulls?state=open&head=%s:%s" % (repo, owner, urllib.parse.quote(branch)))
        return prs[0] if prs else None

    def check_state(self, repo, sha, name, app_id):
        """success / failure / pending for the named check run of `app_id`."""
        runs = [r for r in self.get("/repos/%s/commits/%s/check-runs?check_name=%s" % (repo, sha, urllib.parse.quote(name)))
                .get("check_runs", []) if (r.get("app") or {}).get("id") == app_id]
        if not runs:
            return "pending"
        r = max(runs, key=lambda r: r.get("started_at") or "")
        if r.get("status") != "completed":
            return "pending"
        return "success" if r.get("conclusion") == "success" else "failure"

    def pr_patches(self, repo, num):
        return {f["filename"]: f.get("patch") for f in self.get("/repos/%s/pulls/%d/files?per_page=100" % (repo, num))}

    def read_file(self, repo, path, ref):
        d = self.get("/repos/%s/contents/%s?ref=%s" % (repo, path, urllib.parse.quote(ref)))
        return base64.b64decode(d["content"]).decode("utf-8")

    def pr_files(self, repo, num):
        return [f["filename"] for f in self.get("/repos/%s/pulls/%d/files?per_page=100" % (repo, num))]


LABEL_META = {
    "cluster-observer": ("0e8a16", "Filed by cluster-observer from a cluster signal; it closes the issue when the signal clears"),
    "stage/010-actionable": ("c5def5", "hive-lite: ready to be worked"),
    "hive-lite/actionable": ("c5def5", "hive-lite: ready to be worked"),
}


# Which findings get an issue first when max_new_issues_per_run is reached:
# broken checks and stuck workloads before capacity, capacity before trends.
PRIORITY = ["pac-red", "pac-push-red", "node-condition", "flux", "pod-stuck", "oom", "restarts",
            "quota", "pac-queue", "pac-admission", "pac-pending", "disk", "var", "cache", "pvc", "node-restart", "node-cpu"]


def priority(fp):
    c = fp.split("/", 1)[0]
    return PRIORITY.index(c) if c in PRIORITY else len(PRIORITY)


def evidence_digest(f):
    return hashlib.sha256(json.dumps([f.title] + f.evidence).encode()).hexdigest()[:12]


def render_body(f, first_seen, now, previous=None):
    sec = SECTIONS.get(f.fp.split("/", 1)[0], "findings")
    lines = [
        "**Signal:** `%s`" % f.fp, "",
        "**Read first:** the cluster report [`reports/latest.md`, section \"%s\"](%s#%s) in tuna-os/cluster has "
        "this signal's current numbers in context (`reports/latest.json`: the same data; `reports/daily/`: one per day)."
        % (SECTION_TITLES[sec], REPORT_URL, sec), "",
        "_Filed by cluster-observer (a read-only CronJob in the `cluster-observer` namespace of the tuna-os k3s cluster; "
        "code and thresholds in [tuna-os/cluster `infrastructure/cluster-observer/`](https://github.com/tuna-os/cluster/tree/main/infrastructure/cluster-observer))._",
        "",
        "First seen: %s · Evidence as of: %s" % (first_seen, iso(now)), "",
        "## Evidence", "",
    ] + f.evidence + [
        "", "## Done when", "", f.done_when, "",
        "cluster-observer re-checks every 30 minutes and closes this issue itself once the signal has been clear "
        "for two runs. Fix the cause in git (a pull request to this repository%s); "
        "if a threshold is wrong, change it in `infrastructure/cluster-observer/config.json` of tuna-os/cluster instead."
        % ("" if "tuna-os/cluster" in f.repo else ", or to tuna-os/cluster for cluster-side limits"),
    ]
    if previous:
        lines += ["", "Previously reported in #%d (closed %s): the signal came back." % previous]
    lines += ["", MARKER % f.fp]
    return "\n".join(lines)


def _close(gh, state, repo, i, fp, msg, reason, actions, dry):
    """Comment on and close the issue of `fp`, and forget its state."""
    actions.append(("close", repo, "#%d %s" % (i["number"], i["title"])))
    if not dry:
        gh.comment(repo, i["number"], msg)
        gh.edit(repo, i["number"], state="closed", state_reason=reason)
        for k in ("clear", "first_seen", "digest"):
            state.data.get(k, {}).pop(fp, None)


def reconcile(gh, findings, state, ok_collectors, cfg, now, dry, links=None, covered=None):
    """One open issue per fingerprint: create, refresh, or close after the
    signal has been clear for close_after_clear_runs runs. `links` collects
    fingerprint -> (repo, issue number) for the report. `covered` maps a
    fingerprint that still fires to the finding that covers it: its open issue
    is closed as a duplicate once that finding has an issue, never as clear."""
    links = {} if links is None else links
    covered = covered or {}
    g = cfg["github"]
    label = "cluster-observer"
    labels = [label] + g["labels"]
    by_fp = {f.fp: f for f in findings}
    repos = sorted({g["cluster_repo"]} | {f.repo for f in findings} | set(state.data.get("repos", [])))
    actions = []
    open_issues, last_closed, unreadable = {}, {}, set()
    for repo in repos:
        try:
            for i in gh.issues(repo, label, now - dt.timedelta(days=7)):
                m = MARKER_RE.search(i.get("body") or "")
                if not m:
                    continue
                if i["state"] == "open":
                    open_issues[m.group(1)] = (repo, i)
                elif i.get("closed_at"):
                    prev = last_closed.get(m.group(1))
                    if not prev or prev[1]["closed_at"] < i["closed_at"]:
                        last_closed[m.group(1)] = (repo, i)
        except (urllib.error.HTTPError, urllib.error.URLError) as e:
            unreadable.add(repo)  # never create or close blind: that is how duplicates happen
            actions.append(("error", repo, "list issues: %s; no writes to this repo this run" % getattr(e, "code", e)))
    state.data["repos"] = sorted({r for r, _ in open_issues.values()} | {f.repo for f in findings} | {g["cluster_repo"]})
    created = 0
    if not dry:
        for repo in sorted({f.repo for f in findings if f.fp not in open_issues} - unreadable):
            for name in labels:
                color, desc = LABEL_META.get(name, ("ededed", ""))
                try:
                    gh.ensure_label(repo, name, color, desc)
                except urllib.error.HTTPError as e:
                    actions.append(("error", repo, "label %s: HTTP %s" % (name, e.code)))
    for fp, f in sorted(by_fp.items(), key=lambda kv: (priority(kv[0]), kv[0])):
        first = state.data["first_seen"].setdefault(fp, iso(now))
        state.data["clear"].pop(fp, None)
        if f.repo in unreadable:
            actions.append(("skipped", f.repo, f.title + " (issues unreadable)"))
            continue
        if fp in open_issues:
            repo, i = open_issues[fp]
            links[fp] = (repo, i["number"])
            digest = evidence_digest(f)
            if state.data.setdefault("digest", {}).get(fp) == digest:
                actions.append(("unchanged", repo, "#%d %s" % (i["number"], f.title)))
                continue
            body = render_body(f, first, now)
            actions.append(("update", repo, "#%d %s" % (i["number"], f.title), body))
            if not dry:
                gh.edit(repo, i["number"], body=body)
                state.data["digest"][fp] = digest
            continue
        if created >= g["max_new_issues_per_run"]:
            actions.append(("deferred", f.repo, f.title + " (max_new_issues_per_run reached)"))
            continue
        prev = last_closed.get(fp)
        body = render_body(f, first, now, (prev[1]["number"], prev[1]["closed_at"]) if prev and prev[0] == f.repo else None)
        actions.append(("create", f.repo, f.title, body))
        created += 1
        if not dry:
            res = gh.create(f.repo, f.title, body, labels)
            if res and res.get("number"):
                links[fp] = (f.repo, res["number"])
            state.data.setdefault("digest", {})[fp] = evidence_digest(f)
    for fp, (repo, i) in sorted(open_issues.items()):
        if fp in by_fp:
            continue
        if fp in covered:
            state.data["clear"].pop(fp, None)  # still firing: any clear streak ends
            by = covered[fp]
            if by not in links:
                actions.append(("hold", repo, "#%d: covered by `%s`, which has no issue yet" % (i["number"], by)))
                continue
            msg = ("cluster-observer: `%s` is covered by `%s` (#%d): same filesystem, still over the threshold "
                   "(as of %s). The signal has not cleared; closing this issue as a duplicate."
                   % (fp, by, links[by][1], iso(now)))
            _close(gh, state, repo, i, fp, msg, "not_planned", actions, dry)
            continue
        if collector_of(fp) not in ok_collectors:
            actions.append(("hold", repo, "#%d: collector did not run cleanly, clear streak not advanced" % i["number"]))
            continue
        streak = state.data["clear"].get(fp, 0) + 1
        state.data["clear"][fp] = streak
        if streak < g["close_after_clear_runs"]:
            actions.append(("clearing", repo, "#%d clear %d/%d" % (i["number"], streak, g["close_after_clear_runs"])))
            continue
        msg = ("cluster-observer: the signal `%s` has been clear for %d consecutive runs (as of %s). Closing. "
               "If it comes back, a new issue will link here." % (fp, streak, iso(now)))
        _close(gh, state, repo, i, fp, msg, "completed", actions, dry)
    # forget clear streaks / first_seen for fingerprints with no open issue and no finding
    for k in ("clear", "first_seen", "digest"):
        for fp in list(state.data.get(k, {})):
            if fp not in by_fp and fp not in open_issues:
                state.data[k].pop(fp, None)
    return actions


# ----------------------------------------------------------------- report

REPORT_URL = "https://github.com/tuna-os/cluster/blob/main/reports/latest.md"
SECTION_TITLES = {
    "findings": "Open findings", "pac-queue": "PaC queue", "pac-admission": "PaC admission", "pac-runs": "PaC runs",
    "pending-pods": "Pending pods", "nodes": "Nodes", "quota": "Quota", "pvcs": "PVCs", "pods": "Pods",
    "flux": "Flux", "k3s-restarts": "k3s restarts", "host": "Host", "cache-pruner": "PaC cache pruner", "ci-cost": "CI cost",
}
# fingerprint prefix -> report section (the anchor an issue links to)
SECTIONS = {"pac-queue": "pac-queue", "pac-admission": "pac-admission", "pac-pending": "pending-pods", "node-cpu": "nodes", "quota": "quota",
            "pac-red": "pac-runs", "pac-push-red": "pac-runs", "pod-stuck": "pods", "oom": "pods", "restarts": "pods",
            "flux": "flux", "pvc": "pvcs", "disk": "nodes", "var": "host", "cache": "cache-pruner", "node-restart": "k3s-restarts", "node-condition": "nodes"}
SYSTEM_NAMESPACES = {"default", "kube-system", "kube-public", "kube-node-lease"}


def load_host(path, now, stale_minutes):
    """Host-side data (headroom, CI cost) from the ConfigMap the karnataka
    timer writes (host/report-host.py). Missing or unreadable: None."""
    try:
        with open(path) as f:
            h = json.load(f)
    except (OSError, ValueError):
        return None
    t = ts(h.get("generated_at"))
    h["stale"] = not t or now - t > dt.timedelta(minutes=stale_minutes)
    return h


def scrub(obj, private):
    """Last line of defence before anything leaves the cluster: redact
    secrets and e-mail addresses in every string, and blank any non-public
    namespace name that slipped into a value or key. A dot separates names
    (service.namespace.svc.cluster.local); a hyphen is part of one."""
    pat = re.compile(r"(?<![\w-])(%s)(?![\w-])" % "|".join(
        re.escape(n) for n in sorted(private, key=len, reverse=True))) if private else None

    def s(x):
        x = redact(x)
        return pat.sub("[private]", x) if pat else x

    if isinstance(obj, dict):
        return {s(k) if isinstance(k, str) else k: scrub(v, private) for k, v in obj.items()}
    if isinstance(obj, list):
        return [scrub(v, private) for v in obj]
    return s(obj) if isinstance(obj, str) else obj


def build_report(obs, findings, links, host, private, now):
    """The report as data: public namespaces only, scrubbed."""
    fl = []
    for f in sorted(findings, key=lambda f: (priority(f.fp), f.fp)):
        if not obs.public(f.namespace):
            continue
        sec = SECTIONS.get(f.fp.split("/", 1)[0], "findings")
        repo, num = links.get(f.fp, (f.repo, None))
        fl.append({"fp": f.fp, "title": f.title, "repo": repo, "section": sec,
                   "issue": "https://github.com/%s/issues/%d" % (repo, num) if num else None})
    m = obs.m
    r = {
        "schema": 1,
        "generated_at": iso(now),
        "collectors": {"ok": sorted(obs.ok), "failed": dict(sorted(obs.errors.items()))},
        "notes": list(obs.notes),
        "findings": fl,
        "pac_queue": m.get("pac_queue"),
        "pac_admission": m.get("pac_admission"),
        "pac_runs_24h": m.get("pac_runs_24h"),
        "pending": m.get("pending"),
        "nodes": m.get("nodes"),
        "quota": m.get("quota"),
        "pvc": sorted(m.get("pvc") or [], key=lambda p: (-p["used_pct"], p["namespace"], p["name"])) if "pvc" in m else None,
        "pods": m.get("pods"),
        "flux": m.get("flux"),
        "k3s": m.get("k3s"),
        "cache_pruner": m.get("cache_pruner"),
        "host": None,
    }
    if host:
        r["host"] = {"generated_at": host.get("generated_at"), "stale": host.get("stale"),
                     "headroom": host.get("headroom"), "ci_cost": host.get("ci_cost")}
    return scrub(r, private)


def _n(v, d=1):
    if v is None:
        return "-"
    return ("%%.%df" % d) % v if isinstance(v, float) else str(v)


def _pct(v):
    return "-" if v is None else "%s%%" % v


def _qty_h(res, v):
    """Quota amounts as people read them: memory and storage in GiB."""
    if any(x in res for x in ("memory", "storage")) and re.fullmatch(r"[\d.]+[a-zA-Z]*", str(v)):
        return "%.1f GiB" % (qty(v) / 2**30)
    return str(v)


def _table(head, rows):
    out = ["| " + " | ".join(head) + " |", "|" + "---|" * len(head)]
    out += ["| " + " | ".join(str(c).replace("|", "/").replace("\n", " ") for c in row) + " |" for row in rows]
    return out


def render_report_md(r, cfg):
    sec = lambda key: ["", "## " + SECTION_TITLES[key], ""]
    L = ["# Cluster report", "",
         "Generated %s by [cluster-observer](https://github.com/tuna-os/cluster/tree/main/infrastructure/cluster-observer). "
         "Read this first when diagnosing the cluster: current findings, then the numbers behind them. "
         "Same data: [`latest.json`](latest.json). One per day: [`daily/`](daily/). "
         "Scope: tuna-os infrastructure namespaces only." % r["generated_at"]]
    if r["collectors"]["failed"]:
        L += ["", "Collectors that failed this run (their sections may be missing): " +
              ", ".join("`%s` (%s)" % (k, short(v, 80)) for k, v in r["collectors"]["failed"].items())]
    L += sec("findings")
    if r["findings"]:
        L += _table(["finding", "issue", "section"],
                    [[f["title"], "[%s#%s](%s)" % (f["repo"], f["issue"].rsplit("/", 1)[1], f["issue"]) if f["issue"] else "not filed yet",
                      "[%s](#%s)" % (SECTION_TITLES[f["section"]], f["section"])] for f in r["findings"]])
    else:
        L.append("None.")

    L += sec("pac-queue")
    L.append("TaskRun queue time: creation to first step, minutes. TaskRuns still waiting count with their wait so far.")
    for ns, q in sorted((r["pac_queue"] or {}).items()):
        L += ["", "`%s`: %d waiting now%s." % (ns, q["waiting_now"],
                                                "; history since %s" % q["history_from_at"] if q.get("history_from_at") else "")]
        L += [""] + _table(["window", "n", "p50", "p90", "max"],
                           [[w, q[k]["n"], _n(q[k]["p50"]), _n(q[k]["p90"]), _n(q[k]["max"])]
                            for w, k in (("last 1 h", "last_1h"), ("last 24 h", "last_24h"))])
    if r["pac_queue"] is None:
        L.append("Not collected this run.")

    L += sec("pac-admission")
    L.append("PipelineRun admission wait: creation to start, minutes. Pending runs count with their age so far; "
             "runs that finished without starting are left out.")
    for ns, a in sorted((r["pac_admission"] or {}).items()):
        L += ["", "`%s`%s:" % (ns, "; history since %s" % a["history_from_at"] if a.get("history_from_at") else "")]
        L += [""] + _table(["repo", "pending now", "1 h n", "1 h p50/p90/max", "24 h n", "24 h p50/p90/max"],
                           [[repo, e["pending_now"]] + [x for q in (e["last_1h"], e["last_24h"]) for x in
                             (q["n"], "/".join(_n(q[k]) for k in ("p50", "p90", "max")) if q["n"] else "-")]
                            for repo, e in a["by_repo"].items()])
    if r["pac_admission"] is None:
        L.append("Not collected this run.")

    L += sec("pac-runs")
    runs = r["pac_runs_24h"]
    if runs:
        L.append("Completed PaC PipelineRuns, last 24 h, with queue time per repo. Rates are of non-cancelled runs.")
        qrep = {}
        for q in (r["pac_queue"] or {}).values():
            qrep.update(q.get("by_repo_24h") or {})
        L += [""] + _table(["repo", "runs", "ok %", "failed %", "timeout %", "cancelled", "queue p50/p90 min"],
                           [[repo, e["runs"], _n(e["ok_pct"]), _n(e["failed_pct"]), _n(e["timeout_pct"]), e["cancelled"],
                             "%s/%s" % (_n(qrep[repo]["p50"]), _n(qrep[repo]["p90"])) if repo in qrep else "-"]
                            for repo, e in runs.items()])
    else:
        L.append("No completed runs recorded." if runs == {} else "Not collected this run.")

    L += sec("pending-pods")
    pend = r["pending"]
    if pend:
        L += _table(["namespace", "reason", "pods", "oldest min"],
                    [[ns, why, e["pods"], e["oldest_min"]] for ns, d in sorted(pend.items()) for why, e in sorted(d.items())])
    else:
        L.append("None." if pend == {} else "Not collected this run.")

    L += sec("nodes")
    nodes = r["nodes"]
    if nodes:
        L += _table(["node", "CPU alloc", "CPU req", "CPU used now", "CPU used mean", "mem alloc GiB", "mem req", "mem used"],
                    [[n, _n(d["cpu_alloc_cores"]), "%s (%s)" % (_n(d["cpu_requested_cores"]), _pct(d["cpu_requested_pct"])),
                      _pct(d["cpu_used_pct"]), "%s (%d min)" % (_pct(d["cpu_used_mean_pct"]), d["cpu_used_window_min"]),
                      _n(d["mem_alloc_gib"]), "%s (%s)" % (_n(d["mem_requested_gib"]), _pct(d["mem_requested_pct"])),
                      "%s (%s)" % (_n(d["mem_used_gib"]), _pct(d["mem_used_pct"]))] for n, d in sorted(nodes.items())])
        if any(d["cpu_used_pct"] is None for d in nodes.values()):
            L += ["", "`-`: the metrics API had no sample (usual for a few minutes after a k3s restart)."]
        L += ["", "CPU requests by namespace (cores): " + "; ".join(
            "%s: %s" % (n, ", ".join("`%s` %s" % kv for kv in d["cpu_requests_by_namespace"].items())) for n, d in sorted(nodes.items()))]
    else:
        L.append("Not collected this run.")

    L += sec("quota")
    if r["quota"]:
        L.append("requests.cpu, requests.memory and pods, plus any resource at 80% or more; all of them are in `latest.json`.")
        L += [""] + _table(["quota", "resource", "used", "hard", "%"],
                           [["%s/%s" % (q["namespace"], q["name"]), res, _qty_h(res, v["used"]), _qty_h(res, v["hard"]), _n(v["pct"])]
                            for q in r["quota"] for res, v in q["resources"].items()
                            if res in ("requests.cpu", "requests.memory", "pods") or (v["pct"] or 0) >= 80])
    else:
        L.append("No ResourceQuota in scope." if r["quota"] == [] else "Not collected this run.")

    L += sec("pvcs")
    if r["pvc"]:
        L.append("Highest use first; top 15 of %d." % len(r["pvc"]) if len(r["pvc"]) > 15 else "Highest use first.")
        L += [""] + _table(["PVC", "node", "used GiB", "size GiB", "%", "inodes %"],
                           [["%s/%s" % (p["namespace"], p["name"]), p["node"], _n(p["used_gib"]), _n(p["capacity_gib"]),
                             p["used_pct"], p["inodes_pct"]] for p in r["pvc"][:15]])
    else:
        L.append("No PVC stats." if r["pvc"] == [] else "Not collected this run.")

    L += sec("pods")
    if r["pods"]:
        L.append("Containers waiting in a bad state now, OOMKilled in the last 24 h, or restarted in the last hour.")
        L += [""] + _table(["namespace", "workload", "container", "pods", "waiting", "restarts 1 h", "restarts total", "last OOMKill"],
                           [[p["namespace"], p["workload"], p["container"], p["pods"], ", ".join(p["waiting"]) or "-",
                             p["restarts_1h"], p["restarts_total"], p["oom_last_at"] or "-"] for p in r["pods"][:20]])
    else:
        L.append("None." if r["pods"] == [] else "Not collected this run.")

    L += sec("flux")
    fx = r["flux"]
    if fx:
        L.append("%d Ready, %d not Ready, %d suspended (private-repository objects not counted)." % (fx["ready"], fx["not_ready"], fx["suspended"]))
        if fx["not_ready_objects"]:
            L += [""] + _table(["object", "reason", "not Ready for (min)"],
                               [["%s %s/%s" % (o["kind"], o["namespace"], o["name"]), o["reason"], o["minutes"]] for o in fx["not_ready_objects"]])
    else:
        L.append("Not collected this run.")

    L += sec("k3s-restarts")
    if r["k3s"]:
        L.append("k3s starts per node (kubelet `Starting` events, kept in observer state). Why it restarted is in the host journal.")
        L += [""] + _table(["node", "starts 24 h", "last start", "bad conditions"],
                           [[n, d["starts_24h"], d["last_start_at"] or "-", ", ".join(d["conditions_bad"]) or "-"] for n, d in sorted(r["k3s"].items())])
    else:
        L.append("Not collected this run.")

    host = r["host"] or {}
    L += sec("host")
    hr = host.get("headroom")
    if hr:
        L.append("karnataka, from `headroom.log` at %s%s." % (hr.get("measured_at"), " (STALE)" if host.get("stale") else ""))
        L += [""] + _table(["metric", "value"], [[k, ", ".join(v) or "-" if isinstance(v, list) else v]
                                                 for k, v in hr.items() if k != "measured_at"])
    else:
        L.append("No host data: the ConfigMap `cluster-observer-host` is missing (karnataka timer, see the observer README).")

    L += sec("cache-pruner")
    if r["cache_pruner"] is None:
        L.append("Not collected this run.")
    else:
        L.append("Each node's newest `pac-cache-pruner` pod and the summary lines of its log.")
        for p in r["cache_pruner"]:
            if p["phase"] is None:
                L += ["", "`%s`: no pruner pod." % p["node"]]
                continue
            L += ["", "`%s`: pod created %s, phase %s%s." % (p["node"], p["created_at"], p["phase"],
                                                           "".join(", " + x for x in p["reasons"]))]
            if p["log"]:
                L += ["", "```text"] + p["log"] + ["```"]

    L += sec("ci-cost")
    cc = host.get("ci_cost")
    if cc and cc.get("rows"):
        L.append("Per repo, GitHub Actions vs the PaC cluster, from `ci-cost.md` generated %s. Column meanings are in that file's header." % cc.get("generated_at"))
        L += [""] + _table(cc["columns"], [[row.get(c, "") for c in cc["columns"]] for row in cc["rows"]])
    else:
        L.append("Not available yet (the hourly ci-cost collector on karnataka has not written `ci-cost.md`).")
    return "\n".join(L) + "\n"


def material_digest(r):
    """Digest of the report without timestamps: an unchanged cluster is not a
    change because the clock moved."""
    def strip(o):
        if isinstance(o, dict):
            return {k: strip(v) for k, v in o.items() if not (k.endswith("_at") or k == "stale")}
        if isinstance(o, list):
            return [strip(v) for v in o]
        return o
    return hashlib.sha256(json.dumps(strip(r), sort_keys=True).encode()).hexdigest()[:16]


def should_publish(prev, r, now, min_hours):
    """(publish?, why). At most every min_hours, sooner when the set of open
    findings changes; never when nothing but timestamps changed."""
    fps = sorted(f["fp"] for f in r["findings"])
    dig = material_digest(r)
    if not prev:
        return True, "first report"
    if fps != prev.get("findings"):
        return True, "open findings changed"
    if dig == prev.get("digest"):
        return False, "nothing material changed"
    age = now - ts(prev["at"])
    if age < dt.timedelta(hours=min_hours):
        return False, "numbers changed, but the last report PR is %s old (< %d h)" % (_age(age), min_hours)
    return True, "numbers changed, last report PR %s ago" % _age(age)


def report_files(rc, md, js, existing_daily, now):
    """path -> content (None deletes): latest.md/json, today's daily file,
    and daily files past daily_keep_days."""
    d = rc["dir"]
    files = {"%s/latest.md" % d: md, "%s/latest.json" % d: js, "%s/daily/%s.md" % (d, now.strftime("%Y-%m-%d")): md}
    cutoff = (now - dt.timedelta(days=rc["daily_keep_days"])).strftime("%Y-%m-%d")
    for name in existing_daily:
        mm = re.fullmatch(r"(\d{4}-\d{2}-\d{2})\.md", name)
        if mm and mm.group(1) <= cutoff:
            files["%s/daily/%s" % (d, name)] = None
    return files


KILLSWITCH_NOTE = (" **Kill-switch fired:** at or above %s%% the observer opens a pull request from `%s` that sets "
                   "`maxRunners: 0` on every ARC scale set, and merges it once cluster-validate passes. Reverting that "
                   "PR restores the runners; nothing restores them automatically.")


def killswitch_on(c):
    """disk.killswitch_enabled (default true) and disk.killswitch_pct set."""
    return bool(c.get("killswitch_enabled", True)) and c.get("killswitch_pct") is not None


MAXRUNNERS_RE = re.compile(r"^(\s*maxRunners:\s*)(\d+)(\s*(?:#.*)?)$")


def zero_max_runners(text):
    """Minimal text edit: every `maxRunners: N` line becomes `maxRunners: 0`;
    all other bytes unchanged."""
    out = []
    for line in text.split("\n"):
        m = MAXRUNNERS_RE.match(line)
        out.append(m.group(1) + "0" + m.group(3) if m else line)
    return "\n".join(out)


def killswitch_guard(kc):
    """Merge guard for the kill-switch PR: only kc['path'], and only
    maxRunners lines changed, each to 0. Every run of changed lines must
    replace each removed line with the same line set to 0, so a deleted,
    added or moved setting is refused. `files` is {path: patch}, as the
    GitHub files API returns it: hunks only, no ---/+++ file headers, so a
    line that looks like one is a change (`----` deletes a `---` separator)."""
    def ok(files):
        if list(files) != [kc["killswitch_path"]]:
            return False
        blocks = [([], [])]  # (removed, added) per run of changed lines
        for l in (files[kc["killswitch_path"]] or "").split("\n"):
            if l.startswith("\\"):  # the no-newline-at-end-of-file marker
                continue
            if l[:1] in ("-", "+"):
                if not MAXRUNNERS_RE.match(l[1:]):
                    return False
                blocks[-1][l[0] == "+"].append(l[1:])
            else:
                blocks.append(([], []))
        return (any(removed for removed, _ in blocks)
                and all(added == [zero_max_runners(r) for r in removed] for removed, added in blocks))
    return ok


def only_reports(paths, rc):
    return bool(paths) and all(p.startswith(rc["dir"] + "/") for p in paths)


def try_merge(gh, rc, log, quiet_pending=False, guard=None):
    """Squash-merge the open report PR once cluster-validate passed on its
    head and it touches only reports/**. The token's owner can bypass the
    ruleset, so the check is verified here, not left to GitHub."""
    pr = gh.open_pr(rc["repo"], rc["branch"])
    if not pr:
        return None
    sha, num = pr["head"]["sha"], pr["number"]
    st = gh.check_state(rc["repo"], sha, rc["check_name"], rc["check_app_id"])
    if st != "success":
        if not (quiet_pending and st == "pending"):
            log("report: PR #%d check %s on %s: %s, not merging%s" % (
                num, rc["check_name"], sha[:12], st, "; the next run retries" if st == "pending" else ""))
        return st
    if guard:
        patches = gh.pr_patches(rc["repo"], num)
        if not guard(patches):
            log("report: PR #%d is not only the allowed change (%s): not merging" % (num, ", ".join(list(patches)[:5])))
            return "refused"
    else:
        files = gh.pr_files(rc["repo"], num)
        if not only_reports(files, rc):
            log("report: PR #%d touches more than %s/ (%s): not merging" % (num, rc["dir"], ", ".join(files[:5])))
            return "refused"
    try:
        gh.call("PUT", "/repos/%s/pulls/%d/merge" % (rc["repo"], num),
                {"merge_method": "squash", "sha": sha, "commit_title": "%s (#%d)" % (pr["title"], num)})
    except urllib.error.HTTPError as e:
        log("report: merging PR #%d failed: HTTP %s %s" % (num, e.code, short(e.read().decode("utf-8", "replace"), 200)))
        return "error"
    log("report: merged PR #%d (%s)" % (num, pr["html_url"]))
    return "merged"


def publish_report(gh, rc, md, js, r, now, log, sleep=None):
    """Write reports/** on branch rc.branch (rebuilt from main each time),
    open or refresh its PR, and merge it once the check passes."""
    import time
    sleep = sleep or time.sleep
    existing = gh.list_dir(rc["repo"], rc["dir"] + "/daily", rc["base"])
    files = report_files(rc, md, js, existing, now)
    n = len(r["findings"])
    title = "📊 cluster report: %d finding%s (%s)" % (n, "" if n == 1 else "s", now.strftime("%Y-%m-%d %H:%M UTC"))
    sha, changed = gh.commit_files(rc["repo"], rc["base"], files, title + "\n\nWritten by cluster-observer; reports/** only.")
    if not changed:
        log("report: %s on %s already matches; no PR" % (rc["dir"], rc["base"]))
        return "unchanged"
    gh.force_branch(rc["repo"], rc["branch"], sha)
    body = "\n".join([
        "Bot-written by cluster-observer (`infrastructure/cluster-observer/`). Touches only `%s/**`; squash-merged by the "
        "observer once **%s** passes. Do not edit this branch: it is rebuilt from `%s` on every report." % (rc["dir"], rc["check_name"], rc["base"]),
        "", "Open findings: %d." % n] + ["- %s%s" % (f["title"], " (%s)" % f["issue"] if f["issue"] else "") for f in r["findings"]])
    pr = gh.open_pr(rc["repo"], rc["branch"])
    if pr:
        gh.call("PATCH", "/repos/%s/pulls/%d" % (rc["repo"], pr["number"]), {"title": title, "body": body})
    else:
        pr = gh.call("POST", "/repos/%s/pulls" % rc["repo"], {"title": title, "head": rc["branch"], "base": rc["base"], "body": body})[0]
    log("report: PR #%d %s at %s" % (pr["number"], pr["html_url"], sha[:12]))
    deadline, waited = rc.get("merge_wait_seconds", 0), 0
    while True:
        last = waited >= deadline
        st = try_merge(gh, rc, log, quiet_pending=not last)
        if st != "pending" or last:
            return st
        sleep(15)
        waited += 15


def write_report_configmap(kube, md, js):
    path = "/api/v1/namespaces/%s/configmaps" % kube.ns
    body = {"apiVersion": "v1", "kind": "ConfigMap",
            "metadata": {"name": REPORT_NAME, "namespace": kube.ns, "labels": {"app.kubernetes.io/name": "cluster-observer"}},
            "data": {"latest.md": md, "latest.json": js}}
    try:
        kube.request("PUT", path + "/" + REPORT_NAME, body)
    except urllib.error.HTTPError as e:
        if e.code != 404:
            raise
        kube.request("POST", path, body)


# ------------------------------------------------------------------ main

def load_config(path):
    with open(path) as f:
        return json.load(f)


def main(argv=None):
    here = os.path.dirname(os.path.abspath(__file__))
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--config", default=os.environ.get("OBSERVER_CONFIG") or (
        "/etc/cluster-observer/config.json" if os.path.exists("/etc/cluster-observer/config.json") else os.path.join(here, "..", "config.json")))
    ap.add_argument("--dry-run", action="store_true", help="print findings and issue bodies; write nothing to GitHub")
    ap.add_argument("--state-file", help="keep state in this JSON file instead of the ConfigMap")
    ap.add_argument("--no-state-write", action="store_true")
    ap.add_argument("--json", action="store_true", help="print findings as JSON")
    ap.add_argument("--no-github", action="store_true", help="do not even read GitHub (offline dry run)")
    ap.add_argument("--host-file", default=HOST_FILE, help="host-side data (headroom, CI cost) as written by host/report-host.py")
    ap.add_argument("--report-dir", help="also write latest.md, latest.json and daily/<date>.md here")
    ap.add_argument("--quiet-report", action="store_true", help="do not print latest.md to the log")
    a = ap.parse_args(argv)

    cfg = load_config(a.config)
    token = os.environ.get("GITHUB_TOKEN", "").strip()
    if not token and os.path.exists(TOKEN_FILE):
        token = open(TOKEN_FILE).read().strip()
    dry = a.dry_run or cfg.get("mode", "live") != "live" or not token
    why = "--dry-run" if a.dry_run else ("config mode=%s" % cfg.get("mode")) if cfg.get("mode", "live") != "live" else "no GitHub token" if not token else ""

    kube = Kube()
    state = State(kube, a.state_file, write=not a.no_state_write)
    obs = Observer(kube, cfg, state, host_file=a.host_file)
    found = obs.run()
    public = [f for f in found if obs.public(f.namespace)]
    hidden = len(found) - len(public)

    print("cluster-observer %s: %d finding(s)%s; collectors ok: %s%s" % (
        iso(obs.now), len(public), " (%d outside public namespaces, not filed)" % hidden if hidden else "",
        ",".join(sorted(obs.ok)), "; failed: " + ", ".join(sorted(obs.errors)) if obs.errors else ""))
    for n in obs.notes:
        print("note: " + n)
    if dry:
        print("DRY RUN (%s): nothing is written to GitHub" % why)
    if a.json:
        print(json.dumps([f.to_dict() for f in public], indent=1))

    actions, links = [], {}
    gh = GitHub(token or None)
    if not a.no_github:
        try:
            actions = reconcile(gh, public, state, obs.ok, cfg, obs.now, dry, links, obs.covered)
        except Exception as e:
            print("github: %s: %s" % (type(e).__name__, e), file=sys.stderr)
    for act in actions:
        print("%-9s %s %s" % act[:3])
        if dry and len(act) > 3 and not a.json:
            print("    | " + act[3].replace("\n", "\n    | "))
    if a.no_github and not a.json:
        for f in public:
            print("finding  %s %s" % (f.repo, f.title))
            print("    | " + render_body(f, state.data["first_seen"].get(f.fp, iso(obs.now)), obs.now).replace("\n", "\n    | "))
    if not dry and not a.no_github:
        try:
            run_killswitch(gh, cfg, obs, lambda m: print(m))
        except Exception as e:
            print("killswitch: %s: %s" % (type(e).__name__, e), file=sys.stderr)
    if not a.no_github:
        try:
            run_comments(gh, cfg, kube, state, obs.now, dry, print)
        except Exception as e:
            print("run comment: %s: %s" % (type(e).__name__, e), file=sys.stderr)
    try:
        do_report(a, cfg, kube, obs, public, links, state, gh, dry)
    except Exception as e:
        print("report: %s: %s" % (type(e).__name__, e), file=sys.stderr)
    try:
        state.save()
    except Exception as e:
        print("state: could not save: %s" % e, file=sys.stderr)
    return 1 if obs.errors and not obs.ok else 0


def run_killswitch(gh, cfg, obs, log):
    """Disk kill-switch: when a watched filesystem is at or above
    disk.killswitch_pct, open (once) a PR that sets maxRunners: 0 on every ARC
    scale set, and squash-merge it once cluster-validate passes. Never
    restores: recovery is a revert PR."""
    c, rc = cfg.get("disk") or {}, cfg.get("report") or {}
    if not killswitch_on(c) or not rc.get("repo"):
        return None
    kc = dict(rc, **{k: c[k] for k in ("killswitch_path", "killswitch_branch")})
    kc["branch"] = c["killswitch_branch"]
    pr = gh.open_pr(kc["repo"], kc["branch"])
    if not pr and obs.killswitch_hits:
        cur = gh.read_file(kc["repo"], kc["killswitch_path"], kc["base"])
        new = zero_max_runners(cur)
        if new == cur:
            log("killswitch: every maxRunners on %s is already 0; no PR" % kc["base"])
            return "unchanged"
        hits = ", ".join("%s %s %d%%" % h for h in obs.killswitch_hits)
        title = "🛑 arc-runners: maxRunners 0 (disk kill-switch at %s%%)" % c["killswitch_pct"]
        sha, changed = gh.commit_files(kc["repo"], kc["base"], {kc["killswitch_path"]: new},
                                       title + "\n\nWritten by cluster-observer; maxRunners lines only.")
        if not changed:
            return "unchanged"
        gh.force_branch(kc["repo"], kc["branch"], sha)
        body = ("Bot-written by cluster-observer. Disk at or above %s%%: %s.\n\nSets `maxRunners: 0` on every scale set in "
                "`%s` and nothing else; squash-merged by the observer once **%s** passes.\n\n"
                "**To restore the runners, revert this PR.** Nothing restores them automatically."
                % (c["killswitch_pct"], hits, kc["killswitch_path"], kc["check_name"]))
        pr = gh.call("POST", "/repos/%s/pulls" % kc["repo"], {"title": title, "head": kc["branch"], "base": kc["base"], "body": body})[0]
        log("killswitch: opened PR #%d %s" % (pr["number"], pr["html_url"]))
    if not pr:
        return None
    return try_merge(gh, kc, log, guard=killswitch_guard(kc))


def do_report(a, cfg, kube, obs, public, links, state, gh, dry):
    rc = cfg.get("report") or {}
    if not rc.get("enabled"):
        return
    try:
        nss = [n["metadata"]["name"] for n in kube.items("/api/v1/namespaces")]
    except Exception as e:
        # without the namespace list the scrub has nothing to match: refuse to publish
        print("report: namespaces unreadable (%s); not publishing" % e, file=sys.stderr)
        return
    private = [n for n in nss if not obs.public(n) and n not in SYSTEM_NAMESPACES]
    host = load_host(a.host_file, obs.now, rc.get("host_stale_minutes", 60))
    r = build_report(obs, public, links, host, private, obs.now)
    md = render_report_md(r, cfg)
    js = json.dumps(r, indent=1, sort_keys=True) + "\n"
    if not a.quiet_report:
        print("---- %s/latest.md ----\n%s---- end of report ----" % (rc["dir"], md))
    if a.report_dir:
        os.makedirs(os.path.join(a.report_dir, "daily"), exist_ok=True)
        for p, c in report_files(dict(rc, dir="."), md, js, [], obs.now).items():
            with open(os.path.join(a.report_dir, p), "w") as f:
                f.write(c)
    if kube.incluster and state.write:
        try:
            write_report_configmap(kube, md, js)
        except Exception as e:
            print("report: ConfigMap %s: %s" % (REPORT_NAME, e), file=sys.stderr)
    prev = state.data.get("report")
    go, why = should_publish(prev, r, obs.now, rc.get("min_hours", 6))
    if dry or a.no_github:
        print("report: %s (%s); not opening a PR: %s" % ("would publish" if go else "no PR", why,
                                                          "offline" if a.no_github else "dry run"))
        return
    log = lambda m: print(m)
    if not go:
        print("report: no PR (%s)" % why)
        try_merge(gh, rc, log)  # a PR from an earlier run whose check has passed since
        return
    print("report: publishing (%s)" % why)
    publish_report(gh, rc, md, js, r, obs.now, log)  # raises before the PR exists: state unchanged, next run retries
    state.data["report"] = {"at": iso(obs.now), "digest": material_digest(r),
                            "findings": sorted(f["fp"] for f in r["findings"])}


if __name__ == "__main__":
    sys.exit(main())
