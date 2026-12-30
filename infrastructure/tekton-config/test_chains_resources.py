"""The Tekton Chains controller must run with Guaranteed QoS (issue #282).

Without requests its pod is BestEffort, among the first the kernel kills when
the node runs out of memory.

python3 infrastructure/tekton-config/test_chains_resources.py
"""

import re
import unittest
from pathlib import Path


HERE = Path(__file__).parent


class ChainsResources(unittest.TestCase):
    def test_guaranteed_qos(self):
        manifest = HERE / "chains-controller.yaml"
        self.assertIn(manifest.name, (HERE / "kustomization.yaml").read_text())
        found = dict(re.findall(r"(?m)^ +(requests|limits): (\{.*\})$", manifest.read_text()))
        self.assertRegex(found.get("requests", ""), r"^\{cpu: \w+, memory: \w+\}$")
        self.assertEqual(found.get("limits"), found.get("requests"))


if __name__ == "__main__":
    unittest.main()
