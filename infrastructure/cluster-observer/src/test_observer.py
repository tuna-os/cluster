"""Unit tests for observer.py: python3 -m unittest discover -s src"""

import atexit
import datetime as dt
import json
import os
import re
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

    def run_disk(self, root_used, scratch_used=None, cfg=CFG):
        fx = dict(FIXTURE)
        vols = [_vol("tuna-ci", "runner-0", (scratch_used or 0) * self.GIB)] if scratch_used is not None else []
        fx["/api/v1/nodes/karnataka/proxy/stats/summary"] = {
            "node": {"fs": {"capacityBytes": 100 * self.GIB, "usedBytes": root_used * self.GIB}},
            "pods": [{"volume": vols}]}
        fx["/api/v1/persistentvolumeclaims"] = [
            {"metadata": {"namespace": "tuna-ci", "name": "runner-0"}, "spec": {"storageClassName": "tuna-ci-scratch"}}]
        ob = o.Observer(FakeKube(fx), cfg, FakeState(), NOW)
        ob.c_disk()
        return {f.fp: f for f in ob.findings}

    def test_below_threshold_is_quiet(self):
        self.assertEqual(self.run_disk(79, 79), {})

    def test_root_and_scratch_fire_at_80(self):
        fs = self.run_disk(80, 95)
        self.assertEqual(set(fs), {"disk/karnataka/root", "disk/karnataka/tuna-ci-scratch"})
        self.assertEqual(o.collector_of("disk/karnataka/root"), "disk")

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


class CacheSize(unittest.TestCase):
    def observe(self, desktop=10.0, gtk=10.0, generated="2026-12-19T22:25:00Z",
                measured="2026-12-19T18:20:00Z", host=...):
        if host is ...:
            head = {"disk_du_measured_at": measured, "cache_tuna_desktop_gib": desktop,
                    "cache_gtk_office_suite_gib": gtk}
            host = {"generated_at": generated, "headroom": {k: v for k, v in head.items() if v is not None}}
        ob = o.Observer(FakeKube(), dict(CFG, collectors=["cache"]), FakeState(), NOW,
                        host_file=host_file(self, host))
        ob.run()
        return ob

    def test_one_finding_per_cache_over_cap_and_margin(self):
        ob = self.observe(desktop=59.0, gtk=50.1)
        self.assertEqual([f.fp for f in ob.findings], ["cache/tuna-desktop", "cache/gtk-office-suite"])
        f = ob.findings[0]
        self.assertEqual((f.repo, f.namespace, f.collector), ("tuna-os/cluster", None, "cache"))
        self.assertIn("59.0 GiB", f.evidence[0])
        self.assertIn("40 GiB", f.evidence[0])
        self.assertIn("section \"Host\"", o.render_body(f, "x", NOW))
        self.assertEqual(ob.ok, {"cache"})

    def test_under_and_within_margin_are_clear(self):
        for size in (0.0, 39.0, 40.0, 45.0, 50.0):
            with self.subTest(size):
                ob = self.observe(desktop=size, gtk=size)
                self.assertEqual((ob.findings, ob.ok), ([], {"cache"}))

    def test_one_missing_size_still_files_the_other(self):
        ob = self.observe(desktop=59.0, gtk=None)
        self.assertEqual([f.fp for f in ob.findings], ["cache/tuna-desktop"])
        self.assertIn("cache", ob.errors)

    def test_missing_or_stale_data_is_not_clear(self):
        cases = {
            "no file": dict(host=None),
            "no headroom": dict(host={"generated_at": "2026-12-19T22:25:00Z", "headroom": None}),
            "no size": dict(gtk=None),
            "no timestamp": dict(measured=None),
            "old du": dict(measured="2026-12-19T09:00:00Z"),
            "stale ConfigMap": dict(generated="2026-12-19T21:00:00Z"),
        }
        for name, kw in cases.items():
            with self.subTest(name):
                ob = self.observe(**kw)
                self.assertEqual(ob.findings, [])
                self.assertNotIn("cache", ob.ok)
                self.assertIn("cache", ob.errors)

    def test_caps_match_the_pruner(self):
        path = os.path.join(os.path.dirname(__file__), "..", "..", "pac-tuna-os", "cache-pruner.yaml")
        with open(path) as f:
            block = re.search(r"^  caps-karnataka: \|\n((?:    .*\n)+)", f.read(), re.M)[1]
        pruned = {name.removesuffix("-cache"): int(cap) for name, cap, *_ in map(str.split, block.splitlines())}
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


def observed():
    st = FakeState()
    healthy = dict(HOST, headroom=dict(HOST["headroom"], var_free_gib="345", cache_tuna_desktop_gib=1.0,
                                       cache_gtk_office_suite_gib=1.0, disk_du_measured_at="2026-12-19T18:20:00Z"))
    ob = o.Observer(FakeKube(), CFG, st, NOW, host_file=host_file(None, healthy))
    ob.run()
    return ob, st


def build(ob, links=None, host=HOST):
    nss = [n["metadata"]["name"] for n in FIXTURE["/api/v1/namespaces"]]
    private = [n for n in nss if not ob.public(n) and n not in o.SYSTEM_NAMESPACES]
    public = [f for f in ob.findings if ob.public(f.namespace)]
    r = o.build_report(ob, public, links or {}, host, private, NOW)
    return r, o.render_report_md(r, CFG), json.dumps(r)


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


if __name__ == "__main__":
    unittest.main()
