"""Checks the ARC layer does not apply the unapproved runner quota."""

import re
import unittest
from pathlib import Path


MANIFEST = Path(__file__).with_name("kustomization.yaml")


class ArcRunnerKustomization(unittest.TestCase):
    def test_does_not_apply_runner_quota(self):
        manifest = MANIFEST.read_text()
        resources = re.search(
            r"(?ms)^resources:\n((?:[ \t]+-[^\n]*\n)+)", manifest
        )
        self.assertIsNotNone(resources)
        self.assertNotRegex(
            resources.group(1),
            r"(?m)^[ \t]+-[ \t]+resourcequota\.yaml[ \t]*$",
        )


if __name__ == "__main__":
    unittest.main()
