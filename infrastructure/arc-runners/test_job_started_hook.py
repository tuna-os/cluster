"""Runs the tuna-iso-gpu job-started hook from runner-sets.yaml with bash.

python3 infrastructure/arc-runners/test_job_started_hook.py
"""

import os
import re
import subprocess
import textwrap
import unittest
from pathlib import Path


MANIFEST = Path(__file__).with_name("runner-sets.yaml")

ISO_BUILDER = "tuna-os/iso-builder"
TUNAOS = "tuna-os/tunaOS"
INSTALLER = "tuna-os/installer"
DISPATCH = "workflow_dispatch"
DEV = "refs/heads/dev"
MAIN = "refs/heads/main"
TOPIC = "refs/heads/topic"
WORKFLOWS = f"{TUNAOS}/.github/workflows"
ICEFISH = f"{WORKFLOWS}/build-icefish.yml"


def hook_script():
    match = re.search(
        r"(?m)^ {14}- name: TUNA_ISO_JOB_STARTED_HOOK\n"
        r" {16}value: \|\n"
        r"((?: {18}.*\n|\n)+)",
        MANIFEST.read_text(),
    )
    if match is None:
        raise AssertionError("TUNA_ISO_JOB_STARTED_HOOK not found")
    return textwrap.dedent(match.group(1))


class JobStartedHook(unittest.TestCase):
    def run_hook(self, repo=None, event=None, ref=None, workflow_ref=None):
        env = {"PATH": os.environ["PATH"]}
        for name, value in (
            ("GITHUB_REPOSITORY", repo),
            ("GITHUB_EVENT_NAME", event),
            ("GITHUB_REF", ref),
            ("GITHUB_WORKFLOW_REF", workflow_ref),
        ):
            if value is not None:
                env[name] = value
        return subprocess.run(
            ["bash", "-c", hook_script()], env=env, capture_output=True, text=True
        )

    def test_admits(self):
        for job in (
            (ISO_BUILDER, DISPATCH, MAIN),
            (ISO_BUILDER, DISPATCH, TOPIC),
            (INSTALLER, DISPATCH, DEV),
            (TUNAOS, "push", MAIN, f"{ICEFISH}@{MAIN}"),
            (TUNAOS, "schedule", MAIN, f"{ICEFISH}@{MAIN}"),
            (TUNAOS, DISPATCH, MAIN, f"{ICEFISH}@{MAIN}"),
            (TUNAOS, DISPATCH, TOPIC, f"{ICEFISH}@{TOPIC}"),
        ):
            with self.subTest(job=job):
                result = self.run_hook(*job)
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertIn(f"admitted {job[1]} from {job[0]}@{job[2]}", result.stdout)

    def assert_refused(self, job, reason):
        with self.subTest(job=job):
            result = self.run_hook(*job)
            self.assertEqual(result.returncode, 1, result.stdout)
            self.assertIn("::error::tuna-iso-gpu runner refused this job: ", result.stderr)
            self.assertIn(reason, result.stderr)

    def test_refuses_other_events(self):
        for repo, ref in ((ISO_BUILDER, MAIN), (INSTALLER, DEV)):
            for event in ("pull_request", "pull_request_target", "push", "schedule", "", None):
                self.assert_refused(
                    (repo, event, ref),
                    f"event '{event or ''}' of {repo} is not workflow_dispatch",
                )

    def test_refuses_other_tunaos_events(self):
        for event in ("pull_request", "pull_request_target", "merge_group", "", None):
            self.assert_refused(
                (TUNAOS, event, MAIN, f"{ICEFISH}@{MAIN}"),
                f"event '{event or ''}' of {TUNAOS} is not push, schedule or workflow_dispatch",
            )

    def test_refuses_tunaos_push_off_main(self):
        for ref in (TOPIC, "refs/heads/main2", "refs/heads/x/main", "refs/tags/main", "", None):
            self.assert_refused(
                (TUNAOS, "push", ref, f"{ICEFISH}@{ref or ''}"),
                f"push ref '{ref or ''}' of {TUNAOS} is not {MAIN}",
            )

    def test_refuses_other_tunaos_workflows(self):
        for event in ("push", "schedule", DISPATCH):
            for workflow_ref in (
                f"{WORKFLOWS}/image-installer.yml@{MAIN}",
                f"{WORKFLOWS}/x-build-icefish.yml@{MAIN}",
                f"{WORKFLOWS}/build-icefish.yml.yml@{MAIN}",
                f"someone/tunaOS/.github/workflows/build-icefish.yml@{MAIN}",
                f"{WORKFLOWS}/other.yml@refs/heads/{ICEFISH}@x",
                "",
                None,
            ):
                self.assert_refused(
                    (TUNAOS, event, MAIN, workflow_ref),
                    f"workflow '{workflow_ref or ''}' is not {ICEFISH}",
                )

    def test_refuses_installer_off_dev(self):
        for ref in (MAIN, "refs/heads/dev2", "refs/heads/x/dev", "refs/tags/dev", "", None):
            self.assert_refused(
                (INSTALLER, DISPATCH, ref), f"ref '{ref or ''}' of {INSTALLER} is not {DEV}"
            )

    def test_refuses_other_repositories(self):
        for repo in (
            "tuna-os/cluster",
            "tuna-os/installer-fork",
            "someone/installer",
            "someone/tunaOS",
            "",
            None,
        ):
            self.assert_refused((repo, DISPATCH, DEV), f"repository '{repo or ''}' is not ")


if __name__ == "__main__":
    unittest.main()
