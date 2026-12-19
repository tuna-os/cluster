#!/usr/bin/env python3
"""cluster-observer: deterministic health checks for the tuna-os k3s cluster.

Reads the cluster (read-only), turns hard signals into findings with stable
fingerprints, and keeps exactly one GitHub issue open per fingerprint. An
issue is labelled for hive-lite (stage/010-actionable, hive-lite/actionable)
so its agents fix the cause by pull request; once the signal has been clear
for `close_after_clear_runs` runs the observer closes the issue itself.

No AI here: detection is code and thresholds (config.json, tuned by PR).
Python 3 standard library only.

    observer.py --dry-run                     print findings and issue bodies
    observer.py --dry-run --state-file s.json run locally through kubectl
    observer.py                               in-cluster: file/update/close issues
"""

import argparse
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
    usage samples, node restarts and PaC run history. In-cluster it lives in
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
    def __init__(self, kube, cfg, state, now=None):
        self.k, self.cfg, self.st = kube, cfg, state
        self.now = now or now_utc()
        self.findings = []
        self.ok = set()          # collectors that ran to completion this run
        self.errors = {}
        self.notes = []          # what we could not see, printed in the summary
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
            fn = getattr(self, "c_" + name.replace("-", "_"))
            try:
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
        for ns in c["namespaces"]:
            waits, waiting_now = [], []
            for t in self.k.items("/apis/tekton.dev/v1/namespaces/%s/taskruns" % ns):
                created = ts(t["metadata"]["creationTimestamp"])
                st = t.get("status", {}) or {}
                starts = [ts((x.get("terminated") or x.get("running") or {}).get("startedAt"))
                          for x in st.get("steps", []) or []]
                starts = [s for s in starts if s]
                done = any(x.get("type") == "Succeeded" and x.get("status") != "Unknown" for x in st.get("conditions", []) or [])
                if starts:
                    first = min(starts)
                    if self.now - first <= win:
                        waits.append((first - created).total_seconds() / 60)
                elif not done and self.now - created <= dt.timedelta(hours=6):
                    # still queued: count the wait so far, or a stuck queue looks healthy
                    w = (self.now - created).total_seconds() / 60
                    waits.append(w)
                    waiting_now.append((w, t["metadata"]["name"]))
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
    def pod_cpu_request(pod):
        sp = pod.get("spec", {})
        main = sum(qty(((x.get("resources") or {}).get("requests") or {}).get("cpu")) for x in sp.get("containers", []) or [])
        init = max([qty(((x.get("resources") or {}).get("requests") or {}).get("cpu")) for x in sp.get("initContainers", []) or []] or [0])
        return max(main, init) + qty((sp.get("overhead") or {}).get("cpu"))

    def c_node_cpu(self):
        c = self.cfg["nodes"]
        use = {}
        try:
            for n in self.k.get("/apis/metrics.k8s.io/v1beta1/nodes").get("items", []):
                use[n["metadata"]["name"]] = qty(n["usage"]["cpu"])
        except Exception as e:
            self.notes.append("node-cpu: metrics API unavailable (%s); used CPU unknown" % short(e, 120))
        samples = self.st.data["node_usage"]
        win = dt.timedelta(minutes=c["usage_window_minutes"])
        for n in self.k.items("/api/v1/nodes"):
            name = n["metadata"]["name"]
            alloc = qty(n["status"]["allocatable"]["cpu"])
            by_ns, req = {}, 0.0
            for p in self.pods():
                if p.get("spec", {}).get("nodeName") != name or p.get("status", {}).get("phase") in ("Succeeded", "Failed"):
                    continue
                r = self.pod_cpu_request(p)
                req += r
                ns = p["metadata"]["namespace"]
                key = ns if self.public(ns) else "(other namespaces)"
                by_ns[key] = by_ns.get(key, 0) + r
            reserved = 100 * req / alloc if alloc else 0
            hist = [s for s in samples.get(name, []) if self.now - ts(s[0]) <= win]
            if name in use:
                hist.append([iso(self.now), round(100 * use[name] / alloc, 1)])
            samples[name] = hist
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
        stuck, ooms, restarts = {}, {}, {}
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
                if base is not None and cnt - base > c["restarts_per_hour"]:
                    restarts.setdefault((ns, wl, cname), []).append((m["name"], cnt - base, cnt, p))
        for k in list(samples):
            if k not in seen_keys or not samples[k]:
                del samples[k]
        cr = self.cfg["github"]["cluster_repo"]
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
        for api, plural, kind in self.FLUX:
            try:
                objs = self.k.items("/apis/%s/%s" % (api, plural))
            except Exception as e:
                if "404" in str(e) or "NotFound" in str(e) or "the server could not find" in str(e):
                    continue
                raise
            for o in objs:
                m, sp = o["metadata"], o.get("spec", {}) or {}
                if sp.get("suspend") or not self.public(m["namespace"]):
                    continue
                src = sp.get("sourceRef") or ((sp.get("chart") or {}).get("spec") or {}).get("sourceRef") or {}
                if m["name"] in private or src.get("name") in private:
                    continue  # James's private repository: never reported publicly
                ready = [x for x in (o.get("status", {}) or {}).get("conditions", []) or [] if x.get("type") == "Ready"]
                if ready and ready[0].get("status") == "True":
                    continue
                since = ts(ready[0]["lastTransitionTime"]) if ready and ready[0].get("lastTransitionTime") else ts(m["creationTimestamp"])
                mins = (self.now - since).total_seconds() / 60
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
        seen = {}
        for n in self.k.items("/api/v1/nodes"):
            name = n["metadata"]["name"]
            try:
                d = self.k.get("/api/v1/nodes/%s/proxy/stats/summary" % name)
            except Exception as e:
                self.notes.append("pvc: kubelet stats on %s unavailable (%s)" % (name, short(e, 120)))
                continue
            for p in d.get("pods", []) or []:
                for v in p.get("volume", []) or []:
                    ref = v.get("pvcRef")
                    if not ref or not v.get("capacityBytes"):
                        continue
                    seen[(ref["namespace"], ref["name"])] = (name, v)
        for (ns, pvc), (node, v) in sorted(seen.items()):
            if not self.public(ns):
                continue
            pct = 100 * v.get("usedBytes", 0) / v["capacityBytes"]
            ipct = 100 * v.get("inodesUsed", 0) / v["inodes"] if v.get("inodes") else 0
            if pct < c["used_pct"] and ipct < c["used_pct"]:
                continue
            self.add(Finding("pvc/%s/%s" % (ns, pvc), "PVC %s/%s %.0f%% full" % (ns, pvc, max(pct, ipct)),
                             self.cfg["github"]["cluster_repo"],
                             ["PVC `%s` in `%s` on node `%s`: %.1f GiB used of %.1f GiB (**%.0f%%**), inodes %.0f%% "
                              "(threshold %s%%). Measured by the kubelet (stats/summary); a hostPath-backed volume reports its "
                              "filesystem, which may be shared." % (pvc, ns, node, v.get("usedBytes", 0) / 2**30,
                                                                     v["capacityBytes"] / 2**30, pct, ipct, c["used_pct"])],
                             "PVC `%s/%s` is under %s%% used (bytes and inodes)." % (ns, pvc, c["used_pct"]), ns))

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
            starts[name] = lst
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


COLLECTORS = ["pac-queue", "pac-pending", "node-cpu", "quota", "pac-red", "pods", "flux", "pvc", "nodes"]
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

    def ensure_label(self, repo, name, color, desc):
        try:
            self.call("POST", "/repos/%s/labels" % repo, {"name": name, "color": color, "description": desc})
        except urllib.error.HTTPError as e:
            if e.code != 422:  # 422: exists already
                raise


LABEL_META = {
    "cluster-observer": ("0e8a16", "Filed by cluster-observer from a cluster signal; it closes the issue when the signal clears"),
    "stage/010-actionable": ("c5def5", "hive-lite: ready to be worked"),
    "hive-lite/actionable": ("c5def5", "hive-lite: ready to be worked"),
}


# Which findings get an issue first when max_new_issues_per_run is reached:
# broken checks and stuck workloads before capacity, capacity before trends.
PRIORITY = ["pac-red", "pac-push-red", "node-condition", "flux", "pod-stuck", "oom", "restarts",
            "quota", "pac-queue", "pac-pending", "pvc", "node-restart", "node-cpu"]


def priority(fp):
    c = fp.split("/", 1)[0]
    return PRIORITY.index(c) if c in PRIORITY else len(PRIORITY)


def evidence_digest(f):
    return hashlib.sha256(json.dumps([f.title] + f.evidence).encode()).hexdigest()[:12]


def render_body(f, first_seen, now, previous=None):
    lines = [
        "**Signal:** `%s`" % f.fp, "",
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


def reconcile(gh, findings, state, ok_collectors, cfg, now, dry):
    """One open issue per fingerprint: create, refresh, or close after the
    signal has been clear for close_after_clear_runs runs."""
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
            gh.create(f.repo, f.title, body, labels)
            state.data.setdefault("digest", {})[fp] = evidence_digest(f)
    for fp, (repo, i) in sorted(open_issues.items()):
        if fp in by_fp:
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
        actions.append(("close", repo, "#%d %s" % (i["number"], i["title"])))
        if not dry:
            gh.comment(repo, i["number"], msg)
            gh.edit(repo, i["number"], state="closed", state_reason="completed")
            state.data["clear"].pop(fp, None)
            state.data["first_seen"].pop(fp, None)
            state.data.get("digest", {}).pop(fp, None)
    # forget clear streaks / first_seen for fingerprints with no open issue and no finding
    for k in ("clear", "first_seen", "digest"):
        for fp in list(state.data.get(k, {})):
            if fp not in by_fp and fp not in open_issues:
                state.data[k].pop(fp, None)
    return actions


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
    a = ap.parse_args(argv)

    cfg = load_config(a.config)
    token = os.environ.get("GITHUB_TOKEN", "").strip()
    if not token and os.path.exists(TOKEN_FILE):
        token = open(TOKEN_FILE).read().strip()
    dry = a.dry_run or cfg.get("mode", "live") != "live" or not token
    why = "--dry-run" if a.dry_run else ("config mode=%s" % cfg.get("mode")) if cfg.get("mode", "live") != "live" else "no GitHub token" if not token else ""

    kube = Kube()
    state = State(kube, a.state_file, write=not a.no_state_write)
    obs = Observer(kube, cfg, state)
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

    actions = []
    if not a.no_github:
        try:
            actions = reconcile(GitHub(token or None), public, state, obs.ok, cfg, obs.now, dry)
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
    try:
        state.save()
    except Exception as e:
        print("state: could not save: %s" % e, file=sys.stderr)
    return 1 if obs.errors and not obs.ok else 0


if __name__ == "__main__":
    sys.exit(main())
