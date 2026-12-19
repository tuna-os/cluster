"""Unit tests for observer.py: python3 -m unittest discover -s src"""

import datetime as dt
import json
import os
import unittest

import observer as o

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


if __name__ == "__main__":
    unittest.main()
