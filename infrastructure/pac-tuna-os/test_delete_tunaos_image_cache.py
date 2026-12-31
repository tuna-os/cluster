"""The one-off Job that deletes the retired tunaos-image-cache PVC (#215)."""

import json
import os
import re
import shutil
import subprocess
import tempfile
import textwrap
import unittest
from pathlib import Path


MANIFEST = Path(__file__).with_name("delete-tunaos-image-cache.yaml")
PVC = "tunaos-image-cache"

FAKE_KUBECTL = """#!/bin/sh
printf '%s\\n' "$*" >> "$STATE/log"
case "$1 $2" in
  "get pvc")
    [ -z "$FAIL_GET" ] || exit 1
    [ -e "$STATE/deleted" ] || echo persistentvolumeclaim/tunaos-image-cache ;;
  "get pipelineruns.tekton.dev"|"get taskruns.tekton.dev")
    kind=${2%%.*}
    [ "$FAIL_LIST" != "$kind" ] || exit 1
    cat "$STATE/$kind" ;;
  "delete pvc") [ -n "$STUCK" ] || : > "$STATE/deleted" ;;
  *) exit 2 ;;
esac
"""


def run(mentions, finished):
    status = {"completionTime": "2026-12-01T00:00:00Z"} if finished else {}
    claim = PVC if mentions else "go-cache"
    return {
        "metadata": {"name": "r"},
        "spec": {"workspaces": [{"persistentVolumeClaim": {"claimName": claim}}]},
        "status": status,
    }


class Manifest(unittest.TestCase):
    def test_job_is_listed_one_off_and_narrowly_granted(self):
        manifest = MANIFEST.read_text()
        kustomization = MANIFEST.with_name("kustomization.yaml").read_text()
        self.assertIn(f"- {MANIFEST.name}", kustomization)
        self.assertIn("kind: Job\n", manifest)
        self.assertNotIn("kind: CronJob", manifest)
        self.assertNotIn("ttlSecondsAfterFinished:", manifest)
        self.assertEqual(
            re.findall(r"(?m)^    (?:resources|resourceNames|verbs): .*", manifest),
            [
                "    resources: [persistentvolumeclaims]",
                f"    resourceNames: [{PVC}]",
                "    verbs: [get, delete]",
                "    resources: [pipelineruns, taskruns]",
                "    verbs: [list]",
            ],
        )


# The Job's image has jq; the CI test image (python slim) does not.
@unittest.skipUnless(shutil.which("jq"), "jq is not installed")
class Script(unittest.TestCase):
    def run_job(self, pipelineruns=(), taskruns=(), absent=False, raw=None, **env):
        match = re.search(
            r"(?m)^ +- -c\n +- \|\n((?:(?: {14}.*)?\n)*(?: {14}.*)?)",
            MANIFEST.read_text(),
        )
        self.assertIsNotNone(match, "Job shell command not found")
        with tempfile.TemporaryDirectory() as temp_dir:
            state = Path(temp_dir)
            for name, body in (("kubectl", FAKE_KUBECTL), ("sleep", "#!/bin/sh\n")):
                (state / name).write_text(body)
                (state / name).chmod(0o755)
            for kind, items in (("pipelineruns", pipelineruns), ("taskruns", taskruns)):
                (state / kind).write_text(json.dumps({"items": list(items)}))
            if raw is not None:
                (state / "taskruns").write_text(raw)
            if absent:
                (state / "deleted").touch()
            result = subprocess.run(
                ["/bin/sh", "-c", textwrap.dedent(match.group(1))],
                env={
                    **os.environ,
                    "PATH": f"{state}:{os.environ['PATH']}",
                    "STATE": str(state),
                    "FAIL_GET": "",
                    "FAIL_LIST": "",
                    "STUCK": "",
                    **env,
                },
                capture_output=True,
                text=True,
                check=False,
                timeout=60,
            )
            calls = (state / "log").read_text().splitlines()
        return result, [c for c in calls if c.startswith("delete ")]

    def assert_refused(self, **kwargs):
        result, deletes = self.run_job(**kwargs)
        self.assertNotEqual(result.returncode, 0, result.stdout)
        self.assertEqual(deletes, [])

    def test_deletes_the_claim_when_only_finished_runs_mention_it(self):
        result, deletes = self.run_job(
            pipelineruns=[run(True, True), run(False, False)],
            taskruns=[run(True, True)],
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(
            deletes, [f"delete pvc {PVC} -n pac-tuna-os --wait=false"]
        )
        self.assertIn(f"deleted PVC {PVC}", result.stdout)

    def test_absent_claim_succeeds_without_deleting(self):
        result, deletes = self.run_job(absent=True)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(deletes, [])

    def test_unfinished_run_that_mentions_the_claim_blocks(self):
        self.assert_refused(pipelineruns=[run(True, False)])
        self.assert_refused(taskruns=[run(True, False)])

    def test_failed_or_unreadable_lookups_block(self):
        self.assert_refused(FAIL_GET="1")
        self.assert_refused(FAIL_LIST="pipelineruns")
        self.assert_refused(FAIL_LIST="taskruns")
        for raw in ("", "not json", "{}"):
            self.assert_refused(raw=raw)

    def test_claim_that_stays_fails_the_job(self):
        result, deletes = self.run_job(STUCK="1")
        self.assertNotEqual(result.returncode, 0, result.stdout)
        self.assertEqual(len(deletes), 1)


if __name__ == "__main__":
    unittest.main()
