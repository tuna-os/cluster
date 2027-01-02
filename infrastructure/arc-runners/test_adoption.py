"""Flux manages the `arc` release only (issue #279).

The runner sets stay suspended and the tuna-ci quota stays out until someone
adopts them on purpose. A change that does so, or that suspends `arc` to undo
the adoption (README.md "ARC runner sets"), updates this test with it.

python3 infrastructure/arc-runners/test_adoption.py
"""

import re
import unittest
from pathlib import Path


HERE = Path(__file__).parent


def documents(path):
    """The YAML documents of a file, without comment lines."""
    text = re.sub(r"(?m)^\s*#.*\n", "", path.read_text())
    return [d for d in re.split(r"(?m)^---\n", text) if d.strip()]


def releases(filename):
    """HelmRelease name -> its document."""
    return {
        re.search(r"(?m)^  name: (\S+)", d).group(1): d
        for d in documents(HERE / filename)
    }


class Adoption(unittest.TestCase):
    def test_flux_kustomization_is_active(self):
        path = HERE.parents[1] / "clusters/home/infrastructure.yaml"
        (doc,) = [d for d in documents(path) if "  name: infra-arc-runners\n" in d]
        self.assertIn("\n  suspend: false\n", doc)

    def test_controller_is_active_and_rolls_back(self):
        arc = releases("controller.yaml")["arc"]
        self.assertIn("\n  suspend: false\n", arc)
        self.assertIn(
            "\n    remediation:\n"
            "      retries: 1\n"
            "      strategy: rollback\n"
            "      remediateLastFailure: true\n",
            arc,
        )

    def test_runner_sets_stay_suspended(self):
        found = releases("runner-sets.yaml")
        self.assertEqual(len(found), 4)
        for name, doc in found.items():
            self.assertIn("\n  suspend: true\n", doc, name)

    def test_quota_is_not_applied(self):
        (doc,) = documents(HERE / "kustomization.yaml")
        self.assertNotIn("resourcequota.yaml", doc)


if __name__ == "__main__":
    unittest.main()
