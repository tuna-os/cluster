"""Unit tests for observer.py: python3 -m unittest discover -s src"""

import atexit
import contextlib
import copy
import datetime as dt
import io
import json
import os
import re
import shutil
import subprocess
import tempfile
import tracemalloc
import unittest

import observer as o
from fuzz_observer import Fuzz  # noqa: F401  (discover only loads test*.py)

CFG = json.load(open(os.path.join(os.path.dirname(__file__), "..", "config.json")))
NOW = dt.datetime(2026, 12, 19, 22, 30, tzinfo=dt.timezone.utc)


class FakeState:
    def __init__(self):
        self.data = {k: {} for k in ("clear", "restarts", "node_usage", "node_starts", "pac_history", "first_seen")}


class FakeGitHub:
    def __init__(self, issues=None):
        self.list = issues or {}
        self.calls = []

    def issues(self, repo, label, since):
        return self.list.get(repo, [])

    def create(self, repo, title, body, labels):
        self.calls.append(("create", repo, title, tuple(labels)))

    def edit(self, repo, num, **f):
        self.calls.append(("edit", repo, num, tuple(sorted(f))))

    def comment(self, repo, num, body):
        self.calls.append(("comment", repo, num))

    def ensure_label(self, repo, name, color, desc):
        pass


def run(name, reason, pr, done):
    return {"name": name, "reason": reason, "pr": str(pr), "sha": "abc", "done": done, "branch": "main", "event": "pull_request"}


class Helpers(unittest.TestCase):
    def test_qty(self):
        self.assertAlmostEqual(o.qty("43930m"), 43.93)
        self.assertEqual(o.qty("96Gi"), 96 * 2**30)
        self.assertAlmostEqual(o.qty("7542123456n"), 7.542123456)
        self.assertEqual(o.qty("2"), 2.0)

    def test_qty_every_suffix(self):
        for text, want in (("3Ki", 3 * 2**10), ("3Mi", 3 * 2**20), ("3Gi", 3 * 2**30), ("3Ti", 3 * 2**40),
                           ("3Pi", 3 * 2**50), ("3Ei", 3 * 2**60), ("3n", 3 * 1e-9), ("3u", 3 * 1e-6), ("3m", 3 * 1e-3),
                           ("3k", 3e3), ("3M", 3e6), ("3G", 3e9), ("3T", 3e12), ("3P", 3e15), ("3E", 3e18),
                           ("1.5", 1.5), (7, 7.0), (0, 0.0), ("", 0.0), (None, 0.0)):
            with self.subTest(text):
                self.assertEqual(o.qty(text), float(want))

    def test_redact(self):
        self.assertNotIn("ghp_", o.redact("token ghp_abcdefghijklmnopqrstuvwxyz0123"))
        self.assertNotIn("someone@example.org", o.redact("Author: someone@example.org"))
        self.assertEqual(o.redact("--- FAIL: TestFoo (0.01s)"), "--- FAIL: TestFoo (0.01s)")

    def test_pending_reason(self):
        m = "0/2 nodes are available: 1 Insufficient cpu, 1 node(s) didn't match PersistentVolume's node affinity."
        self.assertEqual(o.Observer.pending_reason(m), "insufficient-cpu+pvc-node-pin")
        self.assertEqual(o.Observer.pending_reason('persistentvolumeclaim "x" is being deleted'), "pvc-missing")
        self.assertEqual(o.Observer.pending_reason("weird"), "other")

    def test_workload(self):
        ob = o.Observer(None, CFG, FakeState(), NOW)
        rs = {"metadata": {"name": "dex-56c749b6f4-gsjjq", "labels": {"pod-template-hash": "56c749b6f4"},
                           "ownerReferences": [{"kind": "ReplicaSet", "name": "dex-56c749b6f4"}]}}
        self.assertEqual(ob.workload(rs), "deployment/dex")
        tk = {"metadata": {"name": "tuna-check-abcde-check-pod", "labels": {
            "tekton.dev/pipelineTask": "check", "tekton.dev/pipelineRun": "tuna-check-abcde",
            "pipelinesascode.tekton.dev/repository": "tuna-desktop", "pipelinesascode.tekton.dev/original-prname": "tuna-check"}}}
        self.assertEqual(ob.workload(tk), "pipeline/tuna-desktop/tuna-check/check")
        job = {"metadata": {"name": "x", "ownerReferences": [{"kind": "Job", "name": "sccache-evict-29012345"}]}}
        self.assertEqual(ob.workload(job), "cronjob/sccache-evict")

    def test_public_scope(self):
        ob = o.Observer(None, CFG, FakeState(), NOW)
        self.assertTrue(ob.public("pac-tuna-os"))
        self.assertTrue(ob.public("konflux-ui"))
        for ns in ("life", "identity", "home-proxy", "beeper-mcp", "corral-vms", "default"):
            self.assertFalse(ob.public(ns), ns)


class RedStreak(unittest.TestCase):
    def test_tuna_desktop_2026_12_19(self):
        # tuna-check failed on every PR 18:36-22:21 because main broke a test.
        runs = [run("tc-%d" % i, "Failed", 1900 + i, "2026-12-19T%02d:00:00Z" % (18 + i % 4)) for i in range(5)]
        self.assertEqual(len(o.Observer.red_streak(runs, 5, 3)), 5)

    def test_cancels_are_not_failures(self):
        runs = [run("a", "Failed", 1, "1"), run("b", "Cancelled", 2, "2"), run("c", "Failed", 3, "3"),
                run("d", "Failed", 4, "4"), run("e", "Failed", 5, "5"), run("f", "Failed", 6, "6")]
        self.assertEqual([r["name"] for r in o.Observer.red_streak(runs, 5, 3)], ["a", "c", "d", "e", "f"])

    def test_one_green_breaks_it(self):
        runs = [run(str(i), "Failed", i, str(i)) for i in range(4)] + [run("ok", "Succeeded", 9, "9")]
        self.assertIsNone(o.Observer.red_streak(runs, 5, 3))

    def test_one_broken_pr_retried_is_not_red(self):
        runs = [run(str(i), "Failed", 42, str(i)) for i in range(5)]
        self.assertIsNone(o.Observer.red_streak(runs, 5, 3))


class Covered(unittest.TestCase):
    """An open issue whose finding another one covers is not "clear"."""
    ROOT, SCRATCH = "disk/karnataka/root", "disk/karnataka/tuna-ci-scratch"

    def run_covered(self, gh, st, findings=None, dry=False, cfg=CFG):
        findings = [o.Finding(self.ROOT, "title", CLUSTER, ["ev"], "done")] if findings is None else findings
        return o.reconcile(gh, findings, st, {"disk"}, cfg, NOW, dry, covered={self.SCRATCH: self.ROOT})

    def test_closed_as_duplicate_of_the_open_root_issue(self):
        gh, st = RecGitHub({CLUSTER: [_issue(5, self.ROOT), _issue(6, self.SCRATCH)]}), FakeState()
        st.data["clear"][self.SCRATCH] = 1
        acts = self.run_covered(gh, st)
        comments = [c for c in gh.calls if c[0] == "comment"]
        self.assertEqual(comments, [("comment", CLUSTER, 6,
                                     "cluster-observer: `%s` is covered by `%s` (#5): same filesystem, still over the "
                                     "threshold (as of %s). The signal has not cleared; closing this issue as a duplicate."
                                     % (self.SCRATCH, self.ROOT, o.iso(NOW)))])
        self.assertIn(("edit", CLUSTER, 6, {"state": "closed", "state_reason": "not_planned"}), gh.calls)
        self.assertIn(("close", CLUSTER, "#6 t"), [a[:3] for a in acts])
        for k in ("clear", "first_seen", "digest"):
            self.assertNotIn(self.SCRATCH, st.data.get(k, {}))

    def test_root_issue_created_in_the_same_run_is_named(self):
        gh = RecGitHub({CLUSTER: [_issue(6, self.SCRATCH)]})
        self.run_covered(gh, FakeState())
        created = [c for c in gh.calls if c[0] == "create"]
        self.assertEqual(len(created), 1)
        self.assertIn("(#101)", [c for c in gh.calls if c[0] == "comment"][0][3])

    def test_stays_open_while_root_has_no_issue(self):
        cfg = json.loads(json.dumps(CFG))
        cfg["github"]["max_new_issues_per_run"] = 0
        for kw in ({"cfg": cfg}, {"dry": True}):
            gh, st = RecGitHub({CLUSTER: [_issue(6, self.SCRATCH)]}), FakeState()
            st.data["clear"][self.SCRATCH] = 1
            for _ in range(3):
                acts = self.run_covered(gh, st, **kw)
            self.assertEqual([c for c in gh.calls if c[0] in ("comment", "edit")], [])
            self.assertIn(("hold", CLUSTER, "#6: covered by `%s`, which has no issue yet" % self.ROOT), acts)
            self.assertNotIn(self.SCRATCH, st.data["clear"])


class Reconcile(unittest.TestCase):
    def finding(self, fp="pac-queue/pac-tuna-os", repo="tuna-os/cluster"):
        return o.Finding(fp, "title", repo, ["ev"], "done")

    def issue(self, n, fp, state="open"):
        return {"number": n, "title": "t", "state": state, "closed_at": None, "body": "x\n" + o.MARKER % fp}

    def test_create_once(self):
        gh, st = FakeGitHub(), FakeState()
        o.reconcile(gh, [self.finding()], st, {"pac-queue"}, CFG, NOW, dry=False)
        self.assertEqual(gh.calls[0][0], "create")
        self.assertEqual(gh.calls[0][3], ("cluster-observer", "stage/010-actionable", "hive-lite/actionable"))

    def test_update_not_duplicate(self):
        gh = FakeGitHub({"tuna-os/cluster": [self.issue(7, "pac-queue/pac-tuna-os")]})
        st = FakeState()
        o.reconcile(gh, [self.finding()], st, {"pac-queue"}, CFG, NOW, dry=False)
        self.assertEqual(gh.calls, [("edit", "tuna-os/cluster", 7, ("body",))])
        gh.calls = []
        o.reconcile(gh, [self.finding()], st, {"pac-queue"}, CFG, NOW, dry=False)
        self.assertEqual(gh.calls, [])  # same evidence: no edit

    def test_close_after_two_clear_runs(self):
        gh = FakeGitHub({"tuna-os/cluster": [self.issue(7, "pac-queue/pac-tuna-os")]})
        st = FakeState()
        o.reconcile(gh, [], st, {"pac-queue"}, CFG, NOW, dry=False)
        self.assertEqual(gh.calls, [])
        o.reconcile(gh, [], st, {"pac-queue"}, CFG, NOW, dry=False)
        self.assertEqual([c[0] for c in gh.calls], ["comment", "edit"])

    def test_pods_findings_clear_under_pods_collector(self):
        gh = FakeGitHub({"tuna-os/cluster": [self.issue(8, "pod-stuck/konflux-ui/deployment/dex/dex/CreateContainerConfigError")]})
        st = FakeState()
        for _ in range(2):
            o.reconcile(gh, [], st, {"pods"}, CFG, NOW, dry=False)
        self.assertEqual([c[0] for c in gh.calls], ["comment", "edit"])

    def test_unreadable_repo_gets_no_writes(self):
        class Broken(FakeGitHub):
            def issues(self, repo, label, since):
                raise o.urllib.error.URLError("down")
        gh, st = Broken(), FakeState()
        o.reconcile(gh, [self.finding()], st, {"pac-queue"}, CFG, NOW, dry=False)
        self.assertEqual(gh.calls, [])

    def test_failed_collector_does_not_clear(self):
        gh = FakeGitHub({"tuna-os/cluster": [self.issue(7, "pac-queue/pac-tuna-os")]})
        st = FakeState()
        for _ in range(3):
            o.reconcile(gh, [], st, set(), CFG, NOW, dry=False)
        self.assertEqual(gh.calls, [])

    def test_app_repo_routing_and_cap(self):
        gh, st = FakeGitHub(), FakeState()
        fs = [self.finding("pac-red/tuna-os/tuna-desktop/tuna-check", "tuna-os/tuna-desktop")] + \
             [self.finding("pod-stuck/x/%d" % i) for i in range(10)]
        o.reconcile(gh, fs, st, {"pac-red", "pod-stuck"}, CFG, NOW, dry=False)
        creates = [c for c in gh.calls if c[0] == "create"]
        self.assertEqual(len(creates), CFG["github"]["max_new_issues_per_run"])
        self.assertIn("tuna-os/tuna-desktop", {c[1] for c in creates})

    def test_dry_run_writes_nothing(self):
        gh, st = FakeGitHub(), FakeState()
        acts = o.reconcile(gh, [self.finding()], st, {"pac-queue"}, CFG, NOW, dry=True)
        self.assertEqual(gh.calls, [])
        self.assertEqual(acts[0][0], "create")


# ----------------------------------------------------------------- report

PRIVATE = "life"   # a personal namespace: must never reach the report


def _pod(ns, name, node="karnataka", phase="Running", cpu="1", mem="1Gi", statuses=None, conds=None, labels=None, owner=None,
         created="2026-12-19T20:00:00Z"):
    return {"metadata": {"namespace": ns, "name": name, "creationTimestamp": created, "labels": labels or {},
                         "ownerReferences": [owner] if owner else []},
            "spec": {"nodeName": node, "containers": [{"name": "c", "resources": {"requests": {"cpu": cpu, "memory": mem}}}]},
            "status": {"phase": phase, "containerStatuses": statuses or [], "conditions": conds or []}}


def _crashing(restarts=9):
    return [{"name": "c", "restartCount": restarts, "state": {"waiting": {"reason": "CrashLoopBackOff"}},
             "lastState": {"terminated": {"reason": "OOMKilled", "finishedAt": "2026-12-19T22:00:00Z"}}}]


PAC = {"pipelinesascode.tekton.dev/url-org": "tuna-os", "pipelinesascode.tekton.dev/url-repository": "tunaOS",
       "pipelinesascode.tekton.dev/original-prname": "unit", "pipelinesascode.tekton.dev/event-type": "pull_request",
       "pipelinesascode.tekton.dev/pull-request": "1"}
UNSCHED = [{"type": "PodScheduled", "status": "False", "message": "0/2 nodes are available: 2 Insufficient cpu."}]


def _taskrun(name, created, first_step):
    return {"metadata": {"name": name, "uid": name + "-uid-000000", "creationTimestamp": created, "labels": PAC},
            "status": {"steps": [{"terminated": {"startedAt": first_step}}] if first_step else [],
                       "conditions": [{"type": "Succeeded", "status": "True" if first_step else "Unknown"}]}}


def _prun(name, reason, done="2026-12-19T21:00:00Z"):
    return {"metadata": {"name": name, "labels": PAC, "annotations": {}, "creationTimestamp": "2026-12-19T20:00:00Z"},
            "status": {"startTime": "2026-12-19T20:00:00Z", "childReferences": [{"kind": "TaskRun", "name": name + "-t"}],
                       "completionTime": done, "conditions": [{"type": "Succeeded", "status": "False" if reason != "Succeeded" else "True",
                                                               "reason": reason}]}}


def _quota(ns):
    return {"metadata": {"namespace": ns, "name": ns}, "status": {"hard": {"requests.cpu": "10"}, "used": {"requests.cpu": "5"}}}


def _flux(ns, name, ready, source="flux-system"):
    return {"metadata": {"namespace": ns, "name": name, "creationTimestamp": "2026-12-19T00:00:00Z"},
            "spec": {"sourceRef": {"name": source}},
            "status": {"conditions": [{"type": "Ready", "status": ready, "reason": "Failed" if ready != "True" else "Ok",
                                       "lastTransitionTime": "2026-12-19T21:00:00Z", "message": "boom"}]}}


def _vol(ns, name, used, cap=100 * 2**30):
    return {"pvcRef": {"namespace": ns, "name": name}, "capacityBytes": cap, "usedBytes": used, "inodes": 100, "inodesUsed": 1}


FIXTURE = {
    "/api/v1/namespaces": [{"metadata": {"name": n}} for n in ("pac-tuna-os", "cluster-observer", "default", PRIVATE, "identity")],
    "/api/v1/pods": [
        _pod("pac-tuna-os", "build-1", node="bihar", phase="Pending", conds=UNSCHED, created="2026-12-19T22:00:00Z"),
        _pod("cluster-observer", "obs-1", statuses=_crashing(), owner={"kind": "ReplicaSet", "name": "obs-5d9"},
             labels={"pod-template-hash": "5d9"}),
        _pod(PRIVATE, "life-web-1", statuses=_crashing(), owner={"kind": "ReplicaSet", "name": "life-web-7f8"}),
        _pod(PRIVATE, "life-q-1", phase="Pending", conds=UNSCHED),
    ],
    "/api/v1/nodes": [{"metadata": {"name": "karnataka"}, "status": {"allocatable": {"cpu": "32", "memory": "64Gi"}, "conditions": []}},
                      {"metadata": {"name": "bihar"}, "status": {"allocatable": {"cpu": "16", "memory": "32Gi"}, "conditions": []}}],
    "/apis/metrics.k8s.io/v1beta1/nodes": {"items": [{"metadata": {"name": "karnataka"}, "usage": {"cpu": "8", "memory": "16Gi"}},
                                                     {"metadata": {"name": "bihar"}, "usage": {"cpu": "4", "memory": "8Gi"}}]},
    "/apis/tekton.dev/v1/namespaces/pac-tuna-os/taskruns": [
        _taskrun("tr-a", "2026-12-19T22:00:00Z", "2026-12-19T22:04:00Z"),
        _taskrun("tr-b", "2026-12-19T22:10:00Z", "2026-12-19T22:12:00Z"),
        _taskrun("tr-c", "2026-12-19T10:00:00Z", "2026-12-19T10:30:00Z"),
        _taskrun("tr-d", "2026-12-19T22:20:00Z", None)],
    "/apis/tekton.dev/v1/namespaces/pac-tuna-os/pipelineruns": [
        _prun("pr-1", "Succeeded"), _prun("pr-2", "Failed"), _prun("pr-3", "PipelineRunTimeout"), _prun("pr-4", "Cancelled")],
    "/api/v1/resourcequotas": [_quota("pac-tuna-os"), _quota(PRIVATE)],
    "/apis/kustomize.toolkit.fluxcd.io/v1/kustomizations": [
        _flux("flux-system", "infra-build-cache", "True"), _flux("flux-system", "infra-broken", "False"),
        _flux("flux-system", "home-cluster", "False", source="home-cluster"),
        _flux(PRIVATE, "life-app", "False")],
    "/api/v1/nodes/karnataka/proxy/stats/summary": {"pods": [{"volume": [_vol("pac-tuna-os", "cache", 90 * 2**30),
                                                                          _vol(PRIVATE, "life-db", 99 * 2**30)]}]},
    "/api/v1/nodes/bihar/proxy/stats/summary": {"pods": []},
    "/api/v1/persistentvolumeclaims": [],
    "/api/v1/events": [],
}


class Disk(unittest.TestCase):
    GIB = 2**30

    def run_disk(self, root_used, scratch_used=None, cfg=CFG, scratch_cap=100):
        fx = dict(FIXTURE)
        vols = [_vol("tuna-ci", "runner-0", (scratch_used or 0) * self.GIB, scratch_cap * self.GIB)] \
            if scratch_used is not None else []
        fx["/api/v1/nodes/karnataka/proxy/stats/summary"] = {
            "node": {"fs": {"capacityBytes": 100 * self.GIB, "usedBytes": root_used * self.GIB}},
            "pods": [{"volume": vols}]}
        fx["/api/v1/persistentvolumeclaims"] = [
            {"metadata": {"namespace": "tuna-ci", "name": "runner-0"}, "spec": {"storageClassName": "tuna-ci-scratch"}}]
        ob = o.Observer(FakeKube(fx), cfg, FakeState(), NOW)
        ob.c_disk()
        self.ob = ob
        return {f.fp: f for f in ob.findings}

    def test_below_threshold_is_quiet(self):
        self.assertEqual(self.run_disk(79, 79), {})

    def test_shared_filesystem_is_filed_once_as_root(self):
        fs = self.run_disk(91, 91)
        self.assertEqual(set(fs), {"disk/karnataka/root"})
        self.assertIn(" The tuna-ci-scratch volume is on the same filesystem and is covered by this finding.",
                      fs["disk/karnataka/root"].evidence[0])
        self.assertIn("Kill-switch fired", fs["disk/karnataka/root"].evidence[0])
        self.assertEqual([r["volume"] for r in self.ob.m["disk"]], ["root", "tuna-ci-scratch"])
        self.assertEqual(self.ob.killswitch_hits, [("karnataka", "root", 91), ("karnataka", "tuna-ci-scratch", 91)])
        self.assertEqual(self.ob.covered, {"disk/karnataka/tuna-ci-scratch": "disk/karnataka/root"})

    def test_nothing_is_covered_when_both_are_filed_or_quiet(self):
        for args, kw in (((80, 190), {"scratch_cap": 200}), ((79, 79), {}), ((10, 85), {})):
            self.run_disk(*args, **kw)
            self.assertEqual(self.ob.covered, {})

    def test_root_and_scratch_fire_at_80(self):
        fs = self.run_disk(80, 190, scratch_cap=200)
        self.assertEqual(set(fs), {"disk/karnataka/root", "disk/karnataka/tuna-ci-scratch"})
        self.assertEqual(o.collector_of("disk/karnataka/root"), "disk")
        self.assertNotIn("same filesystem", fs["disk/karnataka/root"].evidence[0])

    def test_only_scratch(self):
        self.assertEqual(set(self.run_disk(10, 85)), {"disk/karnataka/tuna-ci-scratch"})

    def test_other_pvc_not_counted_as_scratch(self):
        fx = dict(FIXTURE)
        fx["/api/v1/nodes/karnataka/proxy/stats/summary"] = {"pods": [{"volume": [_vol("tuna-ci", "x", 99 * self.GIB)]}]}
        fx["/api/v1/persistentvolumeclaims"] = [
            {"metadata": {"namespace": "tuna-ci", "name": "x"}, "spec": {"storageClassName": "local-path"}}]
        ob = o.Observer(FakeKube(fx), CFG, FakeState(), NOW)
        ob.c_disk()
        self.assertEqual(ob.findings, [])

    def test_threshold_from_config_and_reversible(self):
        cfg = json.loads(json.dumps(CFG))
        cfg["disk"]["used_pct"] = 90
        self.assertEqual(self.run_disk(85, 85, cfg), {})
        cfg["collectors"] = [c for c in cfg["collectors"] if c != "disk"]
        ob = o.Observer(FakeKube(), cfg, FakeState(), NOW)
        ob.run()
        self.assertNotIn("disk", ob.ok)

    def test_unknown_collector_is_recorded_not_fatal(self):
        cfg = json.loads(json.dumps(CFG))
        cfg["collectors"] = ["no-such-collector"] + [c for c in cfg["collectors"] if c != "disk"][:1]
        ob = o.Observer(FakeKube(), cfg, FakeState(), NOW)
        ob.run()
        self.assertIn("no-such-collector", ob.errors)
        self.assertIn("AttributeError", ob.errors["no-such-collector"])


class VarSpace(unittest.TestCase):
    FP = "var/karnataka"

    def observe(self, free="2", generated="2026-12-19T22:25:00Z", measured="2026-12-19T22:24:00Z", cfg=CFG, host=...):
        if host is ...:
            host = {"generated_at": generated, "headroom": {"measured_at": measured, "var_free_gib": free}}
        cfg = dict(cfg, collectors=["var"])
        ob = o.Observer(FakeKube(), cfg, FakeState(), NOW, host_file=host_file(self, host))
        ob.run()
        return ob

    def test_low_var_fires(self):
        ob = self.observe("2")
        self.assertEqual([f.fp for f in ob.findings], [self.FP])
        f = ob.findings[0]
        self.assertEqual((f.repo, f.namespace), ("tuna-os/cluster", None))
        self.assertIn("2 GiB free", f.evidence[0])
        self.assertIn("100 GiB", f.done_when)
        self.assertEqual(o.collector_of(self.FP), "var")
        self.assertIn("section \"Host\"", o.render_body(f, "x", NOW))

    def test_threshold_comes_from_config(self):
        self.assertEqual(CFG["var"]["min_free_gib"], 100)
        self.assertIn("var", CFG["collectors"])
        self.assertEqual(len(self.observe("99").findings), 1)
        ob = self.observe("100")
        self.assertEqual((ob.findings, ob.ok), ([], {"var"}))
        self.assertEqual(self.observe("99", cfg=dict(CFG, var={"min_free_gib": 50})).findings, [])

    def test_stale_or_missing_data_is_not_clear(self):
        fresh = "2026-12-19T22:25:00Z"
        cases = {
            "no file": dict(host=None),
            "not json": dict(host="{"),
            "no headroom": dict(host={"generated_at": fresh, "headroom": None}),
            "no var figure": dict(free=None),
            "stale ConfigMap": dict(free="345", generated="2026-12-19T21:00:00Z"),
            "stale headroom.log": dict(free="345", measured="2026-12-19T21:00:00Z"),
            "no timestamp": dict(free="345", measured=None),
        }
        for name, kw in cases.items():
            with self.subTest(name):
                ob = self.observe(**kw)
                self.assertEqual(ob.findings, [])
                self.assertNotIn("var", ob.ok)
                self.assertIn("var", ob.errors)
                # so an open issue stays open
                gh = FakeGitHub({"tuna-os/cluster": [{"number": 9, "title": "t", "state": "open",
                                                      "closed_at": None, "body": o.MARKER % self.FP}]})
                st = FakeState()
                for _ in range(3):
                    o.reconcile(gh, [], st, ob.ok, CFG, NOW, dry=False)
                self.assertEqual(gh.calls, [])


def _sizes(desktop=10.0, gtk=10.0, line="used, cap 20 GiB, max age 7 d"):
    """Pruner log size lines, from GiB; None leaves the volume out."""
    return "".join("%s-cache: %d KiB %s\n" % (name, round(size * 2**20), line)
                   for name, size in (("tuna-desktop", desktop), ("gtk-office-suite", gtk)) if size is not None)


class CacheSize(unittest.TestCase):
    def observe(self, log=None, created="2026-12-19T22:17:00Z", phase="Succeeded", cfg=CFG, node="karnataka"):
        pod = _pruner_pod(node, "1", created, phase)
        logs = {} if log is None else {pod["metadata"]["name"]: log}
        ob = o.Observer(PrunerKube([pod], logs), dict(cfg, collectors=["cache"]), FakeState(), NOW)
        with contextlib.redirect_stderr(io.StringIO()):
            ob.run()
        return ob

    def found(self, *args, **kw):
        ob = self.observe(*args, **kw)
        self.assertEqual(ob.errors, {})
        return [f.fp for f in ob.findings]

    BOTH = ["cache/tuna-desktop", "cache/gtk-office-suite"]

    def test_one_finding_per_cache_over_cap_and_margin(self):
        ob = self.observe(_sizes(59.0, 30.1))
        self.assertEqual([f.fp for f in ob.findings], self.BOTH)
        f = ob.findings[0]
        self.assertEqual((f.repo, f.namespace, f.collector), ("tuna-os/cluster", None, "cache"))
        self.assertIn("59.0 GiB", f.evidence[0])
        self.assertIn("20 GiB", f.evidence[0])
        self.assertIn("2026-12-19T22:17:00Z", f.evidence[0])
        self.assertIn("section \"PaC cache pruner\"", o.render_body(f, "x", NOW))
        self.assertEqual(ob.ok, {"cache"})

    def test_under_and_within_margin_are_clear(self):
        for size in (0.0, 19.0, 20.0, 25.0, 30.0):
            with self.subTest(size):
                ob = self.observe(_sizes(size, size))
                self.assertEqual((ob.findings, ob.errors, ob.ok), ([], {}, {"cache"}))

    def test_the_last_size_line_counts(self):
        age, cap = "after age prune", "after cap prune"
        self.assertEqual(self.found(_sizes(59, 59) + _sizes(10, 10, age)), [])
        self.assertEqual(self.found(_sizes(59, 59) + _sizes(59, 59, age) + _sizes(10, 10, cap)), [])
        self.assertEqual(self.found(_sizes(10, 10) + _sizes(59, 59, age)), self.BOTH)

    def test_a_busy_volume_with_a_size_is_measured(self):
        log = _sizes(59, 10) + "tuna-desktop-cache: in use by a-pod , skipped\n"
        self.assertEqual(self.found(log), ["cache/tuna-desktop"])

    def test_sizes_are_read_before_the_report_cut(self):
        filler = "v: 1 KiB after age prune\n" * (o.PRUNER_LINES + 1)
        self.assertEqual(self.found(_sizes(59, 59) + filler), self.BOTH)

    def test_failed_and_running_pods_with_sizes_count(self):
        for phase in ("Failed", "Running"):
            with self.subTest(phase):
                self.assertEqual(self.found(_sizes(59, 10), phase=phase), ["cache/tuna-desktop"])

    def test_one_missing_size_still_files_the_other(self):
        ob = self.observe(_sizes(59.0, None), phase="Running")
        self.assertEqual([f.fp for f in ob.findings], ["cache/tuna-desktop"])
        self.assertIn("gtk-office-suite-cache", ob.errors["cache"])
        # the first one missing does not hide the next
        ob = self.observe(_sizes(None, 59.0))
        self.assertEqual([f.fp for f in ob.findings], ["cache/gtk-office-suite"])

    def test_missing_or_stale_data_is_not_clear(self):
        cases = {
            "no karnataka pod": dict(log=_sizes(), node="bihar"),
            "log not readable": dict(log=None),
            "log cut off": dict(log=_sizes(59, 59) + "x" * o.RUN_LOG_BYTES),
            "no size": dict(log="total unmet caps: 0\n"),
            "empty du": dict(log="tuna-desktop-cache:  KiB used, cap 20 GiB, max age 7 d\n" + _sizes(None, 10)),
            "size inside another line": dict(log="x/" + _sizes(10, None) + _sizes(None, 10)),
            "old pod": dict(log=_sizes(59, 59), created="2026-12-19T19:29:59Z"),
        }
        for name, kw in cases.items():
            with self.subTest(name):
                ob = self.observe(**kw)
                self.assertEqual(ob.findings, [])
                self.assertNotIn("cache", ob.ok)
                self.assertIn("cache", ob.errors)

    def test_pod_age_limit_is_configured(self):
        self.assertEqual(CFG["cache"]["pod_stale_hours"], 3)
        self.assertEqual(self.found(_sizes(), created="2026-12-19T19:30:00Z"), [])
        longer = _cfg_with("cache", pod_stale_hours=4)
        self.assertEqual(self.found(_sizes(), created="2026-12-19T19:00:00Z", cfg=longer), [])

    def test_caps_match_the_pruner(self):
        path = os.path.join(os.path.dirname(__file__), "..", "..", "pac-tuna-os", "cache-pruner.yaml")
        with open(path) as f:
            block = re.search(r"^  caps-karnataka: \|\n((?:    .*\n)+)", f.read(), re.M)[1]
        pruned = {name.removesuffix("-cache"): int(cap) for name, cap, *_ in map(str.split, block.splitlines())}
        # Pruned but not observed: a rollback copy that is to be removed.
        del pruned["hive-lite"]
        self.assertEqual(CFG["cache"]["caps_gib"], pruned)
        self.assertEqual(CFG["cache"]["margin_gib"], 10)
        self.assertIn("cache", CFG["collectors"])


class SharedFilesystemPVC(unittest.TestCase):
    """A local-path volume reports the whole filesystem's usage, which the disk signals already watch."""
    GIB = 2**30

    def run_pvc(self, storage_class="tuna-ci-scratch", cap=1000, inodes_used=1, cfg=CFG):
        fx = dict(FIXTURE)
        vol = dict(_vol("tuna-ci", "v", 0.87 * cap * self.GIB, cap * self.GIB), inodesUsed=inodes_used)
        fx["/api/v1/nodes/karnataka/proxy/stats/summary"] = {
            "node": {"fs": {"capacityBytes": 1000 * self.GIB, "usedBytes": 870 * self.GIB}}, "pods": [{"volume": [vol]}]}
        fx["/api/v1/persistentvolumeclaims"] = [
            {"metadata": {"namespace": "tuna-ci", "name": "v"}, "spec": {"storageClassName": storage_class}}]
        ob = o.Observer(FakeKube(fx), cfg, FakeState(), NOW)
        ob.c_pvc()
        self.assertEqual(ob.m["pvc"][0]["used_pct"], 87)  # still listed in the report
        return [f.fp for f in ob.findings]

    def test_scratch_volume_is_left_to_the_disk_signal(self):
        self.assertEqual(self.run_pvc(cap=900), [])

    def test_volume_on_node_filesystem_is_left_to_the_disk_signal(self):
        self.assertEqual(self.run_pvc(storage_class="local-path"), [])

    def test_volume_with_its_own_filesystem_fires(self):
        self.assertEqual(self.run_pvc(storage_class="local-path", cap=100), ["pvc/tuna-ci/v"])

    def test_inodes_still_fire(self):
        self.assertEqual(self.run_pvc(inodes_used=90), ["pvc/tuna-ci/v"])

    def test_fires_when_disk_signal_would_not(self):
        off = json.loads(json.dumps(CFG))
        off["collectors"] = [c for c in off["collectors"] if c != "disk"]
        late = json.loads(json.dumps(CFG))
        late["disk"]["used_pct"] = 90
        for cfg in (off, late):
            self.assertEqual(self.run_pvc(cfg=cfg), ["pvc/tuna-ci/v"])


def _admit(name, created, started=None, status="Unknown", reason="Running", repo="tunaOS", children=True):
    """A PipelineRun at minute offsets before NOW."""
    at = lambda m: o.iso(NOW - dt.timedelta(minutes=m))
    st = {"conditions": [{"type": "Succeeded", "status": status, "reason": reason}]}
    if started is not None:
        st["startTime"] = at(started)
        if children:
            st["childReferences"] = [{"kind": "TaskRun", "name": name + "-t"}]
    return {"metadata": {"name": name, "uid": name + "-uid-000000", "creationTimestamp": at(created),
                         "labels": dict(PAC, **{"pipelinesascode.tekton.dev/url-repository": repo})},
            "status": st}


class NodeRestarts(unittest.TestCase):
    """A node that leaves and joins again under its old name has not restarted."""

    def run_nodes(self, created, starts, remembered=()):
        node = {"metadata": {"name": "aws-utah", "creationTimestamp": created}, "status": {}}
        events = [{"involvedObject": {"name": "aws-utah"}, "source": {"component": "kubelet"},
                   "lastTimestamp": t, "metadata": {}} for t in starts]

        class Kube:
            def items(self, path):
                return events if "/events" in path else [node]

        state = FakeState()
        state.data["node_starts"]["aws-utah"] = list(remembered)
        ob = o.Observer(Kube(), CFG, state, NOW)
        ob.c_nodes()
        return ob, state

    def test_start_of_an_earlier_node_object_is_not_a_restart(self):
        ob, state = self.run_nodes("2026-12-19T20:00:05Z", ["2026-12-19T19:59:50Z"],
                                   remembered=["2026-12-19T10:00"])
        self.assertEqual(ob.findings, [])
        self.assertEqual(state.data["node_starts"]["aws-utah"], ["2026-12-19T19:59"])
        self.assertEqual(ob.m["k3s"]["aws-utah"]["starts_24h"], 1)

    def test_restart_of_the_same_node_object_is_counted(self):
        ob, _ = self.run_nodes("2026-12-19T10:00:05Z", ["2026-12-19T20:00:00Z"],
                               remembered=["2026-12-19T10:00"])
        self.assertEqual([f.fp for f in ob.findings], ["node-restart/aws-utah"])


class Admission(unittest.TestCase):
    RUNS = "/apis/tekton.dev/v1/namespaces/pac-tuna-os/pipelineruns"
    FP = "pac-admission/pac-tuna-os"

    def observe(self, runs, st=None, now=NOW):
        ob = o.Observer(FakeKube(dict(FIXTURE, **{self.RUNS: runs})), CFG, st or FakeState(), now)
        ob.c_pac_admission()
        return ob

    def repo(self, ob, name="tunaOS"):
        return ob.m["pac_admission"]["pac-tuna-os"]["by_repo"].get("tuna-os/" + name)

    def test_started_wait_is_creation_to_start(self):
        ob = self.observe([_admit("a", 30, 26)])
        self.assertEqual(self.repo(ob)["last_1h"], {"n": 1, "p50": 4.0, "p90": 4.0, "max": 4.0})
        self.assertEqual(ob.findings, [])  # under threshold

    def test_pending_counts_its_age(self):
        ob = self.observe([_admit("a", 10, reason="PipelineRunPending")])
        r = self.repo(ob)
        self.assertEqual((r["pending_now"], r["oldest_pending_min"], r["last_1h"]["max"]), (1, 10, 10.0))
        self.assertEqual(ob.findings, [])

    def test_long_pending_run_fires(self):
        # p90 of this repo stays low: the one stuck run is enough
        runs = [_admit("s%d" % i, 30, 30) for i in range(20)] + [_admit("stuck", 16, reason="PipelineRunPending")]
        ob = self.observe(runs)
        self.assertEqual([f.fp for f in ob.findings], [self.FP])
        self.assertIn("`stuck` (tuna-os/tunaOS) 16 min", "\n".join(ob.findings[0].evidence))

    def test_p90_is_per_repo(self):
        runs = [_admit("ok%d" % i, 30, 30) for i in range(30)] + [_admit("slow", 40, 20, repo="hive-lite")]
        ob = self.observe(runs)
        self.assertEqual([f.fp for f in ob.findings], [self.FP])
        self.assertIn("tuna-os/hive-lite", ob.findings[0].title)
        self.assertNotIn("tunaOS", ob.findings[0].title)

    def test_old_spike_does_not_fire(self):
        ob = self.observe([_admit("a", 200, 90, status="True", reason="Succeeded")])
        self.assertEqual(ob.findings, [])
        self.assertEqual(self.repo(ob)["last_1h"]["n"], 0)
        self.assertEqual(self.repo(ob)["last_24h"]["max"], 110.0)

    def test_finished_without_starting_is_left_out(self):
        ob = self.observe([_admit("a", 90, status="False", reason="Cancelled"),
                           _admit("b", 90, 1, status="False", reason="Cancelled", children=False)])
        self.assertIsNone(self.repo(ob))
        self.assertEqual(ob.findings, [])

    def test_history_outlives_pruning_for_24h(self):
        st = FakeState()
        self.observe([_admit("a", 30, 10, status="True", reason="Succeeded")], st)
        ob = self.observe([], st)
        self.assertEqual(self.repo(ob)["last_1h"]["max"], 20.0)
        self.assertEqual([f.fp for f in ob.findings], [self.FP])
        ob = self.observe([], st, NOW + dt.timedelta(hours=25))
        self.assertIsNone(self.repo(ob))
        self.assertEqual(ob.findings, [])

    def test_report_section(self):
        ob = self.observe([_admit("a", 30, 26), _admit("b", 7, reason="PipelineRunPending")])
        r, md, _ = build(ob)
        self.assertIn("## PaC admission", md)
        self.assertIn("| tuna-os/tunaOS | 1 | 2 | 4.0/7.0/7.0 | 2 | 4.0/7.0/7.0 |", md)
        self.assertEqual(o.SECTIONS["pac-admission"], "pac-admission")
        self.assertIn("pac-admission", CFG["collectors"])


class FakeKube:
    incluster = False

    def __init__(self, fixture=FIXTURE):
        self.f = fixture

    def items(self, path):
        p = path.split("?")[0]
        if p not in self.f:
            raise RuntimeError("404 the server could not find the requested resource")
        return list(self.f[p])

    def get(self, path, raw=False):
        v = self.f.get(path.split("?")[0])
        if v is None:
            raise RuntimeError("404 not found")
        return v if isinstance(v, dict) else {"items": v}


HOST = {"generated_at": "2026-12-19T22:25:00Z",
        "headroom": {"measured_at": "2026-12-19T22:24:00Z", "swap_used_mib": "7794", "warnings": ["swap>=80%"]},
        "ci_cost": {"generated_at": "2026-12-19T22:00:00Z", "columns": ["repo", "rec", "why"],
                    "rows": [{"repo": "tunaOS", "rec": "PaC", "why": "frequent; mail ops@example.org"}]}}


def host_file(test_or_none, host):
    """host.json on disk, as the ConfigMap mount gives it to the observer."""
    d = tempfile.TemporaryDirectory()
    (test_or_none.addCleanup if test_or_none else atexit.register)(d.cleanup)
    path = os.path.join(d.name, "host.json")
    if host is not None:
        with open(path, "w") as f:
            f.write(host if isinstance(host, str) else json.dumps(host))
    return path


class HealthyCacheKube(FakeKube):
    """FIXTURE plus a karnataka pruner pod whose log has both caches under cap."""

    def __init__(self):
        self.pod = _pruner_pod("karnataka", "1", "2026-12-19T22:17:00Z")
        super().__init__(dict(FIXTURE, **{"/api/v1/pods": FIXTURE["/api/v1/pods"] + [self.pod]}))

    def get(self, path, raw=False):
        if "/pods/%s/log" % self.pod["metadata"]["name"] in path:
            return _sizes(1.0, 1.0)
        return super().get(path, raw)


def observed():
    st = FakeState()
    healthy = dict(HOST, headroom=dict(HOST["headroom"], var_free_gib="345"))
    ob = o.Observer(HealthyCacheKube(), CFG, st, NOW, host_file=host_file(None, healthy))
    ob.run()
    return ob, st


def build(ob, links=None, host=HOST):
    nss = [n["metadata"]["name"] for n in FIXTURE["/api/v1/namespaces"]]
    private = [n for n in nss if not ob.public(n) and n not in o.SYSTEM_NAMESPACES]
    public = [f for f in ob.findings if ob.public(f.namespace)]
    r = o.build_report(ob, public, links or {}, host, private, NOW)
    return r, o.render_report_md(r, CFG), json.dumps(r)


class PrunerKube(FakeKube):
    def __init__(self, pods, logs):
        super().__init__({"/api/v1/pods": pods})
        self.logs, self.paths = logs, []

    def get(self, path, raw=False):
        self.paths.append(path)
        self.raw = raw
        name = path.split("/pods/")[1].split("/log")[0]
        if name not in self.logs:
            raise RuntimeError("400 container is waiting to start")
        return self.logs[name]


def _pruner_pod(node, suffix, created, phase="Succeeded", state=None, ns="pac-tuna-os"):
    job = "pac-cache-pruner-%s-%s" % (node, suffix)
    return {"metadata": {"name": job + "-abcde", "namespace": ns, "creationTimestamp": created,
                         "ownerReferences": [{"kind": "Job", "name": job}]},
            "status": {"phase": phase, "containerStatuses": [
                {"name": "pruner", "state": state or {"terminated": {"reason": "Completed", "exitCode": 0}}}]}}


PRUNER_LOG = """gtk-office-suite-cache: 61865984 KiB used, cap 20 GiB, max age 7 d
gtk-office-suite-cache: /caches/gtk-office-suite-cache/a b/target locked by a run, skipped
gtk-office-suite-cache: /caches/gtk-office-suite-cache/c/target locked by a run, skipped
gtk-office-suite-cache: 50000000 KiB after age prune
gtk-office-suite-cache: /caches/gtk-office-suite-cache/a b/target locked by a run, skipped
gtk-office-suite-cache: cannot delete /caches/gtk-office-suite-cache/target/secret-file
/caches/gtk-office-suite-cache: /caches/gtk-office-suite-cache/x is a protected directory, skipped
gtk-office-suite-cache: 30000000 KiB after cap prune
gtk-office-suite-cache: remains over cap (30000000 KiB), locked slots skipped
tuna-desktop-cache: in use by build-a-pod build-b-pod , skipped
hive-lite-cache: not mounted, skipped
total delete failures: 1
total unmet caps: 0
"""


class CachePruner(unittest.TestCase):
    def collect(self, pods, logs):
        kube = PrunerKube(pods, logs)
        ob = o.Observer(kube, dict(CFG, collectors=["cache-pruner"]), FakeState(), NOW)
        ob.run()
        self.assertEqual(ob.errors, {})
        self.assertEqual(ob.findings, [])
        r = o.build_report(ob, [], {}, None, [], NOW)
        return r, o.render_report_md(r, CFG), kube

    def test_normal_log(self):
        old = _pruner_pod("karnataka", "1", "2026-12-19T20:17:00Z")
        new = _pruner_pod("karnataka", "2", "2026-12-19T21:17:00Z")
        r, md, kube = self.collect([old, new], {old["metadata"]["name"]: "total unmet caps: 9\n",
                                                new["metadata"]["name"]: PRUNER_LOG})
        row = r["cache_pruner"][0]
        self.assertEqual((row["node"], row["created_at"], row["phase"], row["reasons"]),
                         ("karnataka", "2026-12-19T21:17:00Z", "Succeeded", ["pruner: Completed"]))
        self.assertEqual(row["log"], [
            "gtk-office-suite-cache: 61865984 KiB used, cap 20 GiB, max age 7 d",
            "gtk-office-suite-cache: 50000000 KiB after age prune",
            "gtk-office-suite-cache: 30000000 KiB after cap prune",
            "gtk-office-suite-cache: remains over cap (30000000 KiB), locked slots skipped",
            "tuna-desktop-cache: in use by build-a-pod build-b-pod, skipped",
            "hive-lite-cache: not mounted, skipped",
            "total delete failures: 1",
            "total unmet caps: 0",
            "gtk-office-suite-cache: 2 slots locked by a run, skipped"])
        self.assertEqual(kube.paths, ["/api/v1/namespaces/pac-tuna-os/pods/%s/log?container=pruner&limitBytes=%d"
                                      % (new["metadata"]["name"], o.RUN_LOG_BYTES)])
        self.assertIs(kube.raw, True)
        self.assertIn("## PaC cache pruner", md)
        for line in row["log"]:
            self.assertIn(line, md)

    def test_paths_are_filtered_out(self):
        pod = _pruner_pod("karnataka", "1", "2026-12-19T21:17:00Z")
        forged = ("v: cannot delete /caches/v/locked by a run, skipped\n"
                  "v: cannot delete /caches/v/x: 1 KiB after age prune\n"
                  "v: in use by /etc/passwd , skipped\n"
                  "v: 1 KiB after age prune /caches/v/x\n")
        r, md, _ = self.collect([pod], {pod["metadata"]["name"]: PRUNER_LOG + forged})
        out = json.dumps(r["cache_pruner"]) + md.split("## PaC cache pruner")[1].split("\n## ")[0]
        for bad in ("/caches", "cannot delete", "secret-file", "passwd", "protected", "v: "):
            self.assertNotIn(bad, out)

    def test_stuck_pod_without_log_does_not_fail_the_other_node(self):
        stuck = _pruner_pod("karnataka", "1", "2026-12-19T21:17:00Z", "Pending",
                            {"waiting": {"reason": "ContainerCreating"}})
        ok = _pruner_pod("bihar", "1", "2026-12-19T21:47:00Z")
        r, md, _ = self.collect([stuck, ok], {ok["metadata"]["name"]: "total unmet caps: 0\n"})
        k, b = r["cache_pruner"]
        self.assertEqual((k["phase"], k["reasons"]), ("Pending", ["pruner: ContainerCreating"]))
        self.assertEqual(k["log"], ["(log not available: 400 container is waiting to start)"])
        self.assertEqual(b["log"], ["total unmet caps: 0"])
        self.assertIn("ContainerCreating", md)

    def test_no_pod(self):
        other_ns = _pruner_pod("karnataka", "1", "2026-12-19T21:17:00Z", ns="default")
        r, md, kube = self.collect([other_ns], {})
        self.assertEqual(r["cache_pruner"], [{"node": n, "created_at": None, "phase": None, "reasons": [], "log": []}
                                             for n in ("karnataka", "bihar")])
        self.assertIn("`bihar`: no pruner pod.", md)
        self.assertEqual(kube.paths, [])

    def test_every_status_line_without_a_path_is_reported(self):
        # Each line prune.sh can print about a volume that holds no file path.
        lines = ["v: in use, stopped",
                 "v: slots-locked",
                 "v: cannot list pods, nothing deleted",
                 "v: in use by a-pod b-pod , stopped",
                 "v: remains over cap (9 KiB), stopped because volume became busy",
                 "v: remains over cap (9 KiB)"]
        pod = _pruner_pod("bihar", "1", "2026-12-19T21:47:00Z", "Failed")
        r, _, _ = self.collect([pod], {pod["metadata"]["name"]: "".join(x + "\n" for x in lines)})
        self.assertEqual(r["cache_pruner"][1]["log"], [x.replace(" , ", ", ") for x in lines])

    def test_unlisted_pods_are_not_reported_as_collected(self):
        ob = o.Observer(FakeKube({}), dict(CFG, collectors=["cache-pruner"]), FakeState(), NOW)
        ob.run()
        self.assertIn("cache-pruner", ob.errors)
        r = o.build_report(ob, [], {}, None, [], NOW)
        self.assertIsNone(r["cache_pruner"])

    def test_lines_are_bounded(self):
        pod = _pruner_pod("bihar", "1", "2026-12-19T21:47:00Z")
        log = "".join("v%d: %d KiB after age prune\n" % (i, i) for i in range(500)) + "total unmet caps: 0\n"
        r, _, _ = self.collect([pod], {pod["metadata"]["name"]: log})
        lines = r["cache_pruner"][1]["log"]
        self.assertEqual(len(lines), o.PRUNER_LINES + 1)
        self.assertEqual((lines[0], lines[-1]), ("(earlier lines not shown)", "total unmet caps: 0"))
        full = "total unmet caps: 0\n" * o.PRUNER_LINES
        r, _, _ = self.collect([pod], {pod["metadata"]["name"]: full})
        self.assertEqual(r["cache_pruner"][1]["log"], ["total unmet caps: 0"] * o.PRUNER_LINES)

    def test_long_text_is_shortened(self):
        pod = _pruner_pod("bihar", "1", "2026-12-19T21:47:00Z", "Pending", {"waiting": {"reason": "R" * 500}})
        busy = "v: in use by %s, skipped\n" % ("a-pod " * 100)
        r, _, _ = self.collect([pod], {pod["metadata"]["name"]: busy})
        row = r["cache_pruner"][1]
        self.assertEqual((len(row["reasons"][0]), len(row["log"][0])), (100, 200))

        class Failing(PrunerKube):
            def get(self, path, raw=False):
                raise RuntimeError("E" * 500)

        ob = o.Observer(Failing([pod], {}), dict(CFG, collectors=["cache-pruner"]), FakeState(), NOW)
        ob.run()
        self.assertEqual(ob.m["cache_pruner"][1]["log"], ["(log not available: %s…)" % ("E" * 119)])

    def test_truncated_log_is_marked(self):
        pod = _pruner_pod("bihar", "1", "2026-12-19T21:47:00Z")
        r, _, _ = self.collect([pod], {pod["metadata"]["name"]: "x" * o.RUN_LOG_BYTES})
        self.assertEqual(r["cache_pruner"][1]["log"], ["(log cut off: its end is not shown)"])

    def test_section_text(self):
        def section(r):
            return o.render_report_md(r, CFG).split("\n## PaC cache pruner\n")[1].split("\n## CI cost\n")[0]

        pod = _pruner_pod("karnataka", "1", "2026-12-19T21:17:00Z", "Failed",
                          {"terminated": {"reason": "Error", "exitCode": 1}})
        pod["status"]["containerStatuses"].append({"name": "other", "state": {"waiting": {"reason": "Wait"}}})
        r, _, _ = self.collect([pod], {pod["metadata"]["name"]: "total unmet caps: 1\ntotal unmet caps: 2\n"})
        intro = "\nEach node's newest `pac-cache-pruner` pod and the summary lines of its log.\n"
        self.assertEqual(section(r), intro +
                         "\n`karnataka`: pod created 2026-12-19T21:17:00Z, phase Failed, pruner: Error, other: Wait.\n"
                         "\n```text\ntotal unmet caps: 1\ntotal unmet caps: 2\n```\n"
                         "\n`bihar`: no pruner pod.\n")
        r["cache_pruner"][0]["log"] = []
        self.assertEqual(section(r), intro +
                         "\n`karnataka`: pod created 2026-12-19T21:17:00Z, phase Failed, pruner: Error, other: Wait.\n"
                         "\n`bihar`: no pruner pod.\n")
        r["cache_pruner"] = None
        self.assertEqual(section(r), "\nNot collected this run.\n")

    def test_enabled(self):
        self.assertIn("cache-pruner", CFG["collectors"])


class Report(unittest.TestCase):
    def test_collectors_all_ran(self):
        ob, _ = observed()
        self.assertEqual(ob.errors, {})

    def test_render_numbers(self):
        ob, st = observed()
        r, md, js = build(ob, {"pods-x": ("tuna-os/cluster", 1)})
        q = r["pac_queue"]["pac-tuna-os"]
        # waits: 4 and 2 min in the last hour, 30 min at 10:30, tr-d waiting 10 min now
        self.assertEqual(q["last_1h"]["n"], 3)
        self.assertEqual(q["last_24h"]["n"], 4)
        self.assertEqual(q["last_24h"]["max"], 30.0)
        self.assertEqual(q["waiting_now"], 1)
        runs = r["pac_runs_24h"]["tuna-os/tunaOS"]
        self.assertEqual((runs["runs"], runs["ok"], runs["failed"], runs["timeout"], runs["cancelled"]), (4, 1, 1, 1, 1))
        self.assertEqual(runs["ok_pct"], 33)
        self.assertEqual(r["nodes"]["karnataka"]["cpu_used_pct"], 25)
        self.assertEqual(r["nodes"]["karnataka"]["mem_used_gib"], 16.0)
        self.assertEqual(r["pending"]["pac-tuna-os"]["insufficient-cpu"]["pods"], 1)
        self.assertEqual(r["flux"]["not_ready"], 1)
        self.assertEqual([p["workload"] for p in r["pods"]], ["deployment/obs"])
        self.assertEqual(r["pvc"][0]["used_pct"], 90)
        for h in ("## Open findings", "## PaC queue", "## PaC runs", "## Pending pods", "## Nodes", "## Quota", "## PVCs",
                  "## Pods", "## Flux", "## k3s restarts", "## Host", "## CI cost"):
            self.assertIn(h, md)
        self.assertIn("| tuna-os/tunaOS | 4 | 33 | 33 | 33 | 1 |", md)
        self.assertIn("| pac-tuna-os/cache | karnataka | 90.0 | 100.0 | 90 | 1 |", md)
        self.assertIn("PVC pac-tuna-os/cache 90% full", md)
        self.assertEqual(json.loads(js)["schema"], 1)
        # state carries the 24 h windows past PaC's pruning
        self.assertEqual(len(st.data["queue"]["pac-tuna-os"]), 3)
        self.assertEqual(len(st.data["runs24"]), 4)

    def test_issue_links_and_sections(self):
        ob, _ = observed()
        pvc = [f for f in ob.findings if f.fp.startswith("pvc/")][0]
        r, md, _ = build(ob, {pvc.fp: ("tuna-os/cluster", 42)})
        f = [x for x in r["findings"] if x["fp"] == pvc.fp][0]
        self.assertEqual(f["issue"], "https://github.com/tuna-os/cluster/issues/42")
        self.assertEqual(f["section"], "pvcs")
        self.assertIn("[tuna-os/cluster#42](https://github.com/tuna-os/cluster/issues/42) | [PVCs](#pvcs)", md)

    def test_issue_body_points_at_report_section(self):
        body = o.render_body(o.Finding("pac-queue/pac-tuna-os", "t", "tuna-os/cluster", ["ev"], "done"), "x", NOW)
        self.assertIn(o.REPORT_URL + "#pac-queue", body)
        self.assertIn('section "PaC queue"', body)
        body = o.render_body(o.Finding("oom/a/b/c", "t", "tuna-os/x", ["ev"], "done"), "x", NOW)
        self.assertIn(o.REPORT_URL + "#pods", body)

    def test_personal_namespace_never_appears(self):
        ob, _ = observed()
        self.assertTrue(any(f.namespace == PRIVATE for f in ob.findings))  # it was seen...
        r, md, js = build(ob)
        for text in (md, js):  # ...and is nowhere in the output
            self.assertNotIn(PRIVATE, text)
            self.assertNotIn("home-cluster", text)
            self.assertNotIn("identity", text)
            self.assertNotIn("ops@example.org", text)
        self.assertEqual([q["namespace"] for q in r["quota"]], ["pac-tuna-os"])

    def test_scrub_catches_a_leaked_name(self):
        out = o.scrub({"x": ["deployment in life/web", "lifetime ok", "life-web ok"], "life": 1}, ["life"])
        self.assertEqual(out, {"x": ["deployment in [private]/web", "lifetime ok", "life-web ok"], "[private]": 1})

    def test_scrub_catches_a_name_inside_a_dns_name(self):
        for text, want in (
                ("service.life.svc.cluster.local", "service.[private].svc.cluster.local"),
                ("http://home-proxy.home-proxy.svc:8080", "http://[private].[private].svc:8080"),
                ("lookup web.life: no such host", "lookup web.[private]: no such host"),
                ("cannot reach life.", "cannot reach [private]."),
                ("web.lifetime.svc", "web.lifetime.svc"),
                ("life-web.apps.svc", "life-web.apps.svc")):
            with self.subTest(text):
                self.assertEqual(o.scrub(text, ["life", "home-proxy"]), want)

    def test_missing_host_data(self):
        ob, _ = observed()
        _, md, _ = build(ob, host=None)
        self.assertIn("No host data", md)
        self.assertIn("CI cost", md)


class ChangeDetection(unittest.TestCase):
    def report(self, fps=("a/1",), q=5.0, at="2026-12-19T22:30:00Z"):
        return {"generated_at": at, "findings": [{"fp": f} for f in fps],
                "pac_queue": {"ns": {"last_1h": {"p90": q}, "history_from_at": at}}}

    def prev(self, r, at):
        return {"at": at, "digest": o.material_digest(r), "findings": sorted(f["fp"] for f in r["findings"])}

    def test_first_report(self):
        self.assertTrue(o.should_publish(None, self.report(), NOW, 6)[0])

    def test_timestamps_alone_are_not_a_change(self):
        prev = self.prev(self.report(at="2026-12-18T00:00:00Z"), "2026-12-18T00:00:00Z")
        go, why = o.should_publish(prev, self.report(), NOW, 6)
        self.assertFalse(go)
        self.assertEqual(why, "nothing material changed")

    def test_numbers_wait_for_six_hours(self):
        prev = self.prev(self.report(q=5.0), "2026-12-19T20:00:00Z")
        self.assertFalse(o.should_publish(prev, self.report(q=9.0), NOW, 6)[0])
        prev["at"] = "2026-12-19T16:00:00Z"
        self.assertTrue(o.should_publish(prev, self.report(q=9.0), NOW, 6)[0])

    def test_findings_change_publishes_now(self):
        prev = self.prev(self.report(), "2026-12-19T22:29:00Z")
        go, why = o.should_publish(prev, self.report(fps=("a/1", "b/2")), NOW, 6)
        self.assertTrue(go)
        self.assertEqual(why, "open findings changed")
        self.assertTrue(o.should_publish(prev, self.report(fps=()), NOW, 6)[0])

    def test_daily_retention(self):
        rc = CFG["report"]
        files = o.report_files(rc, "md", "{}", ["2026-12-04.md", "2026-12-05.md", "2026-12-18.md", "README.md"], NOW)
        self.assertEqual(files["reports/daily/2026-12-19.md"], "md")
        self.assertIsNone(files["reports/daily/2026-12-04.md"])     # 15 days old
        self.assertIsNone(files["reports/daily/2026-12-05.md"])     # 14 days old: kept 14 days means 12-06..12-19
        self.assertNotIn("reports/daily/2026-12-18.md", files)
        self.assertNotIn("reports/daily/README.md", files)
        self.assertTrue(all(p.startswith("reports/") for p in files))

    def test_merge_refuses_non_report_paths(self):
        self.assertTrue(o.only_reports(["reports/latest.md", "reports/daily/2026-12-19.md"], CFG["report"]))
        self.assertFalse(o.only_reports(["reports/latest.md", "clusters/home/apps.yaml"], CFG["report"]))
        self.assertFalse(o.only_reports([], CFG["report"]))


class FakeGitHubPR:
    def __init__(self, check="success", files=("reports/latest.md",)):
        self.check, self.files, self.calls = check, list(files), []

    def open_pr(self, repo, branch):
        return {"number": 9, "title": "t", "html_url": "u", "head": {"sha": "abc"}}

    def check_state(self, repo, sha, name, app):
        return self.check

    def pr_files(self, repo, num):
        return self.files

    def call(self, method, path, body=None):
        self.calls.append((method, path))
        return {}, ""


class Merge(unittest.TestCase):
    def test_merges_only_on_green_check(self):
        for check, want in (("success", "merged"), ("pending", "pending"), ("failure", "failure")):
            gh = FakeGitHubPR(check)
            self.assertEqual(o.try_merge(gh, CFG["report"], lambda m: None), want)
            self.assertEqual(bool(gh.calls), want == "merged")

    def test_never_merges_outside_reports(self):
        gh = FakeGitHubPR(files=["reports/latest.md", "infrastructure/x.yaml"])
        self.assertEqual(o.try_merge(gh, CFG["report"], lambda m: None), "refused")
        self.assertEqual(gh.calls, [])


RS = "infrastructure/arc-runners/runner-sets.yaml"
RUNNER_SETS = ("a:\n  maxRunners: 2\n  minRunners: 0\n  x: 'maxRunners: 9'\nb:\n    maxRunners: 4 # heavy\n"
               "    minRunners: 0\nc:\n  maxRunners: 0\n")


class Killswitch(unittest.TestCase):
    GIB = 2**30

    def hits(self, root, cfg=CFG):
        fx = dict(FIXTURE)
        fx["/api/v1/nodes/karnataka/proxy/stats/summary"] = {
            "node": {"fs": {"capacityBytes": 100 * self.GIB, "usedBytes": root * self.GIB}}, "pods": []}
        fx["/api/v1/persistentvolumeclaims"] = []
        ob = o.Observer(FakeKube(fx), cfg, FakeState(), NOW)
        ob.c_disk()
        return ob

    def test_fires_at_90_not_89(self):
        self.assertEqual(self.hits(89).killswitch_hits, [])
        self.assertEqual(self.hits(90).killswitch_hits, [("karnataka", "root", 90)])

    def test_off_switch_and_removed_threshold(self):
        cfg = json.loads(json.dumps(CFG))
        cfg["disk"]["killswitch_enabled"] = False
        self.assertEqual(self.hits(95, cfg).killswitch_hits, [])
        cfg["disk"]["killswitch_enabled"] = True
        del cfg["disk"]["killswitch_pct"]
        ob = self.hits(95, cfg)
        self.assertEqual(ob.killswitch_hits, [])
        self.assertIn("Alert only", ob.findings[0].evidence[0])

    def test_finding_says_fired(self):
        self.assertIn("Kill-switch fired", self.hits(91).findings[0].evidence[0])
        self.assertNotIn("Kill-switch fired", self.hits(85).findings[0].evidence[0])

    def test_rewrite_only_maxrunners(self):
        out = o.zero_max_runners(RUNNER_SETS)
        self.assertEqual(out, RUNNER_SETS.replace("maxRunners: 2", "maxRunners: 0").replace("maxRunners: 4", "maxRunners: 0"))
        self.assertIn("x: 'maxRunners: 9'", out)
        self.assertEqual(o.zero_max_runners(out), out)

    def test_guard(self):
        g = o.killswitch_guard(CFG["disk"])
        good = "@@ -1,3 +1,3 @@\n ctx\n-  maxRunners: 2\n+  maxRunners: 0\n"
        self.assertTrue(g({RS: good}))
        self.assertFalse(g({RS: good, "reports/latest.md": "x"}))
        self.assertFalse(g({"clusters/x.yaml": good}))
        self.assertFalse(g({RS: good + "-  minRunners: 0\n+  minRunners: 1\n"}))
        self.assertFalse(g({RS: "@@\n-  maxRunners: 2\n+  maxRunners: 3\n"}))
        self.assertFalse(g({RS: "@@\n ctx\n"}))
        # Each removed line needs its own `maxRunners: 0` in the same place.
        self.assertFalse(g({RS: "@@ -1,3 +1,2 @@\n-  maxRunners: 2\n"}))
        self.assertFalse(g({RS: "@@ -1,3 +1,2 @@\n-  maxRunners: 0\n"}))
        self.assertFalse(g({RS: "@@\n+  maxRunners: 0\n"}))
        self.assertFalse(g({RS: good + "@@ -9,3 +9,2 @@\n ctx\n-  maxRunners: 4\n"}))
        self.assertFalse(g({RS: "@@\n-  maxRunners: 2\n ctx\n+  maxRunners: 0\n"}))
        self.assertTrue(g({RS: good + "@@ -9,3 +9,3 @@\n ctx\n-  maxRunners: 4\n+  maxRunners: 0\n"}))
        # The API's patches have no ---/+++ file headers: such lines are changes.
        for line in ("----", "---- # doc", "+---", "---x: 1", "+++x: 1", "+++ b/x", "-", "+"):
            with self.subTest(line=line):
                self.assertFalse(g({RS: good + "@@ -9,3 +9,3 @@\n ctx\n" + line + "\n ctx\n"}))
        self.assertTrue(g({RS: "@@ -1,2 +1,2 @@\n ctx\n-  maxRunners: 2\n\\ No newline at end of file\n"
                               "+  maxRunners: 0\n\\ No newline at end of file"}))


class KsGitHub(FakeGitHubPR):
    def __init__(self, pr=False, text=RUNNER_SETS, patch="@@\n-  maxRunners: 2\n+  maxRunners: 0\n", **k):
        super().__init__(files=[RS], **k)
        self.pr, self.text, self.patch, self.written = pr, text, patch, []

    def open_pr(self, repo, branch):
        return super().open_pr(repo, branch) if self.pr else None

    def pr_patches(self, repo, num):
        return {RS: self.patch}

    def read_file(self, repo, path, ref):
        return self.text

    def commit_files(self, repo, base, files, message):
        self.written.append(files)
        return "sha", True

    def force_branch(self, repo, branch, sha):
        self.calls.append(("FORCE", branch))

    def call(self, method, path, body=None):
        self.calls.append((method, path))
        if method == "POST" and path.endswith("/pulls"):
            self.pr = True
        return {"number": 9, "html_url": "u"}, ""


class KsRun(unittest.TestCase):
    def obs(self, hit=True):
        ob = o.Observer(FakeKube(), CFG, FakeState(), NOW)
        ob.killswitch_hits = [("karnataka", "root", 91)] if hit else []
        return ob

    def test_opens_and_merges(self):
        gh = KsGitHub()
        self.assertEqual(o.run_killswitch(gh, CFG, self.obs(), lambda m: None), "merged")
        self.assertEqual(list(gh.written[0]), [RS])
        self.assertNotIn("maxRunners: 2", gh.written[0][RS])
        self.assertIn(("POST", "/repos/tuna-os/cluster/pulls"), gh.calls)

    def test_no_hit_no_pr(self):
        gh = KsGitHub()
        self.assertIsNone(o.run_killswitch(gh, CFG, self.obs(False), lambda m: None))
        self.assertEqual(gh.calls, [])

    def test_no_duplicate_when_open_or_already_zero(self):
        gh = KsGitHub(pr=True)
        o.run_killswitch(gh, CFG, self.obs(), lambda m: None)
        self.assertEqual(gh.written, [])
        self.assertNotIn(("POST", "/repos/tuna-os/cluster/pulls"), gh.calls)
        gh = KsGitHub(text=o.zero_max_runners(RUNNER_SETS))
        self.assertEqual(o.run_killswitch(gh, CFG, self.obs(), lambda m: None), "unchanged")
        self.assertEqual(gh.calls, [])

    def test_refuses_other_line_changes(self):
        gh = KsGitHub(pr=True, patch="@@\n-  minRunners: 0\n+  minRunners: 1\n")
        self.assertEqual(o.run_killswitch(gh, CFG, self.obs(False), lambda m: None), "refused")
        self.assertNotIn("PUT", [c[0] for c in gh.calls])

    def test_disabled_does_nothing(self):
        cfg = json.loads(json.dumps(CFG))
        cfg["disk"]["killswitch_enabled"] = False
        gh = KsGitHub(pr=True)
        self.assertIsNone(o.run_killswitch(gh, cfg, self.obs(), lambda m: None))
        self.assertEqual(gh.calls, [])


# ----------------------------------------------------------- run comments

SHA = "0123456789abcdef0123456789abcdef01234567"
RUNS = "/apis/tekton.dev/v1/namespaces/pac-tuna-os/pipelineruns"
LOG = """==> GTK4
target slot 1 is over 40 GB; emptying it
target slot 1
3 of 7 paths are unchanged since this target directory's last build
target slot 5
@someone [click](http://evil.example)
==> disk I/O at end: rbytes=999 MB wbytes=999 MB
==> disk I/O at end: rbytes=12 MB wbytes=345 MB
"""


def _prun(name="gtk-office-suite-test-abcde", done="2026-12-19T22:00:00Z", status="True", repo="gtk-office-suite"):
    lab = {"pipelinesascode.tekton.dev/url-org": "tuna-os", "pipelinesascode.tekton.dev/url-repository": repo,
           "pipelinesascode.tekton.dev/original-prname": "gtk-office-suite-test",
           "pipelinesascode.tekton.dev/pull-request": "42", "pipelinesascode.tekton.dev/sha": SHA}
    return {"metadata": {"name": name, "labels": lab},
            "status": {"completionTime": done, "conditions": [{"type": "Succeeded", "status": status}],
                       "childReferences": [{"kind": "TaskRun", "name": name + "-test", "pipelineTaskName": "test"}]}}


class LogKube(FakeKube):
    def __init__(self, runs, log=LOG):
        fx = {RUNS: runs}
        for r in runs:
            n = r["metadata"]["name"]
            fx["/apis/tekton.dev/v1/namespaces/pac-tuna-os/taskruns/%s-test" % n] = {"status": {"podName": n + "-pod"}}
        super().__init__(fx)
        self.log = log

    def get(self, path, raw=False):
        if "/log?" in path:
            if self.log is None:
                raise RuntimeError("404 pod not found")
            return self.log
        return super().get(path)


class CommentGitHub:
    def __init__(self, comments=()):
        self.existing, self.writes = list(comments), []

    def login(self):
        return "observer"

    def comments(self, repo, num):
        return self.existing

    def comment(self, repo, num, body):
        self.writes.append(("create", repo, num, body))

    def edit_comment(self, repo, cid, body):
        self.writes.append(("edit", repo, cid, body))


class RunComments(unittest.TestCase):
    def post(self, runs=None, gh=None, st=None, log=LOG, dry=False):
        gh, st = gh or CommentGitHub(), st or FakeState()
        o.run_comments(gh, CFG, LogKube([_prun()] if runs is None else runs, log), st, NOW, dry, lambda m: None)
        return gh, st

    def test_creates_one_comment_from_matched_values_only(self):
        gh, _ = self.post()
        [(verb, repo, num, body)] = gh.writes
        self.assertEqual((verb, repo, num), ("create", "tuna-os/gtk-office-suite", 42))
        for want in ("gtk-office-suite-test-abcde", SHA, "rbytes=12 MB wbytes=345 MB", "target slot 1\n",
                     "3 of 7 paths are unchanged"):
            self.assertIn(want, body)
        for bad in ("999", "slot 5", "40 GB", "someone", "evil"):
            self.assertNotIn(bad, body)

    def test_busy_slots_and_free_text_around_a_line(self):
        log = ("all target slots busy; building in a private target directory\n"
               "==> disk I/O at end: rbytes=1 MB wbytes=2 MB @someone\n")
        [(_, _, _, body)] = self.post(log=log)[0].writes
        self.assertIn("all target slots busy", body)
        self.assertNotIn("someone", body)
        self.assertNotIn("rbytes=1", body)

    def test_every_written_by_line_is_reported_without_adjacent_text(self):
        head = ("==> written by cargo build: 1200 MB\n"
                "written by clippy: 3 MB\n"
                "written by evil: 7 MB @someone\n"
                "see written by prose: 8 MB\n"
                "written by @someone: 9 MB\n"
                "written by ```: 9 MB\n"
                "written by %s: 9 MB\n" % ("x" * 41))
        # the tail overlaps the head in a short log and has what a long one cut off
        tail = "written by clippy: 3 MB\nwritten by test (gtk4): 45 MB\n"
        self.assertEqual(o.run_log_lines(head, tail)[3:], [
            "written by cargo build: 1200 MB", "written by clippy: 3 MB", "written by test (gtk4): 45 MB"])
        [(_, _, _, body)] = self.post(log=head + tail)[0].writes
        self.assertIn("written by cargo build: 1200 MB\n", body)
        self.assertNotIn("someone", body)

    def test_written_by_lines_are_bounded(self):
        lines = o.run_log_lines("".join("written by p%d: 1 MB\n" % i for i in range(500)), "")[3:]
        self.assertEqual(len(lines), o.WRITTEN_MAX + 1)
        self.assertEqual(lines[-1], "(more written-by phases not shown)")
        self.assertEqual(o.run_log_lines("", "")[3:], ["(no written-by line in the log)"])

    def test_large_many_line_log_stays_within_memory(self):
        # pull request code writes the log: many short lines must not cost a
        # string (or a match) each; one non-BMP character makes the text wide
        disk = "==> disk I/O at end: rbytes=%d MB wbytes=2 MB\n"
        log = "\U0001F41D\ntarget slot 1\n" + "xx\n" * 200000 + "".join(disk % i + "written by p%d: 1 MB\n" % i for i in range(20000))
        tracemalloc.start()
        try:
            lines = o.run_log_lines(log, log)
            peak = tracemalloc.get_traced_memory()[1]
        finally:
            tracemalloc.stop()
        self.assertEqual(lines[:2], ["==> disk I/O at end: rbytes=19999 MB wbytes=2 MB", "target slot 1"])
        self.assertLess(peak, 2**20)

    def test_comment_pages_are_read_only_until_the_marked_one(self):
        class Paged(o.GitHub):
            pages = 0

            def call(self, method, path, body=None):
                self.pages += 1
                return [{"id": self.pages}], '<https://api.github.com/next>; rel="next"' if self.pages < 3 else ""

        gh = Paged(None)
        self.assertEqual(next(x for x in gh.comments("tuna-os/gtk-office-suite", 42) if x["id"] == 1), {"id": 1})
        self.assertEqual(gh.pages, 1)

    def test_reported_run_is_not_reposted_and_newer_run_updates(self):
        gh, st = self.post()
        mine = {"id": 7, "user": {"login": "observer"}, "body": gh.writes[0][3]}
        self.assertEqual(self.post(gh=CommentGitHub([mine]), st=st)[0].writes, [])
        newer = _prun("gtk-office-suite-test-fghij", "2026-12-19T22:10:00Z")
        [(verb, _, cid, body)] = self.post([_prun(), newer], CommentGitHub([mine]), st)[0].writes
        self.assertEqual((verb, cid), ("edit", 7))
        self.assertIn("fghij", body)
        # the newer run was pruned: the older one must not come back
        self.assertEqual(self.post([_prun()], CommentGitHub([mine]), st)[0].writes, [])

    def test_someone_elses_marked_comment_is_left_alone(self):
        theirs = {"id": 3, "user": {"login": "stranger"}, "body": o.RUN_MARKER % "gtk-office-suite-test"}
        self.assertEqual(self.post(gh=CommentGitHub([theirs]))[0].writes[0][0], "create")

    def test_dry_run_writes_nothing(self):
        gh, st = self.post(dry=True)
        self.assertEqual(gh.writes, [])
        self.assertFalse(st.data.get("run_comments"))

    def test_only_successful_runs_of_the_configured_repo(self):
        for run_ in (_prun(status="False"), _prun(status="Unknown"), _prun(repo="other")):
            self.assertEqual(self.post([run_])[0].writes, [])

    def test_unreadable_log_is_retried(self):
        gh, st = self.post(log=None)
        self.assertEqual(gh.writes, [])
        self.assertEqual(len(self.post(st=st)[0].writes), 1)


# ------------------------------------------- mutation-testing pins (infrastructure/cluster-observer/mutation.sh)
# These pin the redaction helpers and the create / refresh / close decisions
# of reconcile() down to the exact output, so a changed constant, comparison
# or string is caught by `sh infrastructure/cluster-observer/mutation.sh`.

class RedactPins(unittest.TestCase):
    def test_redact_replaces_each_secret_shape(self):
        R = "[redacted]"
        for text, want in (
                ("ghp_" + "a" * 20, R),
                ("ghp_" + "a" * 19, "ghp_" + "a" * 19),
                ("gho_" + "b" * 20 + " ghu_" + "c" * 20 + " ghs_" + "d" * 20 + " ghr_" + "e" * 20, " ".join([R] * 4)),
                ("ghx_" + "a" * 20, "ghx_" + "a" * 20),
                ("github_pat_" + "A1_" * 7, R),
                ("github_pat_" + "a" * 19, "github_pat_" + "a" * 19),
                ("password=hunter22", R),
                ("Authorization: Bearer abcdef123", "Authorization: " + R),
                ("passwd hunter22", R),
                ("API-KEY=abcdefgh", R),
                ("api_key: abcdefgh", R),
                ("SECRET: sixsix", R),
                ("token: abc123", R),
                ("token: abc12", "token: abc12"),
                ("secret=abcde", "secret=abcde"),
                ("AKIA" + "A" * 16, R),
                ("AKIA" + "A" * 15, "AKIA" + "A" * 15),
                ("-----BEGIN RSA PRIVATE KEY-----", R),
                ("-----BEGIN PRIVATE KEY-----", R),
                ("mail a.b+c@d-e.io now", "mail " + R + " now"),
                ("x@y.z", "x@y.z"),
                ("https://user:pw@host/p", R + "host/p"),
                ("http://u:p@h", R + "h"),
                ("https://host/a@b", "https://host/a@b"),
                ("https://a:https://b:c@x@h", R + "h"),
                ("", ""),
                ("--- FAIL: TestFoo (0.01s)", "--- FAIL: TestFoo (0.01s)")):
            with self.subTest(text):
                self.assertEqual(o.redact(text), want)

    def test_redact_handles_several_secrets_in_one_line(self):
        self.assertEqual(o.redact("a@b.io ghp_" + "z" * 20 + " ok"), "[redacted] [redacted] ok")

    def test_short(self):
        self.assertEqual(o.short("a" * 300), "a" * 300)
        self.assertEqual(o.short("a" * 301), "a" * 299 + "…")
        self.assertEqual(o.short("a" * 50, 10), "a" * 9 + "…")
        self.assertEqual(o.short("a" * 10, 10), "a" * 10)
        self.assertEqual(o.short("\x1b[31mred\x1b[0m `x` "), "red 'x'")
        self.assertEqual(o.short(12), "12")
        self.assertEqual(o.short("  x  "), "x")

    def test_scrub_without_private_names_only_redacts(self):
        self.assertEqual(o.scrub({"a": ["life ghp_" + "a" * 20, 3, None]}, []), {"a": ["life [redacted]", 3, None]})

    def test_scrub_keeps_non_string_keys_and_values(self):
        self.assertEqual(o.scrub({1: "life", "k": 2.5, ("t",): True}, ["life"]), {1: "[private]", "k": 2.5, ("t",): True})

    def test_scrub_prefers_the_longest_name(self):
        self.assertEqual(o.scrub("a.b and a", ["a", "a.b"]), "[private] and [private]")
        self.assertEqual(o.scrub("a.b", ["a.b", "a"]), "[private]")

    def test_scrub_redacts_keys_and_nested_values(self):
        out = o.scrub({"ops@example.org": {"x": ["token: abc123"]}}, ["life"])
        self.assertEqual(out, {"[redacted]": {"x": ["[redacted]"]}})


class OrderPins(unittest.TestCase):
    def test_priority(self):
        self.assertEqual(o.priority("pac-red/a/b"), 0)
        self.assertEqual(o.priority("flux/x"), 3)
        self.assertEqual(o.priority("flux"), 3)
        self.assertEqual(o.priority("node-cpu/n"), len(o.PRIORITY) - 1)
        self.assertEqual(o.priority("unknown/x"), len(o.PRIORITY))
        self.assertEqual(o.priority("pac-red"), 0)

    def test_collector_of(self):
        for fp, want in (("pod-stuck/a/b", "pods"), ("oom/a", "pods"), ("restarts/a", "pods"),
                         ("pac-push-red/o/r/p/main", "pac-red"), ("pac-red/o/r/p", "pac-red"),
                         ("node-restart/n", "nodes"), ("node-condition/n", "nodes"),
                         ("pac-queue/ns", "pac-queue"), ("quota/ns/q", "quota"), ("flux", "flux")):
            with self.subTest(fp):
                self.assertEqual(o.collector_of(fp), want)

    def test_evidence_digest(self):
        def f(title="t", ev=("e1", "e2")):
            return o.Finding("a/b", title, "r", list(ev), "d")
        d = o.evidence_digest(f())
        self.assertRegex(d, r"^[0-9a-f]{12}$")
        self.assertEqual(d, o.evidence_digest(f()))
        self.assertNotEqual(d, o.evidence_digest(f(title="u")))
        self.assertNotEqual(d, o.evidence_digest(f(ev=("e1", "e3"))))
        self.assertNotEqual(d, o.evidence_digest(f(ev=("e1",))))
        self.assertEqual(o.evidence_digest(o.Finding("other", "t", "other", ["e1", "e2"], "x")), d)  # fp, repo, done_when do not count


class RecGitHub:
    """A GitHub fake that records every argument reconcile() passes."""

    def __init__(self, issues=None, no_create_result=False, label_error=None):
        self.list = issues or {}
        self.issue_calls, self.calls, self.labels = [], [], []
        self.no_create_result, self.label_error = no_create_result, label_error

    def issues(self, repo, label, since):
        self.issue_calls.append((repo, label, since))
        v = self.list.get(repo, [])
        if isinstance(v, Exception):
            raise v
        return v

    def create(self, repo, title, body, labels):
        self.calls.append(("create", repo, title, body, list(labels)))
        return None if self.no_create_result else {"number": 100 + len(self.calls)}

    def edit(self, repo, num, **f):
        self.calls.append(("edit", repo, num, f))

    def comment(self, repo, num, body):
        self.calls.append(("comment", repo, num, body))

    def ensure_label(self, repo, name, color, desc):
        self.labels.append((repo, name, color, desc))
        if self.label_error:
            raise self.label_error


CLUSTER = "tuna-os/cluster"
APP = "tuna-os/app"
FIRST = "2026-12-01T00:00:00Z"
NOW_ISO = "2026-12-19T22:30:00Z"


def _issue(n, fp, state="open", closed_at=None, title="t", body=True):
    return {"number": n, "title": title, "state": state, "closed_at": closed_at,
            "body": ("x\n" + o.MARKER % fp) if body else None}


def _finding(fp="pac-queue/ns", repo=CLUSTER, title="title"):
    return o.Finding(fp, title, repo, ["ev"], "done")


def _cfg(**github):
    cfg = copy.deepcopy(CFG)
    cfg["github"].update(github)
    return cfg


def _rec(gh, findings, state=None, ok=None, cfg=None, dry=False, links=None):
    state = state or FakeState()
    if ok is None:
        ok = {o.collector_of(f.fp) for f in findings} | {"pac-queue", "pods"}
    acts = o.reconcile(gh, findings, state, ok, cfg or CFG, NOW, dry, links)
    return acts, state


class ReconcilePins(unittest.TestCase):
    def test_lists_issues_of_every_known_repo_for_the_last_seven_days(self):
        st = FakeState()
        st.data["repos"] = ["x/old"]
        gh = RecGitHub({"x/old": [_issue(3, "gone/x")]})
        _rec(gh, [_finding(repo=APP)], st, ok=set())
        self.assertEqual(gh.issue_calls, [(r, "cluster-observer", NOW - dt.timedelta(days=7))
                                          for r in ("tuna-os/app", CLUSTER, "x/old")])
        self.assertEqual(st.data["repos"], ["tuna-os/app", CLUSTER, "x/old"])

    def test_repos_in_state_drop_out_without_an_issue_or_finding(self):
        st = FakeState()
        st.data["repos"] = ["x/old"]
        _rec(RecGitHub(), [], st)
        self.assertEqual(st.data["repos"], [CLUSTER])

    def test_unmarked_issue_is_skipped_and_the_next_is_read(self):
        gh = RecGitHub({CLUSTER: [_issue(1, "x", body=False), {"number": 2, "state": "open", "body": "no marker"},
                                  _issue(7, "pac-queue/ns")]})
        acts, _ = _rec(gh, [_finding()])
        self.assertEqual([a[:3] for a in acts], [("update", CLUSTER, "#7 title")])

    def test_unreadable_repo_reports_the_http_code_and_no_writes(self):
        gh = RecGitHub({CLUSTER: o.urllib.error.HTTPError("u", 502, "bad", {}, None)})
        acts, _ = _rec(gh, [_finding()])
        self.assertEqual(acts, [("error", CLUSTER, "list issues: 502; no writes to this repo this run"),
                                ("skipped", CLUSTER, "title (issues unreadable)")])
        self.assertEqual((gh.calls, gh.labels), ([], []))

    def test_unreadable_repo_without_a_code_reports_the_error(self):
        gh = RecGitHub({CLUSTER: o.urllib.error.URLError("down")})
        acts, _ = _rec(gh, [])
        self.assertEqual(acts, [("error", CLUSTER, "list issues: %s; no writes to this repo this run" % gh.list[CLUSTER])])

    def test_unreadable_repo_does_not_stop_the_other_repos(self):
        gh = RecGitHub({CLUSTER: o.urllib.error.URLError("down")})
        acts, _ = _rec(gh, [_finding("pac-red/a", CLUSTER), _finding("pod-stuck/b", APP)])
        self.assertEqual([c[:3] for c in gh.calls], [("create", APP, "title")])
        self.assertIn(("skipped", CLUSTER, "title (issues unreadable)"), acts)

    def test_creates_labels_only_where_an_issue_will_be_created(self):
        gh = RecGitHub({CLUSTER: [_issue(7, "pac-queue/ns")]})
        _rec(gh, [_finding("pac-queue/ns", CLUSTER), _finding("pod-stuck/b", APP)])
        self.assertEqual(gh.labels, [
            (APP, "cluster-observer", "0e8a16", o.LABEL_META["cluster-observer"][1]),
            (APP, "stage/010-actionable", "c5def5", "hive-lite: ready to be worked"),
            (APP, "hive-lite/actionable", "c5def5", "hive-lite: ready to be worked")])

    def test_unknown_label_gets_the_default_colour(self):
        gh = RecGitHub()
        _rec(gh, [_finding()], cfg=_cfg(labels=["extra"]))
        self.assertEqual(gh.labels[-1], (CLUSTER, "extra", "ededed", ""))
        self.assertEqual(gh.calls[0][4], ["cluster-observer", "extra"])

    def test_label_failure_is_reported_and_issue_is_still_created(self):
        gh = RecGitHub(label_error=o.urllib.error.HTTPError("u", 403, "no", {}, None))
        acts, _ = _rec(gh, [_finding()])
        self.assertEqual([a[:3] for a in acts if a[0] == "error"],
                         [("error", CLUSTER, "label %s: HTTP 403" % n) for n in ("cluster-observer", "stage/010-actionable", "hive-lite/actionable")])
        self.assertEqual(gh.calls[0][0], "create")

    def test_dry_run_creates_no_labels_and_no_state(self):
        gh = RecGitHub()
        links = {}
        acts, st = _rec(gh, [_finding()], dry=True, links=links)
        self.assertEqual((gh.labels, gh.calls, links), ([], [], {}))
        self.assertEqual(acts, [("create", CLUSTER, "title", o.render_body(_finding(), NOW_ISO, NOW))])
        self.assertNotIn("digest", st.data)

    def test_findings_are_handled_by_priority_then_name(self):
        gh = RecGitHub()
        _rec(gh, [_finding("node-cpu/a"), _finding("pac-red/b"), _finding("pac-red/a"), _finding("zzz/a")])
        self.assertEqual([c[3].split("`")[1] for c in gh.calls], ["pac-red/a", "pac-red/b", "node-cpu/a", "zzz/a"])

    def test_create_files_the_issue_and_records_it(self):
        gh, links = RecGitHub(), {}
        f = _finding()
        acts, st = _rec(gh, [f], links=links)
        body = o.render_body(f, NOW_ISO, NOW)
        self.assertEqual(gh.calls, [("create", CLUSTER, "title", body, ["cluster-observer", "stage/010-actionable", "hive-lite/actionable"])])
        self.assertEqual(acts, [("create", CLUSTER, "title", body)])
        self.assertEqual(links, {f.fp: (CLUSTER, 101)})
        self.assertEqual(st.data["first_seen"], {f.fp: NOW_ISO})
        self.assertEqual(st.data["digest"], {f.fp: o.evidence_digest(f)})

    def test_create_without_a_result_records_no_link(self):
        links = {}
        _, st = _rec(RecGitHub(no_create_result=True), [_finding()], links=links)
        self.assertEqual(links, {})
        self.assertEqual(st.data["digest"], {"pac-queue/ns": o.evidence_digest(_finding())})

    def test_create_keeps_the_first_seen_time(self):
        st = FakeState()
        st.data["first_seen"]["pac-queue/ns"] = FIRST
        gh = RecGitHub()
        _rec(gh, [_finding()], st)
        self.assertIn("First seen: %s ·" % FIRST, gh.calls[0][3])
        self.assertEqual(st.data["first_seen"]["pac-queue/ns"], FIRST)

    def test_create_links_a_recently_closed_issue_of_the_same_repo(self):
        gh = RecGitHub({CLUSTER: [_issue(5, "pac-queue/ns", "closed", "2026-12-10T00:00:00Z"),
                                  _issue(9, "other/x", "closed", "2026-12-18T00:00:00Z")]})
        _rec(gh, [_finding()])
        self.assertIn("Previously reported in #5 (closed 2026-12-10T00:00:00Z): the signal came back.", gh.calls[0][3])

    def test_create_links_the_newest_closed_issue_in_either_order(self):
        old = _issue(5, "pac-queue/ns", "closed", "2026-12-10T00:00:00Z")
        new = _issue(6, "pac-queue/ns", "closed", "2026-12-12T00:00:00Z")
        for issues in ([old, new], [new, old]):
            gh = RecGitHub({CLUSTER: issues})
            _rec(gh, [_finding()])
            self.assertIn("Previously reported in #6 (closed 2026-12-12T00:00:00Z)", gh.calls[0][3])

    def test_create_links_the_first_of_two_issues_closed_at_the_same_time(self):
        gh = RecGitHub({CLUSTER: [_issue(5, "pac-queue/ns", "closed", "2026-12-10T00:00:00Z"),
                                  _issue(6, "pac-queue/ns", "closed", "2026-12-10T00:00:00Z")]})
        _rec(gh, [_finding()])
        self.assertIn("Previously reported in #5 ", gh.calls[0][3])

    def test_closed_issue_without_a_close_time_is_ignored(self):
        gh = RecGitHub({CLUSTER: [_issue(5, "pac-queue/ns", "closed", None)]})
        _rec(gh, [_finding()])
        self.assertNotIn("Previously reported", gh.calls[0][3])

    def test_create_does_not_link_a_closed_issue_of_another_repo(self):
        gh = RecGitHub({CLUSTER: [_issue(5, "pod-stuck/x", "closed", "2026-12-10T00:00:00Z")]})
        _rec(gh, [_finding("pod-stuck/x", APP)])
        self.assertNotIn("Previously reported", gh.calls[0][3])

    def test_cap_defers_the_rest_and_still_refreshes_open_issues(self):
        gh = RecGitHub({CLUSTER: [_issue(7, "node-cpu/z", title="old")]})
        fs = [_finding("pac-red/a"), _finding("pac-red/b"), _finding("node-cpu/z", title="new")]
        acts, st = _rec(gh, fs, cfg=_cfg(max_new_issues_per_run=1))
        self.assertEqual([c[:3] for c in gh.calls], [("create", CLUSTER, "title"), ("edit", CLUSTER, 7)])
        self.assertEqual(acts[1], ("deferred", CLUSTER, "title (max_new_issues_per_run reached)"))
        self.assertEqual(len(acts), 3)
        self.assertNotIn("pac-red/b", st.data["digest"])

    def test_open_issue_is_refreshed_with_the_new_body(self):
        gh, links = RecGitHub({CLUSTER: [_issue(7, "pac-queue/ns")]}), {}
        f = _finding()
        st = FakeState()
        st.data["first_seen"][f.fp] = FIRST
        acts, st = _rec(gh, [f], st, links=links)
        body = o.render_body(f, FIRST, NOW)
        self.assertEqual(gh.calls, [("edit", CLUSTER, 7, {"body": body})])
        self.assertEqual(acts, [("update", CLUSTER, "#7 title", body)])
        self.assertEqual(links, {f.fp: (CLUSTER, 7)})
        self.assertEqual(st.data["digest"], {f.fp: o.evidence_digest(f)})

    def test_open_issue_with_the_same_evidence_is_left_alone(self):
        f = _finding()
        st = FakeState()
        st.data["digest"] = {f.fp: o.evidence_digest(f)}
        gh = RecGitHub({CLUSTER: [_issue(7, f.fp)]})
        links = {}
        acts, _ = _rec(gh, [f, _finding("zzz/last")], st, links=links)
        self.assertEqual(acts[0], ("unchanged", CLUSTER, "#7 title"))
        self.assertEqual(links[f.fp], (CLUSTER, 7))
        self.assertEqual([c[0] for c in gh.calls], ["create"])  # the next finding is still handled

    def test_dry_run_refresh_writes_nothing(self):
        gh = RecGitHub({CLUSTER: [_issue(7, "pac-queue/ns")]})
        acts, st = _rec(gh, [_finding()], dry=True)
        self.assertEqual(gh.calls, [])
        self.assertEqual(acts[0][:3], ("update", CLUSTER, "#7 title"))
        self.assertNotIn(_finding().fp, st.data.get("digest", {}))

    def test_present_finding_resets_its_clear_streak(self):
        st = FakeState()
        st.data["clear"] = {"pac-queue/ns": 1}
        _rec(RecGitHub({CLUSTER: [_issue(7, "pac-queue/ns")]}), [_finding()], st)
        self.assertEqual(st.data["clear"], {})

    def test_clear_issue_counts_runs_before_closing(self):
        cfg = _cfg(close_after_clear_runs=3)
        gh = RecGitHub({CLUSTER: [_issue(7, "pac-queue/a"), _issue(8, "pac-queue/b")]})
        st = FakeState()
        acts, _ = _rec(gh, [], st, cfg=cfg)
        self.assertEqual(acts, [("clearing", CLUSTER, "#7 clear 1/3"), ("clearing", CLUSTER, "#8 clear 1/3")])
        acts, _ = _rec(gh, [], st, cfg=cfg)
        self.assertEqual(acts, [("clearing", CLUSTER, "#7 clear 2/3"), ("clearing", CLUSTER, "#8 clear 2/3")])
        self.assertEqual((gh.calls, st.data["clear"]), ([], {"pac-queue/a": 2, "pac-queue/b": 2}))

    def test_issue_of_a_collector_that_failed_is_held_and_the_next_is_read(self):
        gh = RecGitHub({CLUSTER: [_issue(7, "pods-x/a"), _issue(8, "pac-queue/b")]})
        gh.list[CLUSTER][0]["body"] = "x\n" + o.MARKER % "pod-stuck/a"
        st = FakeState()
        acts, _ = _rec(gh, [], st, ok={"pac-queue"}, cfg=_cfg(close_after_clear_runs=3))
        self.assertEqual(acts, [("clearing", CLUSTER, "#8 clear 1/3"),
                                ("hold", CLUSTER, "#7: collector did not run cleanly, clear streak not advanced")])
        self.assertEqual(st.data["clear"], {"pac-queue/b": 1})

    def test_hold_does_not_stop_later_issues_from_closing(self):
        gh = RecGitHub({CLUSTER: [_issue(7, "pac-queue/a"), _issue(8, "pod-stuck/b")]})
        st = FakeState()
        st.data["clear"] = {"pod-stuck/b": 1}
        acts, _ = _rec(gh, [], st, ok={"pods"})
        self.assertEqual([a[0] for a in acts], ["hold", "close"])

    def test_issue_closes_after_the_configured_clear_runs(self):
        fp = "pac-queue/ns"
        st = FakeState()
        st.data["clear"] = {fp: 1}
        st.data["first_seen"] = {fp: FIRST}
        st.data["digest"] = {fp: "abc"}
        gh = RecGitHub({CLUSTER: [_issue(7, fp, title="the title")]})
        acts, _ = _rec(gh, [], st)
        self.assertEqual(acts, [("close", CLUSTER, "#7 the title")])
        self.assertEqual(gh.calls, [
            ("comment", CLUSTER, 7, "cluster-observer: the signal `%s` has been clear for 2 consecutive runs (as of %s). Closing. "
                                    "If it comes back, a new issue will link here." % (fp, NOW_ISO)),
            ("edit", CLUSTER, 7, {"state": "closed", "state_reason": "completed"})])
        self.assertEqual((st.data["clear"], st.data["first_seen"], st.data["digest"]), ({}, {}, {}))

    def test_dry_run_close_writes_nothing(self):
        st = FakeState()
        st.data["clear"] = {"pac-queue/ns": 1}
        gh = RecGitHub({CLUSTER: [_issue(7, "pac-queue/ns")]})
        acts, _ = _rec(gh, [], st, dry=True)
        self.assertEqual((gh.calls, [a[0] for a in acts]), ([], ["close"]))

    def test_state_of_gone_signals_is_forgotten_and_the_rest_kept(self):
        st = FakeState()
        for k in ("clear", "first_seen", "digest"):
            st.data[k] = {"gone/x": 1, "pac-queue/open": 1, "pod-stuck/live": 1}
        gh = RecGitHub({CLUSTER: [_issue(7, "pac-queue/open"), _issue(8, "pod-stuck/live")]})
        _rec(gh, [_finding("pod-stuck/live")], st, ok={"pac-queue", "pods"}, cfg=_cfg(close_after_clear_runs=5))
        self.assertEqual(st.data["clear"], {"pac-queue/open": 2})
        self.assertEqual(sorted(st.data["first_seen"]), ["pac-queue/open", "pod-stuck/live"])
        self.assertEqual(sorted(st.data["digest"]), ["pac-queue/open", "pod-stuck/live"])

    def test_links_dict_passed_in_is_filled(self):
        links = {"keep": (APP, 1)}
        _rec(RecGitHub(), [_finding()], links=links)
        self.assertEqual(links, {"keep": (APP, 1), "pac-queue/ns": (CLUSTER, 101)})

    def test_without_links_argument_reconcile_still_runs(self):
        acts, _ = _rec(RecGitHub(), [_finding()])
        self.assertEqual(acts[0][0], "create")


    def test_an_open_issue_does_not_stop_the_next_finding(self):
        gh = RecGitHub({CLUSTER: [_issue(7, "pac-red/a")]})
        _rec(gh, [_finding("pac-red/a"), _finding("pac-red/b")])
        self.assertEqual([c[0] for c in gh.calls], ["edit", "create"])

    def test_a_present_finding_does_not_stop_clearing_the_next_issue(self):
        gh = RecGitHub({CLUSTER: [_issue(7, "pac-red/a"), _issue(8, "pac-red/b")]})
        st = FakeState()
        st.data["clear"] = {"pac-red/b": 1}
        acts, _ = _rec(gh, [_finding("pac-red/a")], st, ok={"pac-red"})
        self.assertEqual([a[0] for a in acts], ["update", "close"])


class RenderBodyPins(unittest.TestCase):
    def test_body_text(self):
        f = o.Finding("pac-queue/pac-tuna-os", "title", CLUSTER, ["ev1", "ev2"], "done")
        want = "\n".join([
            "**Signal:** `pac-queue/pac-tuna-os`",
            "",
            "**Read first:** the cluster report [`reports/latest.md`, section \"PaC queue\"]"
            "(https://github.com/tuna-os/cluster/blob/main/reports/latest.md#pac-queue) in tuna-os/cluster has "
            "this signal's current numbers in context (`reports/latest.json`: the same data; `reports/daily/`: one per day).",
            "",
            "_Filed by cluster-observer (a read-only CronJob in the `cluster-observer` namespace of the tuna-os k3s cluster; "
            "code and thresholds in [tuna-os/cluster `infrastructure/cluster-observer/`]"
            "(https://github.com/tuna-os/cluster/tree/main/infrastructure/cluster-observer))._",
            "",
            "First seen: " + FIRST + " · Evidence as of: " + NOW_ISO,
            "",
            "## Evidence",
            "",
            "ev1",
            "ev2",
            "",
            "## Done when",
            "",
            "done",
            "",
            "cluster-observer re-checks every 30 minutes and closes this issue itself once the signal has been clear "
            "for two runs. Fix the cause in git (a pull request to this repository); "
            "if a threshold is wrong, change it in `infrastructure/cluster-observer/config.json` of tuna-os/cluster instead.",
            "",
            "<!-- cluster-observer fingerprint: pac-queue/pac-tuna-os -->"])
        self.assertEqual(o.render_body(f, FIRST, NOW), want)

    def test_app_repo_body_names_the_cluster_repo_and_links_the_previous_issue(self):
        f = o.Finding("unknown-signal/x", "title", APP, ["ev"], "done")
        got = o.render_body(f, FIRST, NOW, (5, "2026-12-10T00:00:00Z"))
        self.assertIn("section \"Open findings\"](https://github.com/tuna-os/cluster/blob/main/reports/latest.md#findings)", got)
        self.assertIn("(a pull request to this repository, or to tuna-os/cluster for cluster-side limits); ", got)
        self.assertTrue(got.endswith("\n\nPreviously reported in #5 (closed 2026-12-10T00:00:00Z): the signal came back."
                                     "\n\n<!-- cluster-observer fingerprint: unknown-signal/x -->"))

    def test_each_signal_links_its_report_section(self):
        for prefix, section in o.SECTIONS.items():
            with self.subTest(prefix):
                got = o.render_body(o.Finding(prefix + "/x", "t", CLUSTER, [], "d"), FIRST, NOW)
                self.assertIn("section \"%s\"](%s#%s)" % (o.SECTION_TITLES[section], o.REPORT_URL, section), got)


class ScopePins(unittest.TestCase):
    NO_PREFIXES = {k: v for k, v in CFG.items() if k != "public_namespace_prefixes"}

    def test_cluster_level_is_public(self):
        self.assertIs(o.Observer(None, CFG, FakeState(), NOW).public(None), True)

    def test_prefix_list_is_optional(self):
        ob = o.Observer(None, self.NO_PREFIXES, FakeState(), NOW)
        self.assertTrue(ob.public("pac-tuna-os"))
        self.assertFalse(ob.public("konflux-ui"))

    def test_every_collector_runs_without_a_collectors_key(self):
        cfg = {k: v for k, v in CFG.items() if k != "collectors"}
        ob = o.Observer(FakeKube(), cfg, FakeState(), NOW, host_file=host_file(self, HOST))
        with contextlib.redirect_stderr(io.StringIO()):
            ob.run()
        self.assertEqual(ob.ok | set(ob.errors), set(o.COLLECTORS))

    def test_exactly_the_minimum_of_distinct_prs_is_a_streak(self):
        runs = [run(str(i), "Failed", i % 3, str(i)) for i in range(5)]
        self.assertEqual(o.Observer.red_streak(runs, 5, 3), runs)


# ------------------------------------------- collector decision boundaries

CLUSTER = "tuna-os/cluster"
GIB = 2**30
NS = "pac-tuna-os"
TEKTON = "/apis/tekton.dev/v1/namespaces/%s/"
ORG = "pipelinesascode.tekton.dev/url-org"
REPO = "pipelinesascode.tekton.dev/url-repository"
PRNAME = "pipelinesascode.tekton.dev/original-prname"
TICK = dt.timedelta(seconds=1)


def _ago(**kw):
    return o.iso(NOW - dt.timedelta(**kw))


def _cfg_with(section, **values):
    c = copy.deepcopy(CFG)
    c[section].update(values)
    return c


class PathKube:
    """Answers by path without the query; a value that is an exception is raised."""
    incluster = False

    def __init__(self, paths):
        self.paths, self.asked, self.raw = paths, [], []

    def get(self, path, raw=False):
        self.asked.append(path)
        v = self.paths.get(path, self.paths.get(path.split("?")[0], RuntimeError("404 not found")))
        if isinstance(v, Exception):
            raise v
        if raw:
            self.raw.append(path)
        elif isinstance(v, str):
            return json.loads(v)  # as Kube does: a log is not JSON
        return v

    def items(self, path):
        self.asked.append(path)
        v = self.paths.get(path.split("?")[0], [])
        if isinstance(v, Exception):
            raise v
        return list(v)


class Collect(unittest.TestCase):
    def collect(self, collector, paths, cfg=CFG, state=None, now=NOW, **kw):
        ob = o.Observer(PathKube(paths), cfg, state or FakeState(), now, **kw)
        getattr(ob, collector)()
        return ob

    def found(self, ob):
        for f in ob.findings:  # each must be fileable: reconcile reads all three
            self.assertTrue(f.title and f.evidence and f.done_when, f.fp)
        return [(f.fp, f.repo, f.namespace) for f in ob.findings]


class PacQueueBounds(Collect):
    FP = ("pac-queue/pac-tuna-os", CLUSTER, NS)

    def tr(self, created_s, wait_s=None, status=None, name="t"):
        """A TaskRun created `created_s` seconds ago, first step after `wait_s`."""
        steps = [] if wait_s is None else [{"running": {"startedAt": _ago(seconds=created_s - wait_s)}}]
        status = status or ("Unknown" if wait_s is None else "True")
        return {"metadata": {"name": name, "creationTimestamp": _ago(seconds=created_s)},
                "status": {"steps": steps, "conditions": [{"type": "Succeeded", "status": status}]}}

    def queue(self, runs, **pac):
        runs = [dict(r, metadata=dict(r["metadata"], name="t%d" % i)) for i, r in enumerate(runs)]
        return self.found(self.collect("c_pac_queue", {TEKTON % NS + "taskruns": runs}, _cfg_with("pac", **pac)))

    def test_minimum_samples(self):
        slow = self.tr(1800, 1200)
        self.assertEqual(self.queue([slow] * 4), [])
        self.assertEqual(self.queue([slow] * 5), [self.FP])
        self.assertEqual(self.queue([slow] * 6), [self.FP])

    def test_p90_threshold(self):
        for wait, want in ((594, []), (600, []), (606, [self.FP])):
            with self.subTest(wait):
                self.assertEqual(self.queue([self.tr(1800, wait)] * 5), want)

    def test_p90_is_not_the_maximum(self):
        self.assertEqual(self.queue([self.tr(1800, 60)] * 19 + [self.tr(1800, 1200)]), [])

    def test_window_is_measured_at_the_first_step(self):
        for since_start, want in ((3599, [self.FP]), (3600, [self.FP]), (3601, [])):
            with self.subTest(since_start):
                self.assertEqual(self.queue([self.tr(since_start + 1200, 1200)] * 5), want)

    def test_a_waiting_run_counts_up_to_six_hours(self):
        for age, want in ((6 * 3600 - 1, [self.FP]), (6 * 3600, [self.FP]), (6 * 3600 + 1, [])):
            with self.subTest(age):
                self.assertEqual(self.queue([self.tr(age)] * 5), want)

    def test_p90_threshold_of_waiting_runs(self):
        for age, want in ((594, []), (600, []), (606, [self.FP])):
            with self.subTest(age):
                self.assertEqual(self.queue([self.tr(age)] * 5), want)

    def test_a_finished_run_without_steps_is_not_waiting(self):
        for status in ("True", "False"):
            self.assertEqual(self.queue([self.tr(1800, status=status)] * 5), [])

    def test_a_quiet_namespace_does_not_stop_the_next(self):
        paths = {TEKTON % "quiet" + "taskruns": [], TEKTON % "slow" + "taskruns": [self.tr(1800, 1200)] * 5}
        for bad_p90 in ([], [self.tr(1800, 60)] * 5):
            paths[TEKTON % "quiet" + "taskruns"] = bad_p90
            ob = self.collect("c_pac_queue", paths, _cfg_with("pac", namespaces=["quiet", "slow"]))
            self.assertEqual(self.found(ob), [("pac-queue/slow", CLUSTER, "slow")])


class PacAdmissionBounds(Collect):
    FP = ("pac-admission/pac-tuna-os", CLUSTER, NS)

    def pr(self, age_s, wait_s=None, status="Unknown", reason="Running", name="p", children=True):
        """A PipelineRun created `age_s` seconds ago, started after `wait_s`."""
        st = {"conditions": [{"type": "Succeeded", "status": status, "reason": reason}]}
        if wait_s is not None:
            st["startTime"] = _ago(seconds=age_s - wait_s)
            if children:
                st["childReferences"] = [{"name": "x"}]
        return {"metadata": {"name": "%s-%d-%s" % (name, age_s, wait_s), "creationTimestamp": _ago(seconds=age_s),
                             "labels": PAC}, "status": st}

    def admission(self, runs, **pac):
        return self.found(self.collect("c_pac_admission", {TEKTON % NS + "pipelineruns": runs}, _cfg_with("pac", **pac)))

    def test_p90_threshold(self):
        for wait, want in ((894, []), (900, []), (906, [self.FP])):
            with self.subTest(wait):
                self.assertEqual(self.admission([self.pr(1800, wait)]), want)

    def test_p90_is_not_the_maximum(self):
        runs = [self.pr(1800, 60, name="q%d" % i) for i in range(19)] + [self.pr(1800, 1200)]
        self.assertEqual(self.admission(runs), [])

    def test_the_wait_is_rounded_to_a_tenth_of_a_minute(self):
        # 15.04 min counts as 15.0, at the limit; 15.06 as 15.1, over it
        self.assertEqual(self.admission([self.pr(1800, 902.4)]), [])
        self.assertEqual(self.admission([self.pr(1800, 903.6)]), [self.FP])

    def test_history_outlives_pruning_and_a_restart_of_the_observer(self):
        st = FakeState()
        cfg = _cfg_with("pac", namespaces=[NS])
        path = TEKTON % NS + "pipelineruns"
        self.collect("c_pac_admission", {path: [self.pr(1800, 1200)]}, cfg, st)
        self.assertEqual(list(st.data["admission"]), [NS])
        st.data = json.loads(json.dumps(st.data))  # as State saves and loads it
        ob = self.collect("c_pac_admission", {path: []}, cfg, st)
        self.assertEqual(self.found(ob), [self.FP])

    def test_runs_are_told_apart_by_uid_not_by_name_prefix(self):
        runs = []
        for i, wait in enumerate([1200] * 5 + [60]):  # the quick one last: it must not replace the others
            r = self.pr(1800, wait)
            r["metadata"].update(name="gtk-office-suite-test-%d" % i, uid="%d-uid-000000000" % i)
            runs.append(r)
        self.assertEqual(self.admission(runs), [self.FP])
        for r in runs:  # without a uid the name has to do
            del r["metadata"]["uid"]
            r["metadata"]["name"] = r["metadata"]["name"][::-1]
        self.assertEqual(self.admission(runs), [self.FP])

    def test_history_is_kept_per_namespace(self):
        paths = {TEKTON % "slow" + "pipelineruns": [self.pr(1800, 1200)],
                 TEKTON % "fine" + "pipelineruns": [self.pr(1800, 60)]}
        ob = self.collect("c_pac_admission", paths, _cfg_with("pac", namespaces=["slow", "fine"]))
        self.assertEqual(self.found(ob), [("pac-admission/slow", CLUSTER, "slow")])

    def test_pending_threshold(self):
        # the p90 limit is out of the way: only the pending-too-long rule decides
        for age, want in ((899, []), (900, []), (901, [self.FP])):
            with self.subTest(age):
                self.assertEqual(self.admission([self.pr(age)], admission_p90_minutes=1000), want)

    def test_pending_p90_counts_without_the_pending_rule(self):
        self.assertEqual(self.admission([self.pr(906)], admission_pending_minutes=1000), [self.FP])

    def test_window_is_measured_at_the_start(self):
        for since_start, want in ((3540, [self.FP]), (3600, [self.FP]), (3660, [])):
            with self.subTest(since_start):
                self.assertEqual(self.admission([self.pr(since_start + 1200, 1200)]), want)

    def test_the_window_opens_on_a_whole_minute(self):
        # half a minute past: a run started in the window's first minute still counts
        ob = self.collect("c_pac_admission", {TEKTON % NS + "pipelineruns": [self.pr(4800, 1200)]},
                          now=NOW + dt.timedelta(seconds=30))
        self.assertEqual(self.found(ob), [self.FP])

    def test_cancelled_while_pending_is_left_out(self):
        cancelled = self.pr(1800, 1200, "False", "Cancelled", children=False)
        self.assertEqual(self.admission([cancelled]), [])
        # one that did start a TaskRun, or failed for another reason, counts
        self.assertEqual(self.admission([self.pr(1800, 1200, "False", "Cancelled")]), [self.FP])
        self.assertEqual(self.admission([self.pr(1800, 1200, "False", "Failed", children=False)]), [self.FP])
        # skipping it does not skip the runs after it
        self.assertEqual(self.admission([cancelled, self.pr(1800, 1201)]), [self.FP])

    def test_finished_run_without_start_is_not_pending(self):
        self.assertEqual(self.admission([self.pr(1800, status="False", reason="Failed")]), [])

    def test_a_quiet_namespace_does_not_stop_the_next(self):
        paths = {TEKTON % "slow" + "pipelineruns": [self.pr(1800, 1200)]}
        ob = self.collect("c_pac_admission", paths, _cfg_with("pac", namespaces=["quiet", "slow"]))
        self.assertEqual(self.found(ob), [("pac-admission/slow", CLUSTER, "slow")])


def _pending(age_s, msg="0/2 nodes: Insufficient cpu.", ns=NS, phase="Pending", ctype="PodScheduled", status="False", name="p"):
    return _pod(ns, name, phase=phase, created=_ago(seconds=age_s),
                conds=[{"type": ctype, "status": status, "message": msg}])


class PacPendingBounds(Collect):
    FP = ("pac-pending/pac-tuna-os/insufficient-cpu", CLUSTER, NS)

    def pending(self, *pods):
        return self.found(self.collect("c_pac_pending", {"/api/v1/pods": list(pods)}))

    def test_minimum_age(self):
        for age, want in ((599, []), (600, [self.FP]), (601, [self.FP])):
            with self.subTest(age):
                self.assertEqual(self.pending(_pending(age)), want)

    def test_only_unschedulable_pending_pods_of_the_pac_namespace(self):
        for pod in (_pending(900, phase="Running"), _pending(900, ns="tuna-ci"), _pending(900, status="True"),
                    _pending(900, ctype="Ready")):
            self.assertEqual(self.pending(pod), [])
            # each is skipped, not the end of the list
            self.assertEqual(self.pending(pod, _pending(900)), [self.FP])
        self.assertEqual(self.pending(_pending(60), _pending(900)), [self.FP])

    def test_one_finding_per_reason(self):
        got = self.pending(_pending(900), _pending(900, "1 Insufficient memory", name="m"))
        self.assertEqual([g[0] for g in got], [self.FP[0], "pac-pending/pac-tuna-os/insufficient-memory"])

    def test_every_pending_reason(self):
        for msg, why in (("1 Insufficient cpu", "insufficient-cpu"),
                         ("1 Insufficient memory", "insufficient-memory"),
                         ("had volume node affinity conflict", "pvc-node-pin"),
                         ("didn't match PersistentVolume's node affinity", "pvc-node-pin"),
                         ("pod has unbound immediate PersistentVolumeClaims", "pvc-missing"),
                         ("PersistentVolumeClaim is being deleted", "pvc-missing"),
                         ("node(s) had untolerated taint {x}", "taint"),
                         ("node(s) didn't match Pod's node affinity/selector", "node-selector"),
                         ("", "other"), (None, "other")):
            with self.subTest(msg):
                self.assertEqual(o.Observer.pending_reason(msg), why)


class PodRequests(unittest.TestCase):
    def pod(self, containers=(), init=(), overhead=None, res="cpu"):
        def c(v):
            return {"resources": {"requests": {res: v}}}
        spec = {"containers": [c(v) for v in containers], "initContainers": [c(v) for v in init]}
        if overhead:
            spec["overhead"] = {res: overhead}
        return {"spec": spec}

    def test_larger_of_containers_and_init_plus_overhead(self):
        self.assertEqual(o.Observer.pod_request(self.pod(["1", "2"], ["2", "1"]), "cpu"), 3.0)
        self.assertEqual(o.Observer.pod_request(self.pod(["1", "2"], ["5", "4"]), "cpu"), 5.0)
        self.assertEqual(o.Observer.pod_request(self.pod(["1"], ["5"], "2"), "cpu"), 7.0)
        self.assertEqual(o.Observer.pod_request(self.pod(["1Gi"], res="memory"), "memory"), GIB)

    def test_missing_parts_are_zero(self):
        for pod in ({}, {"spec": {}}, {"spec": {"containers": None, "initContainers": None}},
                    {"spec": {"containers": [{}], "initContainers": [{"resources": None}]}},
                    {"spec": {"containers": [{"resources": {"requests": None}}]}}):
            self.assertEqual(o.Observer.pod_request(pod, "cpu"), 0.0)

    def test_cpu_request_reads_cpu(self):
        self.assertEqual(o.Observer.pod_cpu_request(self.pod(["250m"])), 0.25)


class NodeCpuBounds(Collect):
    FP = ("node-cpu/big", CLUSTER, None)

    def node_cpu(self, requested="95", used="10", pods=None, samples=(), alloc="100", nodes=("big",), metrics=True):
        return self.found(self.node_cpu_run(requested, used, pods, samples, alloc, nodes, metrics))

    def node_cpu_run(self, requested="95", used="10", pods=None, samples=(), alloc="100", nodes=("big",), metrics=True):
        paths = {"/api/v1/nodes": [{"metadata": {"name": n}, "status": {"allocatable": {"cpu": alloc}}} for n in nodes],
                 "/api/v1/pods": pods if pods is not None else [_pod(NS, "p", node="big", cpu=requested)]}
        if metrics:
            paths["/apis/metrics.k8s.io/v1beta1/nodes"] = {
                "items": [{"metadata": {"name": "big"}, "usage": {"cpu": used}}]}
        st = FakeState()
        st.data["node_usage"]["big"] = [list(s) for s in samples]
        return self.collect("c_node_cpu", paths, state=st)

    def test_private_namespaces_are_not_named_in_the_evidence(self):
        # the finding has no namespace, so it is filed publicly with its evidence as it is
        ob = self.node_cpu_run(pods=[_pod(NS, "p", node="big", cpu="50"), _pod("life", "l", node="big", cpu="30"),
                                     _pod("identity", "i", node="big", cpu="15")])
        body = o.render_body(ob.findings[0], "2026-12-19T22:00:00Z", NOW)
        self.assertIn("`%s` 50.0" % NS, body)
        self.assertIn("`(other namespaces)` 45.0", body)
        for private in ("life", "identity"):
            self.assertNotIn("`%s`" % private, body)
            self.assertNotIn(private, json.dumps(ob.m))

    def test_reserved_threshold(self):
        for requested, want in (("89900m", []), ("90", []), ("90100m", [self.FP])):
            with self.subTest(requested):
                self.assertEqual(self.node_cpu(requested), want)

    def test_used_threshold(self):
        for used, want in (("49900m", [self.FP]), ("50", []), ("50100m", [])):
            with self.subTest(used):
                self.assertEqual(self.node_cpu(used=used), want)

    def test_used_samples_are_rounded_and_remembered(self):
        # a sample is kept to one decimal: 49.96 % counts as 50 %
        self.assertEqual(self.node_cpu(used="49960m"), [])
        st = FakeState()
        paths = {"/api/v1/nodes": [{"metadata": {"name": "big"}, "status": {"allocatable": {"cpu": "100"}}}],
                 "/api/v1/pods": [_pod(NS, "p", node="big", cpu="95")]}
        for used, want in (("90", []), ("20", []), ("20", [self.FP])):  # means 90, 55, 43
            paths["/apis/metrics.k8s.io/v1beta1/nodes"] = {"items": [{"metadata": {"name": "big"}, "usage": {"cpu": used}}]}
            self.assertEqual(self.found(self.collect("c_node_cpu", paths, state=st)), want)

    def test_used_is_the_mean_over_the_window(self):
        for minutes, want in ((89, []), (90, []), (91, [self.FP])):
            with self.subTest(minutes):
                self.assertEqual(self.node_cpu(used="10", samples=[(_ago(minutes=minutes), 90.0)]), want)

    def test_no_measurement_raises_nothing(self):
        self.assertEqual(self.node_cpu(metrics=False), [])
        self.assertEqual(self.node_cpu(metrics=False, samples=[(_ago(minutes=5), 10.0)]), [self.FP])

    def test_finished_and_other_nodes_pods_do_not_reserve(self):
        live = _pod(NS, "live", node="big", cpu="50")
        full = _pod(NS, "full", node="big", cpu="95")
        for other in (_pod(NS, "s", node="big", cpu="50", phase="Succeeded"),
                      _pod(NS, "f", node="big", cpu="50", phase="Failed"), _pod(NS, "e", node="small", cpu="50")):
            self.assertEqual(self.node_cpu(pods=[other, live]), [])
            self.assertEqual(self.node_cpu(pods=[other, full]), [self.FP])  # skipped, not the end
        self.assertEqual(self.node_cpu(pods=[live, _pod("life", "l", node="big", cpu="50")]), [self.FP])

    def test_zero_allocatable_and_a_node_without_samples(self):
        self.assertEqual(self.node_cpu(alloc="0", metrics=False, samples=[(_ago(minutes=5), 10.0)]), [])
        self.assertEqual(self.node_cpu(nodes=("unmeasured", "big")), [self.FP])


class QuotaBounds(Collect):
    def quota(self, used="95", hard="100", ns=NS, namespaces=None, more=()):
        q = {"metadata": {"namespace": ns, "name": "q"}, "status": {"hard": {"pods": hard}, "used": {"pods": used}}}
        cfg = CFG if namespaces is None else _cfg_with("quota", namespaces=namespaces)
        return self.found(self.collect("c_quota", {"/api/v1/resourcequotas": list(more) + [q]}, cfg))

    def fp(self, ns=NS):
        return [("quota/%s/q" % ns, CLUSTER, ns)]

    def test_used_threshold(self):
        for used, want in (("94900m", []), ("95", self.fp()), ("96", self.fp())):
            with self.subTest(used):
                self.assertEqual(self.quota(used), want)

    def test_namespace_selection(self):
        self.assertEqual(self.quota(ns="flux-system"), [])
        self.assertEqual(self.quota(ns="flux-system", namespaces=["*"]), self.fp("flux-system"))
        self.assertEqual(self.quota(ns="life", namespaces=["*"]), [])
        self.assertEqual(self.quota(ns="life", namespaces=["life"]), self.fp("life"))
        no_list = copy.deepcopy(CFG)
        del no_list["quota"]["namespaces"]
        ob = self.collect("c_quota", {"/api/v1/resourcequotas": [_quota(NS)]}, no_list)
        self.assertEqual(ob.findings, [])

    def test_zero_or_missing_values(self):
        self.assertEqual(self.quota(hard="0"), [])
        q = {"metadata": {"namespace": NS, "name": "q"}, "status": {"hard": {"pods": "1"}}}
        self.assertEqual(self.found(self.collect("c_quota", {"/api/v1/resourcequotas": [q]})), [])

    def test_a_skipped_quota_does_not_stop_the_next(self):
        other = {"metadata": {"namespace": "life", "name": "x"}, "status": {}}
        self.assertEqual(self.quota(more=[other]), self.fp())

    def test_a_low_resource_does_not_hide_a_full_one(self):
        q = {"metadata": {"namespace": NS, "name": "q"},
             "status": {"hard": {"a": "0", "b": "10", "c": "10"}, "used": {"a": "1", "b": "1", "c": "10"}}}
        self.assertEqual(self.found(self.collect("c_quota", {"/api/v1/resourcequotas": [q]})), self.fp())


class RepoRouting(unittest.TestCase):
    def setUp(self):
        self.ob = o.Observer(None, CFG, FakeState(), NOW)

    def test_pac_repo_and_label(self):
        for labels, repo, label in (
                ({ORG: "tuna-os", REPO: "x"}, "tuna-os/x", "tuna-os/x"),
                ({ORG: "other", REPO: "x"}, CLUSTER, "(other org)"),
                ({ORG: "tuna-os"}, CLUSTER, "(no repo)"),
                ({REPO: "x"}, CLUSTER, "(no repo)"),
                ({}, CLUSTER, "(no repo)")):
            with self.subTest(labels):
                self.assertEqual((self.ob.pac_repo(labels), self.ob.repo_label(labels)), (repo, label))

    def test_route_follows_the_repo_only_for_pac_pods(self):
        labels = {ORG: "tuna-os", REPO: "x"}
        self.assertEqual(self.ob._route({"metadata": {"labels": dict(labels, **{PRNAME: "unit"})}}), "tuna-os/x")
        self.assertEqual(self.ob._route({"metadata": {"labels": labels}}), CLUSTER)
        self.assertEqual(self.ob._route({"metadata": {"labels": None}}), CLUSTER)
        self.assertEqual(self.ob._route({"metadata": {}}), CLUSTER)

    def test_workload(self):
        def w(labels=None, owners=None, name="pod-abc12"):
            return self.ob.workload({"metadata": {"name": name, "labels": labels, "ownerReferences": owners}})

        repo = "pipelinesascode.tekton.dev/repository"
        run_l, task = "tekton.dev/pipelineRun", "tekton.dev/pipelineTask"
        self.assertEqual(w({task: "t", run_l: "build-x1y2z"}), "pipeline/build/t")
        self.assertEqual(w({task: "t", run_l: "build-x1y2z", PRNAME: "unit", repo: "r"}), "pipeline/r/unit/t")
        self.assertEqual(w({task: "t"}, name="solo-abc12"), "pipeline/solo/t")
        self.assertEqual(w({"tekton.dev/taskRun": "r", "tekton.dev/task": "lint"}, name="solo"), "pipeline/solo/lint")
        self.assertEqual(w({"tekton.dev/taskRun": "r"}, name="solo"), "pipeline/solo/task")
        self.assertEqual(w(owners=[{"kind": "ReplicaSet", "name": "web-7f8"}]), "deployment/web-7f8")
        self.assertEqual(w({"pod-template-hash": "7f8"}, [{"kind": "ReplicaSet", "name": "web-7f8"}]), "deployment/web")
        self.assertEqual(w({"pod-template-hash": "999"}, [{"kind": "ReplicaSet", "name": "web-7f8"}]), "deployment/web-7f8")
        self.assertEqual(w(owners=[{"kind": "Job", "name": "evict-123456"}]), "cronjob/evict")
        self.assertEqual(w(owners=[{"kind": "Job", "name": "a-b-1234567"}]), "cronjob/a-b")
        self.assertEqual(w(owners=[{"kind": "Job", "name": "step-12345"}]), "job/step-12345")
        self.assertEqual(w(owners=[{"kind": "StatefulSet", "name": "db"}]), "statefulset/db")
        self.assertEqual(w(owners=[{}, {"kind": "DaemonSet", "name": "d"}]), "daemonset/d")
        self.assertEqual(w(), "pod/pod-abc12")


class PacRedBounds(Collect):
    def pr(self, i, reason="Failed", event="pull_request", pr=None, done=None, branch="main", sha=None, name=None):
        labels = {ORG: "tuna-os", REPO: "tunaOS", PRNAME: "unit", "pipelinesascode.tekton.dev/event-type": event,
                  "pipelinesascode.tekton.dev/pull-request": str(i if pr is None else pr),
                  "pipelinesascode.tekton.dev/sha": sha or "sha%d" % i}
        return {"metadata": {"name": name or "%s-%d" % (event, i), "labels": labels,
                             "annotations": {"pipelinesascode.tekton.dev/branch": branch}},
                "status": {"completionTime": done or _ago(minutes=100 - i),
                           "conditions": [{"type": "Succeeded", "status": "False", "reason": reason}]}}

    def red(self, runs, state=None, **pac):
        ob = self.collect("c_pac_red", {TEKTON % NS + "pipelineruns": runs}, _cfg_with("pac", **pac), state)
        return self.found(ob)

    PR = [("pac-red/tuna-os/tunaOS/unit", "tuna-os/tunaOS", NS)]
    PUSH = [("pac-push-red/tuna-os/tunaOS/unit/main", "tuna-os/tunaOS", NS)]

    def test_pr_run_count(self):
        self.assertEqual(self.red([self.pr(i) for i in range(4)]), [])
        self.assertEqual(self.red([self.pr(i) for i in range(5)]), self.PR)
        self.assertEqual(self.red([self.pr(i, "Succeeded" if i == 0 else "Failed") for i in range(6)]), self.PR)

    def test_distinct_pull_requests(self):
        self.assertEqual(self.red([self.pr(i, pr=i % 2) for i in range(5)]), [])
        self.assertEqual(self.red([self.pr(i, pr=i % 3) for i in range(5)]), self.PR)

    def test_configured_red_reasons(self):
        self.assertEqual(self.red([self.pr(i, "PipelineRunTimeout") for i in range(5)]), self.PR)
        self.assertEqual(self.red([self.pr(i, "TaskRunTimeout") for i in range(5)]), [])
        self.assertEqual(self.red([self.pr(i, "TaskRunTimeout", "push") for i in range(2)]), [])
        for event, want in (("pull_request", self.PR), ("push", self.PUSH)):
            cfg = copy.deepcopy(CFG)
            del cfg["pac"]["red_reasons"]
            runs = [self.pr(i, "TaskRunTimeout", event) for i in range(5)]
            ob = self.collect("c_pac_red", {TEKTON % NS + "pipelineruns": runs}, cfg)
            self.assertEqual(self.found(ob), want)

    def test_push_run_count_and_branch(self):
        push = lambda i, **kw: self.pr(i, event="push", **kw)
        self.assertEqual(self.red([push(0)]), [])
        self.assertEqual(self.red([push(0), push(1)]), self.PUSH)
        self.assertEqual(self.red([push(0, branch="refs/heads/main"), push(1, branch="refs/heads/main")]), self.PUSH)
        self.assertEqual(self.red([push(0, branch="dev"), push(1, branch="dev")]), [])
        self.assertEqual(self.red([push(0), push(1, reason="Succeeded")]), [])
        self.assertEqual(self.red([push(0, reason="Succeeded"), push(1), push(2)]), self.PUSH)
        # cancelled pushes and other branches neither break nor make the streak
        self.assertEqual(self.red([push(0), push(1), push(2, reason="Cancelled"),
                                   push(3, reason="Succeeded", branch="dev")]), self.PUSH)

    def test_a_quiet_pipeline_does_not_stop_the_next(self):
        for event in ("pull_request", "push"):
            quiet = self.pr(9, "Succeeded", event, name="quiet")
            quiet["metadata"]["labels"][PRNAME] = "aaa"
            got = self.red([quiet] + [self.pr(i, event=event) for i in range(5)])
            self.assertEqual(got, self.PR if event == "pull_request" else self.PUSH)

    def test_unfinished_and_foreign_runs_are_not_history(self):
        for change in ("no-prname", "running", "no-time", "no-condition"):
            with self.subTest(change):
                bad = self.pr(9, "Succeeded")
                if change == "no-prname":
                    del bad["metadata"]["labels"][PRNAME]
                elif change == "running":
                    bad["status"]["conditions"][0]["status"] = "Unknown"
                elif change == "no-time":
                    del bad["status"]["completionTime"]
                else:
                    bad["status"]["conditions"] = []
                self.assertEqual(self.red([bad] + [self.pr(i) for i in range(5)]), self.PR)

    def test_runs_without_optional_labels(self):
        def bare(i, event="pull_request", sha=None, **drop):
            r = self.pr(i, event=event, sha=sha)
            labels = r["metadata"]["labels"]
            del labels["pipelinesascode.tekton.dev/pull-request"]
            if event == "push":
                del labels["pipelinesascode.tekton.dev/sha"]
                r["metadata"]["annotations"] = {}
            return r

        # without a PR number the commit tells the runs apart
        self.assertEqual(self.red([bare(i) for i in range(5)]), self.PR)
        self.assertEqual(self.red([bare(i, sha="same") for i in range(5)]), [])
        # a push run without sha or branch is on no default branch, and breaks nothing
        self.assertEqual(self.red([bare(9, "push"), self.pr(0, event="push"), self.pr(1, event="push")]), self.PUSH)
        no_reason = self.pr(9, done=_ago(hours=5))  # older than the five failures
        del no_reason["status"]["conditions"][0]["reason"]
        self.assertEqual(self.red([no_reason] + [self.pr(i) for i in range(5)]), self.PR)

    def test_the_newest_push_names_the_branch(self):
        runs = [self.pr(i, event="push", branch=b) for i, b in enumerate(["master", "master", "main"])]
        self.assertEqual(self.red(runs, push_red_consecutive=3), self.PUSH)

    def test_history_is_kept_seven_days(self):
        week = 7 * 24 * 3600
        for age, want in ((week - 1, self.PR), (week, self.PR), (week + 1, [])):
            with self.subTest(age):
                self.assertEqual(self.red([self.pr(i, done=_ago(seconds=age)) for i in range(5)]), want)

    def test_history_outlives_pruning_and_is_capped(self):
        st = FakeState()
        self.red([self.pr(i) for i in range(3)], st)
        self.assertEqual(self.red([self.pr(i) for i in range(3, 5)], st), self.PR)
        self.assertEqual(self.red([], st), self.PR)
        for keep, want in ((4, []), (5, self.PR)):
            self.assertEqual(self.red([self.pr(i) for i in range(6)], history_keep=keep), want)
        runs = [self.pr(i) for i in range(25)]
        st = FakeState()
        self.red(runs, st)
        cfg = copy.deepcopy(CFG)
        del cfg["pac"]["history_keep"]
        st2 = FakeState()
        self.collect("c_pac_red", {TEKTON % NS + "pipelineruns": runs}, cfg, st2)
        for s in (st, st2):
            self.assertEqual([r["name"] for r in s.data["pac_history"]["tuna-os/tunaOS:unit:pr"]],
                             ["pull_request-%d" % i for i in range(5, 25)])


class EvidenceSources(Collect):
    """What the cluster said reaches the issue, with secrets redacted."""
    SECRET = "pull failed: token=hunter2hunter2"
    SHOWN = "pull failed: [redacted]"

    def evidence(self, collector, paths, **kw):
        ob = self.collect(collector, paths, **kw)
        self.assertEqual(len(ob.findings), 1)
        text = "\n".join(ob.findings[0].evidence)
        self.assertNotIn("hunter2", text)
        return text

    def test_pod_waiting_message(self):
        cs = {"name": "c", "state": {"waiting": {"reason": "ErrImagePull", "message": self.SECRET}}}
        self.assertIn(self.SHOWN, self.evidence("c_pods", {"/api/v1/pods": [_pod(NS, "p", statuses=[cs])]}))

    def test_flux_condition_message(self):
        obj = _flux("flux-system", "k", "False")
        obj["status"]["conditions"][0]["message"] = self.SECRET
        text = self.evidence("c_flux", {FluxBounds.PATH: [obj]})
        self.assertIn(self.SHOWN, text)
        self.assertIn("reason **Failed**", text)

    def test_scheduler_and_node_condition_messages(self):
        self.assertIn("2 Insufficient cpu", self.evidence("c_pac_pending", {"/api/v1/pods": [_pending(900, "2 Insufficient cpu")]}))
        node = {"metadata": {"name": "n"}, "status": {"conditions": [
            {"type": "Ready", "status": "False", "message": "kubelet stopped posting"}]}}
        self.assertIn("kubelet stopped posting", self.evidence("c_nodes", {"/api/v1/nodes": [node]}))

    def red_evidence(self, event, live):
        """c_pac_red with five failed runs; `live` maps run number -> did a step of it fail."""
        case = PacRedBounds()
        runs = [case.pr(i, event=event) for i in range(5)]
        paths = {TEKTON % NS + "pipelineruns": runs}
        for i, failed in live.items():
            runs[i]["status"]["childReferences"] = [{"kind": "TaskRun", "name": "t%d" % i, "pipelineTaskName": "unit"}]
            paths[TEKTON % NS + "taskruns/t%d" % i] = {"status": {
                "conditions": [{"type": "Succeeded", "status": "False" if failed else "True", "message": "run %d" % i}],
                "podName": "pod-%d" % i, "steps": [{"name": "build", "terminated": {"exitCode": 1}}]}}
            paths["/api/v1/namespaces/%s/pods/pod-%d/log" % (NS, i)] = "error: in run %d" % i
        return paths, runs

    def test_the_newest_failing_step_log_is_in_a_red_issue(self):
        for event in ("pull_request", "push"):
            with self.subTest(event):
                text = self.evidence("c_pac_red", self.red_evidence(event, {3: True, 4: True})[0])
                self.assertIn("error: in run 4", text)
                self.assertIn("\nLatest failure, `%s-4`: task `unit`, step `build`, exit code 1." % event, text)
                self.assertIn("| `%s-4` |" % event, text)  # the table is kept beside the log
                # a newest run with nothing to show does not hide an older one
                text = self.evidence("c_pac_red", self.red_evidence(event, {3: True, 4: False})[0])
                self.assertIn("error: in run 3", text)

    def test_a_pruned_newest_run_does_not_hide_an_older_log(self):
        for event in ("pull_request", "push"):
            with self.subTest(event):
                paths, runs = self.red_evidence(event, {3: True})
                st = FakeState()
                self.collect("c_pac_red", paths, state=st)
                paths[TEKTON % NS + "pipelineruns"] = runs[:4]  # run 4 is only in the history now
                self.assertIn("error: in run 3", self.evidence("c_pac_red", paths, state=st))

    def test_quota_counts_the_taskruns_it_blocks(self):
        def tr(status="Unknown", reason="ExceededResourceQuota", kind="Succeeded"):
            return {"status": {"conditions": [{"type": kind, "status": status, "reason": reason}]}}

        q = {"metadata": {"namespace": NS, "name": "q"}, "status": {"hard": {"pods": "1"}, "used": {"pods": "1"}}}
        runs = [tr(), tr(), tr(), tr("False"), tr(reason="Running"), tr(kind="Other"), {}]
        text = self.evidence("c_quota", {"/api/v1/resourcequotas": [q], TEKTON % NS + "taskruns": runs})
        self.assertIn("no pod created yet): **3**", text)


class PrivateNamespaces(Collect):
    def test_no_report_metric_names_one(self):
        waiting = _pod(PRIVATE, "secret-pod", phase="Pending", conds=UNSCHED, statuses=_crashing())
        quota = {"metadata": {"namespace": PRIVATE, "name": "secret-quota"}, "status": {"hard": {"pods": "1"}}}
        for collector, paths in (("c_pac_pending", {"/api/v1/pods": [waiting]}),
                                 ("c_pods", {"/api/v1/pods": [waiting]}),
                                 ("c_quota", {"/api/v1/resourcequotas": [quota]})):
            with self.subTest(collector):
                ob = self.collect(collector, paths)
                self.assertNotIn(PRIVATE, json.dumps(ob.m))
                self.assertNotIn("secret-", json.dumps(ob.m))


class RunClass(unittest.TestCase):
    def test_every_reason(self):
        for reason, want in (("Succeeded", "ok"), ("Completed", "ok"), ("Cancelled", "cancelled"),
                             ("PipelineRunTimeout", "timeout"), ("TaskRunTimeout", "timeout"),
                             ("Timeout", "timeout"), ("Failed", "failed")):
            self.assertEqual(o.Observer.run_class(reason), want, reason)


class FailingStep(Collect):
    TR = TEKTON % "ns" + "taskruns/"
    LOG = "/api/v1/namespaces/ns/pods/pod-1/log?container=step-build&tailLines=400"

    def taskrun(self, status="False", steps=None, pod="pod-1", message="step failed"):
        if steps is None:
            steps = [{"name": "ok", "terminated": {"exitCode": 0}}, {"name": "build", "terminated": {"exitCode": 2}},
                     {"name": "later", "terminated": {"exitCode": 3}}]
        return {"status": {"conditions": [{"type": "Succeeded", "status": status, "message": message}],
                           "steps": steps, "podName": pod}}

    def step(self, taskruns, refs=None, log="boot\nerror: nope\ndone"):
        refs = refs if refs is not None else [{"kind": "TaskRun", "name": n, "pipelineTaskName": "task-" + n}
                                              for n in taskruns]
        paths = {self.TR + n: v for n, v in taskruns.items()}
        paths[self.LOG] = log
        self.kube = PathKube(paths)
        ob = o.Observer(self.kube, CFG, FakeState(), NOW)
        return ob.failing_step("ns", {"status": {"childReferences": refs}})

    def test_first_failed_step_of_the_first_failed_taskrun(self):
        got = self.step({"a": self.taskrun("True"), "b": self.taskrun()})
        self.assertEqual(got, ("task-b", "build", 2, "step failed", ["error: nope"]))
        self.assertEqual(self.kube.asked[-1], self.LOG)
        self.assertEqual(self.kube.raw, [self.LOG])  # the log is text, not JSON

    def test_refs_that_are_not_readable_failed_taskruns_are_skipped(self):
        refs = [{"kind": "Run", "name": "x"}, {"kind": "TaskRun", "name": "gone"},
                {"kind": "TaskRun", "name": "running"}, {"kind": "TaskRun", "name": "new"},
                {"kind": "TaskRun", "name": "b"}]
        got = self.step({"x": self.taskrun(), "running": self.taskrun("Unknown"), "new": {}, "b": self.taskrun()}, refs)
        self.assertEqual(got[:3], ("b", "build", 2))

    def test_nothing_failed(self):
        self.assertIsNone(self.step({"a": self.taskrun("True")}))
        for prun in ({}, {"status": None}, {"status": {"childReferences": None}}):
            self.assertIsNone(o.Observer(PathKube({}), CFG, FakeState(), NOW).failing_step("ns", prun))

    def test_failed_without_a_failed_step_or_pod(self):
        for tr in (self.taskrun(steps=[]), self.taskrun(steps=[{"name": "s", "running": {}}])):
            self.assertEqual(self.step({"a": tr}), ("task-a", "?", None, "step failed", []))
        self.assertEqual(self.step({"a": self.taskrun(pod=None)}), ("task-a", "build", 2, "step failed", []))

    def test_container_name_from_the_status(self):
        tr = self.taskrun(steps=[{"name": "n", "container": "step-build", "terminated": {"exitCode": 1}}])
        self.assertEqual(self.step({"a": tr})[4], ["error: nope"])

    def test_last_matching_lines_redacted(self):
        log = "".join("error: %d\nfine\n" % i for i in range(20)) + "error: token=hunter2hunter2"
        lines = self.step({"a": self.taskrun()}, log=log)[4]
        self.assertEqual(lines, ["error: %d" % i for i in range(13, 20)] + ["error: [redacted]"])

    def test_no_match_gives_the_last_lines_redacted(self):
        log = "1\n2\n3\n4\n5\nmail a@b.example"
        self.assertEqual(self.step({"a": self.taskrun()}, log=log)[4],
                         ["(no line matched; last lines:)", "2", "3", "4", "5", "mail [redacted]"])

    def test_unreadable_log_and_secret_in_the_message(self):
        got = self.step({"a": self.taskrun(message="bad a@b.example")}, log=RuntimeError("gone"))
        self.assertEqual(got[3:], ("bad [redacted]", ["(log not available: gone)"]))


def _cs(restarts=0, waiting=None, terminated=None, last=None, name="c"):
    state = {}
    if waiting:
        state["waiting"] = {"reason": waiting}
    if terminated:
        state["terminated"] = terminated
    return {"name": name, "restartCount": restarts, "state": state, "lastState": {"terminated": last} if last else {}}


def _oom(**ago):
    return {"reason": "OOMKilled", "finishedAt": _ago(**ago)}


class PodBounds(Collect):
    def pods(self, *statuses, age_s=7200, ns=NS, state=None, init=False, labels=None, extra=()):
        pod = _pod(ns, "p", statuses=list(statuses), created=_ago(seconds=age_s), labels=labels)
        if init:
            pod["status"] = {"initContainerStatuses": list(statuses)}
        return self.found(self.collect("c_pods", {"/api/v1/pods": list(extra) + [pod]}, state=state))

    def fp(self, kind, tail="", repo=CLUSTER):
        return [("%s/pac-tuna-os/pod/p/c%s" % (kind, tail), repo, NS)]

    def test_stuck_age(self):
        for age, want in ((899, []), (900, self.fp("pod-stuck", "/ImagePullBackOff")),
                          (901, self.fp("pod-stuck", "/ImagePullBackOff"))):
            with self.subTest(age):
                self.assertEqual(self.pods(_cs(waiting="ImagePullBackOff"), age_s=age), want)

    def test_crash_loop_restart_count(self):
        want = self.fp("pod-stuck", "/CrashLoopBackOff")
        for count, expect in ((2, []), (3, want), (4, want)):
            with self.subTest(count):
                self.assertEqual(self.pods(_cs(count, "CrashLoopBackOff")), expect)
        no_count = {"name": "c", "state": {"waiting": {"reason": "CrashLoopBackOff"}}}
        self.assertEqual(self.pods(no_count), [])

    def test_other_waiting_reasons_and_excluded_namespace(self):
        self.assertEqual(self.pods(_cs(waiting="ContainerCreating")), [])
        self.assertEqual(self.pods(_cs(waiting="ErrImagePull"), ns="kube-system"), [])
        skipped = _pod("kube-system", "k", statuses=[_cs(waiting="ErrImagePull")])
        self.assertEqual(self.pods(_cs(waiting="ErrImagePull"), extra=[skipped]), self.fp("pod-stuck", "/ErrImagePull"))

    def test_init_containers_count(self):
        self.assertEqual(self.pods(_cs(waiting="ErrImagePull"), init=True), self.fp("pod-stuck", "/ErrImagePull"))

    def test_oom_window_in_current_and_last_state(self):
        for seconds, hit in ((3599, True), (3600, True), (3601, False)):
            for kw in ("terminated", "last"):
                with self.subTest((seconds, kw)):
                    got = self.pods(_cs(**{kw: _oom(seconds=seconds)}))
                    self.assertEqual(got, self.fp("oom") if hit else [])

    def test_only_a_dated_oom_kill_counts(self):
        self.assertEqual(self.pods(_cs(last={"reason": "Error", "finishedAt": _ago(minutes=1)})), [])
        self.assertEqual(self.pods(_cs(last={"reason": "OOMKilled"})), [])
        self.assertEqual(self.pods(_cs(terminated={"reason": "Error"}, last=_oom(minutes=1))), self.fp("oom"))

    def restarting(self, count, samples=(), age_s=7200):
        st = FakeState()
        if samples:
            st.data["restarts"]["pac-tuna-os/p/c"] = [[_ago(seconds=s), n] for s, n in samples]
        return self.pods(_cs(count), age_s=age_s, state=st)

    def test_restarts_per_hour(self):
        for count, want in ((14, []), (15, []), (16, self.fp("restarts"))):
            with self.subTest(count):
                self.assertEqual(self.restarting(count, [(3600, 10)]), want)

    def test_restart_base_sample_age(self):
        for seconds, hit in ((2699, False), (2700, True), (4500, True), (4501, False)):
            with self.subTest(seconds):
                self.assertEqual(self.restarting(16, [(seconds, 10)]), self.fp("restarts") if hit else [])

    def test_restart_base_is_the_newest_old_sample(self):
        self.assertEqual(self.restarting(16, [(4000, 0), (3000, 11)]), [])
        self.assertEqual(self.restarting(16, [(4000, 11), (3000, 10)]), self.fp("restarts"))

    def test_a_young_pod_counts_from_zero(self):
        for age, count, hit in ((3600, 6, True), (3601, 6, False), (600, 5, False), (600, 6, True)):
            with self.subTest((age, count)):
                self.assertEqual(self.restarting(count, age_s=age), self.fp("restarts") if hit else [])

    def test_restart_samples_are_kept(self):
        st = FakeState()
        samples = st.data["restarts"]
        samples["pac-tuna-os/gone/c"] = [[_ago(minutes=5), 1]]
        self.pods(_cs(0), state=st)
        self.assertEqual(samples, {})
        samples["pac-tuna-os/p/c"] = [[_ago(minutes=m), m] for m in (70, 60, 50, 40, 30, 20)]
        self.pods(_cs(100), state=st)
        self.assertEqual([n for _, n in samples["pac-tuna-os/p/c"]], [60, 50, 40, 30, 20, 100])
        samples["pac-tuna-os/p/c"] = [[_ago(minutes=50), 4]]
        self.pods(_cs(0), state=st)
        self.assertEqual([n for _, n in samples["pac-tuna-os/p/c"]], [4, 0])

    def test_pac_pods_go_to_their_repo(self):
        labels = {ORG: "tuna-os", REPO: "x", PRNAME: "unit"}
        st = FakeState()
        st.data["restarts"]["pac-tuna-os/p/c"] = [[_ago(minutes=60), 0]]
        got = self.pods(_cs(9, "CrashLoopBackOff", last=_oom(minutes=1)), labels=labels, state=st)
        self.assertEqual([(g[0].split("/")[0], g[1]) for g in got],
                         [("pod-stuck", "tuna-os/x"), ("oom", "tuna-os/x"), ("restarts", "tuna-os/x")])


class FluxBounds(Collect):
    PATH = "/apis/kustomize.toolkit.fluxcd.io/v1/kustomizations"
    FP = [("flux/Kustomization/flux-system/k", CLUSTER, "flux-system")]

    def obj(self, seconds=3600, ready="False", ns="flux-system", name="k", spec=None, since=True):
        cond = {"type": "Ready", "status": ready}
        if since:
            cond["lastTransitionTime"] = _ago(seconds=seconds)
        return {"metadata": {"namespace": ns, "name": name, "creationTimestamp": _ago(seconds=seconds)},
                "spec": spec or {}, "status": {"conditions": [cond]}}

    def flux(self, *objs):
        return self.found(self.collect("c_flux", {self.PATH: list(objs)}))

    def test_not_ready_minutes(self):
        for seconds, want in ((899, []), (900, self.FP), (901, self.FP)):
            with self.subTest(seconds):
                self.assertEqual(self.flux(self.obj(seconds)), want)

    def test_age_counts_from_the_last_transition_not_creation(self):
        obj = self.obj(60)
        obj["metadata"]["creationTimestamp"] = _ago(days=30)
        self.assertEqual(self.flux(obj), [])

    def test_status_other_than_true_is_not_ready(self):
        self.assertEqual(self.flux(self.obj(ready="Unknown")), self.FP)
        self.assertEqual(self.flux(self.obj(ready="True")), [])
        self.assertEqual(self.flux(self.obj(since=False)), self.FP)
        new = self.obj(60, since=False)
        self.assertEqual(self.flux(new), [])
        bare = {"metadata": self.obj()["metadata"]}
        self.assertEqual(self.flux(bare), self.FP)

    def test_skipped_objects_do_not_stop_the_next(self):
        private = {"sourceRef": {"name": "home-cluster"}}
        cases = {
            "private namespace": self.obj(ns="life", name="s"),
            "private name": self.obj(name="home-cluster"),
            "private source": self.obj(name="s", spec=private),
            "private chart source": self.obj(name="s", spec={"chart": {"spec": private}}),
            "suspended": self.obj(name="s", spec={"suspend": True}),
            "ready": self.obj(name="s", ready="True"),
            "not ready for too short": self.obj(60, name="s"),
        }
        for why, other in cases.items():
            with self.subTest(why):
                self.assertEqual(self.flux(other), [])
                self.assertEqual(self.flux(other, self.obj()), self.FP)

    def test_an_absent_api_is_skipped_and_other_errors_raise(self):
        later = "/apis/source.toolkit.fluxcd.io/v1/ocirepositories"
        for text in ("404", "NotFound", "the server could not find it"):
            ob = self.collect("c_flux", {self.PATH: RuntimeError(text), later: [self.obj()]})
            self.assertEqual([f.fp for f in ob.findings], ["flux/OCIRepository/flux-system/k"])
        with self.assertRaises(RuntimeError):
            self.collect("c_flux", {self.PATH: RuntimeError("500 boom")})


def _summary(*volumes, fs=None):
    d = {"pods": [{"volume": list(volumes)}]}
    if fs is not None:
        d["node"] = {"fs": {"capacityBytes": 1000 * GIB, "usedBytes": fs * GIB}}
    return d


def _volume(used=0, inodes_used=0, ns="tuna-ci", name="v", cap=100):
    return {"pvcRef": {"namespace": ns, "name": name}, "capacityBytes": cap * GIB, "usedBytes": int(used * GIB),
            "inodes": 100, "inodesUsed": inodes_used}


def _nodes(*names):
    return [{"metadata": {"name": n}} for n in names]


def _claim(storage_class, ns="tuna-ci", name="v"):
    return {"metadata": {"namespace": ns, "name": name}, "spec": {"storageClassName": storage_class}}


class PvcBounds(Collect):
    FP = [("pvc/tuna-ci/v", CLUSTER, "tuna-ci")]

    def pvc(self, *volumes, cfg=CFG, claims=(), fs=None):
        paths = {"/api/v1/nodes": _nodes("down", "n"), "/api/v1/nodes/n/proxy/stats/summary": _summary(*volumes, fs=fs),
                 "/api/v1/persistentvolumeclaims": list(claims)}
        return self.found(self.collect("c_pvc", paths, cfg))

    def test_bytes_and_inodes_thresholds(self):
        for value, want in ((84.9, []), (85, self.FP), (86, self.FP)):
            with self.subTest(value):
                self.assertEqual(self.pvc(_volume(used=value)), want)
        for value, want in ((84, []), (85, self.FP), (86, self.FP)):
            with self.subTest(inodes=value):
                self.assertEqual(self.pvc(_volume(inodes_used=value)), want)

    def test_missing_usage_counts_as_empty(self):
        bare = {"pvcRef": {"namespace": "tuna-ci", "name": "a"}, "capacityBytes": GIB, "inodes": 100}
        self.assertEqual(self.pvc(bare, _volume(used=99)), self.FP)

    def test_inode_percentage_is_of_the_inodes(self):
        vol = dict(_volume(), inodes=1000, inodesUsed=849)
        self.assertEqual(self.pvc(vol), [])

    def test_volumes_that_cannot_be_judged_are_skipped(self):
        full = _volume(used=99)
        no_ref = {"capacityBytes": GIB, "usedBytes": GIB}
        no_cap = dict(_volume(used=99, name="a"), capacityBytes=0)
        private = _volume(used=99, ns="life", name="a")
        low = _volume(name="a")
        no_inodes = {"pvcRef": {"namespace": "tuna-ci", "name": "a"}, "capacityBytes": GIB, "inodesUsed": 99}
        for other in (no_ref, no_cap, private, low, no_inodes):
            self.assertEqual(self.pvc(other, full), self.FP)
        self.assertEqual(self.pvc(no_inodes), [])

    def test_disk_signal_takes_over_only_at_no_higher_a_threshold(self):
        claims = [_claim("tuna-ci-scratch")]
        for disk_pct, want in ((84, []), (85, []), (86, self.FP)):
            with self.subTest(disk_pct):
                self.assertEqual(self.pvc(_volume(used=90), cfg=_cfg_with("disk", used_pct=disk_pct), claims=claims), want)
        for disk in ({}, None):
            self.assertEqual(self.pvc(_volume(used=90), cfg=dict(CFG, disk=disk), claims=claims), self.FP)
        off = dict(CFG, collectors=["pvc"])
        self.assertEqual(self.pvc(_volume(used=90), cfg=off, claims=claims), self.FP)


class DiskBounds(Collect):
    def disk(self, nodes, claims=None, cfg=CFG):
        if claims is None:
            claims = [_claim("tuna-ci-scratch")]
        paths = {"/api/v1/nodes": _nodes("down", *nodes), "/api/v1/persistentvolumeclaims": list(claims)}
        for name, summary in nodes.items():
            paths["/api/v1/nodes/%s/proxy/stats/summary" % name] = summary
        return self.collect("c_disk", paths, cfg)

    def root(self, used, node="karnataka", cfg=CFG):
        return self.disk({node: _summary(fs=used)}, cfg=cfg)

    def test_used_threshold(self):
        want = [("disk/karnataka/root", CLUSTER, None)]
        for used, expect in ((799, []), (800, want), (801, want)):
            with self.subTest(used):
                self.assertEqual(self.found(self.root(used)), expect)

    def test_killswitch_threshold_and_node(self):
        for used, hits in ((899, []), (900, [("karnataka", "root", 90)])):
            self.assertEqual(self.root(used).killswitch_hits, hits)
        self.assertEqual(self.root(950, "bihar").killswitch_hits, [])
        no_nodes = copy.deepcopy(CFG)
        del no_nodes["disk"]["killswitch_nodes"]
        self.assertEqual(self.root(950, cfg=no_nodes).killswitch_hits, [])

    def test_scratch_is_the_fullest_scratch_volume(self):
        # by ratio, not by bytes; other claims and volumes without a size do not count
        summary = _summary(_volume(used=500, cap=1000), _volume(used=80, name="w"), _volume(used=99, name="other"),
                           dict(_volume(name="w"), capacityBytes=0), {"capacityBytes": GIB, "usedBytes": GIB})
        claims = [_claim("tuna-ci-scratch"), _claim("tuna-ci-scratch", name="w"), _claim("local-path", name="other")]
        ob = self.disk({"n": summary}, claims)
        self.assertEqual(self.found(ob), [("disk/n/tuna-ci-scratch", CLUSTER, None)])

    def test_missing_usage_counts_as_empty(self):
        bare = {"pvcRef": {"namespace": "tuna-ci", "name": "v"}, "capacityBytes": GIB}
        ob = self.disk({"a": {"node": {"fs": {"capacityBytes": GIB}}, "pods": [{"volume": [bare]}]},
                        "b": _summary(fs=900)})
        self.assertEqual([f.fp for f in ob.findings], ["disk/b/root"])

    def test_a_quiet_volume_or_node_does_not_stop_the_next(self):
        ob = self.disk({"a": _summary(_volume(used=90), fs=10), "b": _summary(fs=900)})
        self.assertEqual([f.fp for f in ob.findings], ["disk/a/tuna-ci-scratch", "disk/b/root"])
        ob = self.disk({"a": _summary(_volume(used=1), fs=900)})
        self.assertEqual([f.fp for f in ob.findings], ["disk/a/root"])


class HostDataBounds(Collect):
    def host(self, collector, generated_s=60, cfg=CFG, **head):
        data = {"generated_at": _ago(seconds=generated_s), "headroom": head}
        return self.collect(collector, {}, cfg, host_file=host_file(self, data))

    def var(self, free="99", measured_s=60, generated_s=60, cfg=CFG):
        return self.found(self.host("c_var", generated_s, cfg, measured_at=_ago(seconds=measured_s), var_free_gib=free))

    FP = [("var/karnataka", CLUSTER, None)]

    def test_var_free_threshold(self):
        for free, want in (("99", self.FP), ("100", []), ("101", [])):
            with self.subTest(free):
                self.assertEqual(self.var(free), want)

    def test_var_staleness(self):
        no_report = {k: v for k, v in CFG.items() if k != "report"}
        for cfg in (CFG, no_report):
            for field in ("measured_s", "generated_s"):
                self.assertEqual(self.var(cfg=cfg, **{field: 3600}), self.FP)
                with self.assertRaises(RuntimeError):
                    self.var(cfg=cfg, **{field: 3601})
        self.assertEqual(self.var(cfg=_cfg_with("report", host_stale_minutes=120), measured_s=3601), self.FP)


class NodeBounds(Collect):
    FP = [("node-restart/n", CLUSTER, None)]

    def event(self, t, field="lastTimestamp", node="n", source=None, **more):
        e = {"involvedObject": {"name": node}, "metadata": {}, "source": {"component": "kubelet"} if source is None else source}
        if field == "creationTimestamp":
            e["metadata"][field] = t
        elif field:
            e[field] = t
        e.update(more)
        return e

    def nodes(self, events=(), conditions=(), created=None, state=None, names=("n",)):
        nodes = [{"metadata": {"name": x, "creationTimestamp": created}, "status": {"conditions": list(conditions)}}
                 for x in names]
        paths = {"/api/v1/events": list(events), "/api/v1/nodes": nodes}
        return self.collect("c_nodes", paths, state=state)

    def test_restart_count(self):
        one, two, three = [[self.event(_ago(minutes=m)) for m in range(10, 10 + n)] for n in (1, 2, 3)]
        self.assertEqual(self.found(self.nodes(one)), [])
        self.assertEqual(self.found(self.nodes(two)), self.FP)
        self.assertEqual(self.found(self.nodes(three)), self.FP)
        self.assertEqual(self.found(self.nodes([one[0], one[0]])), [])

    def test_asks_for_the_kubelets_starting_events(self):
        kube = self.nodes().k
        self.assertIn("/api/v1/events?fieldSelector=involvedObject.kind%3DNode,reason%3DStarting", kube.asked)

    def test_restart_window(self):
        for hours, seconds, want in ((24, -60, self.FP), (24, 0, self.FP), (24, 60, [])):
            with self.subTest(seconds):
                old = _ago(hours=hours, seconds=seconds)
                self.assertEqual(self.found(self.nodes([self.event(old), self.event(_ago(minutes=1))])), want)

    def test_start_just_before_the_node_was_created(self):
        created = "2026-12-19T12:05:00Z"
        later = self.event("2026-12-19T13:00:00Z")
        for t, want in (("2026-12-19T11:59:00Z", []), ("2026-12-19T12:00:00Z", self.FP), ("2026-12-19T12:01:00Z", self.FP)):
            with self.subTest(t):
                self.assertEqual(self.found(self.nodes([self.event(t), later], created=created)), want)

    def test_where_a_start_comes_from_and_when(self):
        t, u = _ago(minutes=10), _ago(minutes=20)
        for field in ("eventTime", "lastTimestamp", "firstTimestamp", "creationTimestamp"):
            with self.subTest(field):
                self.assertEqual(self.found(self.nodes([self.event(t, field), self.event(u, field)])), self.FP)
        reporting = [self.event(x, source={}, reportingComponent="kubelet") for x in (t, u)]
        self.assertEqual(self.found(self.nodes(reporting)), self.FP)
        proxy = [self.event(x, source={"component": "kube-proxy"}) for x in (t, u)]
        self.assertEqual(self.found(self.nodes(proxy)), [])
        real = [self.event(t), self.event(u)]
        self.assertEqual(self.found(self.nodes(proxy[:1] + [self.event(None, None)] + real)), self.FP)

    def test_conditions(self):
        def cond(t, s):
            return {"type": t, "status": s}

        for t, s, bad in (("Ready", "True", False), ("Ready", "False", True), ("Ready", "Unknown", True),
                          ("MemoryPressure", "True", True), ("DiskPressure", "True", True), ("PIDPressure", "True", True),
                          ("NetworkUnavailable", "True", True), ("MemoryPressure", "False", False),
                          ("MemoryPressure", "Unknown", False), ("Other", "True", False), ("Other", "False", False)):
            with self.subTest((t, s)):
                got = self.found(self.nodes(conditions=[cond(t, s)]))
                self.assertEqual(got, [("node-condition/n/%s" % t, CLUSTER, None)] if bad else [])

    def test_state_without_starts_is_dropped(self):
        st = FakeState()
        st.data["node_starts"]["gone"] = []
        self.nodes(state=st)
        self.assertEqual(st.data["node_starts"], {})


class MutationScript(unittest.TestCase):
    """mutation.sh against a stub mutmut: it must not pass on output it cannot read."""

    BASELINE = "# header\nx_f 1 0\n"
    KILLED = "    observer.x_f__mutmut_1: killed\n"

    def check(self, results, *args):
        d = tempfile.TemporaryDirectory()
        self.addCleanup(d.cleanup)
        comp = os.path.join(d.name, "infrastructure", "cluster-observer")
        os.makedirs(os.path.join(comp, "src"))
        shutil.copy(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "mutation.sh"), comp)
        baseline = os.path.join(comp, "mutation-baseline.txt")
        with open(baseline, "w") as f:
            f.write(self.BASELINE)
        with open(os.path.join(d.name, "results"), "w") as f:
            f.write(results)
        stub = os.path.join(d.name, "mutmut")
        with open(stub, "w") as f:
            # like mutmut 3.10.0: `results` leaves killed mutants out unless --all is given
            f.write('#!/bin/sh\n[ "$1" = results ] || exit 0\n'
                    'if [ "${2:-}" = --all ]; then cat "%s/results"; else grep -v ": killed$" "%s/results" || :; fi\n'
                    % (d.name, d.name))
        os.chmod(stub, 0o755)
        r = subprocess.run(["sh", os.path.join(comp, "mutation.sh"), *args], capture_output=True, text=True,
                           env=dict(os.environ, PATH=d.name + os.pathsep + os.environ["PATH"]))
        with open(baseline) as f:
            return r, f.read()

    def test_within_the_baseline_passes(self):
        r, _ = self.check(self.KILLED + "    observer.x_f__mutmut_2: survived\n")
        self.assertEqual(r.returncode, 0, r.stderr)

    def test_every_mutant_killed_passes(self):
        r, _ = self.check(self.KILLED)
        self.assertEqual(r.returncode, 0, r.stderr)

    def test_more_survivors_than_the_baseline_fails(self):
        r, _ = self.check("    observer.x_f__mutmut_1: survived\n    observer.x_f__mutmut_2: survived\n")
        self.assertEqual(r.returncode, 1)
        self.assertIn("x_f: 2 survived (baseline 1)", r.stdout)

    def test_unreadable_or_unfinished_results_fail_and_keep_the_baseline(self):
        cases = {"empty": "", "other format": "observer.x_f #1 survived\n",
                 "not checked": self.KILLED + "    observer.x_f__mutmut_2: not checked\n",
                 "interrupted": self.KILLED + "    observer.x_f__mutmut_2: check was interrupted by user\n",
                 "segfault": self.KILLED + "    observer.x_f__mutmut_2: segfault\n",
                 "suspicious": self.KILLED + "    observer.x_f__mutmut_2: suspicious\n",
                 "unknown status": self.KILLED + "    observer.x_f__mutmut_2: lived\n"}
        for name, results in cases.items():
            for args in ((), ("--update",)):
                with self.subTest(name, args=args):
                    r, baseline = self.check(results, *args)
                    self.assertEqual(r.returncode, 1, r.stdout)
                    self.assertEqual(baseline, self.BASELINE)


class DeclaredQuotaHeadroom(unittest.TestCase):
    """The quota signal must not fire on what git itself declares (#145)."""

    def test_hive_lite_pvcs_leave_quota_headroom(self):
        app = os.path.join(os.path.dirname(__file__), "..", "..", "..", "apps", "hive-lite-reef")
        with open(os.path.join(app, "reef.yaml")) as f:
            declared = f.read().count("\nkind: PersistentVolumeClaim\n")
        with open(os.path.join(app, "namespace-guardrails.yaml")) as f:
            hard = int(f.read().split('persistentvolumeclaims: "')[1].split('"')[0])
        self.assertGreater(declared, 0)
        self.assertLess(100 * declared / hard, CFG["quota"]["used_pct"],
                        "%d PVCs declared, quota %d" % (declared, hard))


class Rollout(unittest.TestCase):
    """The CronJob runs observer.py from git on a public base image: no image to build or import (#256)."""

    @staticmethod
    def manifest(name):
        with open(os.path.join(os.path.dirname(__file__), "..", name)) as f:
            return "".join(line for line in f if not line.lstrip().startswith("#"))

    def test_kustomization_ships_the_script(self):
        entry = self.manifest("kustomization.yaml").split("- name: cluster-observer-code\n")
        self.assertEqual(len(entry), 2)
        entry = entry[1].split("\ncomponents:")[0]
        self.assertIn("namespace: cluster-observer\n", entry)
        self.assertIn("- src/observer.py\n", entry)
        self.assertIn("disableNameSuffixHash: true", entry)
        self.assertNotIn("IfNotPresent", entry)  # updates must apply

    def test_cronjob_runs_the_mounted_script(self):
        job = self.manifest("cronjob.yaml")
        self.assertIn('command: ["python3", "/app/observer.py"]', job)
        self.assertIn("- {name: code, mountPath: /app, readOnly: true}", job)
        self.assertRegex(job, r"- name: code\n +configMap: \{name: cluster-observer-code\}")

    def test_image_is_public_and_pinned_by_digest(self):
        images = re.findall(r"^ +image: (\S+)$", self.manifest("cronjob.yaml"), re.M)
        self.assertEqual(len(images), 1)
        self.assertRegex(images[0], r"@sha256:[0-9a-f]{64}$")
        self.assertFalse(images[0].startswith("localhost/"), images[0])


if __name__ == "__main__":
    unittest.main()
