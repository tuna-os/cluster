"""Checks the ARC layer adoption and quota configuration."""

import re
import unittest
from pathlib import Path


ARC_RUNNERS = Path(__file__).parent
CLUSTERS = ARC_RUNNERS.parents[1] / "clusters" / "home"


class ArcRunnerKustomization(unittest.TestCase):
    def assert_suspend(self, manifest, kind, name, expected):
        documents = re.split(r"(?m)^---\s*$", manifest.read_text())
        matches = [
            document
            for document in documents
            if re.search(rf"(?m)^kind: {re.escape(kind)}$", document)
            and re.search(rf"(?m)^  name: {re.escape(name)}$", document)
        ]
        self.assertEqual(len(matches), 1, f"{kind} {name} should appear once")
        suspend = re.search(r"(?m)^  suspend: (true|false)$", matches[0])
        self.assertIsNotNone(suspend, f"{kind} {name} must set suspend")
        self.assertEqual(suspend.group(1), expected, f"{kind} {name}")

    def test_adopts_only_iso_gpu(self):
        runner_sets = ARC_RUNNERS / "runner-sets.yaml"
        controller = ARC_RUNNERS / "controller.yaml"
        infrastructure = CLUSTERS / "infrastructure.yaml"

        self.assert_suspend(runner_sets, "HelmRelease", "tuna-iso-gpu", "false")
        for name in ("tuna-ci-24-04", "tuna-ci-26-04", "tuna-ci-bihar"):
            self.assert_suspend(runner_sets, "HelmRelease", name, "true")
        self.assert_suspend(controller, "HelmRelease", "arc", "true")
        self.assert_suspend(
            infrastructure, "Kustomization", "infra-arc-runners", "false"
        )

    def test_does_not_apply_runner_quota(self):
        manifest = (ARC_RUNNERS / "kustomization.yaml").read_text()
        resources = re.search(
            r"(?ms)^resources:\n((?:[ \t]+-[^\n]*\n)+)", manifest
        )
        self.assertIsNotNone(resources)
        self.assertNotRegex(
            resources.group(1),
            r"(?m)^[ \t]+-[ \t]+resourcequota\.yaml[ \t]*$",
        )

    def test_rollback_suspends_flux_before_helm_rollback(self):
        readme = (ARC_RUNNERS.parents[1] / "README.md").read_text()
        section = readme.split("## ARC runner sets\n", 1)[1].split(
            "\n## ", 1
        )[0]
        history = section.index("helm history tuna-iso-gpu -n tuna-ci")
        suspension = section.index("suspend: true", history)
        confirmation = section.index("Confirm", suspension)
        rollback = section.index(
            "helm rollback tuna-iso-gpu -n tuna-ci", confirmation
        )

        self.assertIn("before adoption", section[:history].lower())
        self.assertIn("<revision>", section[rollback:])


if __name__ == "__main__":
    unittest.main()
