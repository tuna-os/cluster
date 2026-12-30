"""The Tekton Pipelines controller must run with Guaranteed QoS (issue #283).

Without requests its pod is BestEffort, among the first the kernel kills when
the node runs out of memory.

python3 infrastructure/tekton-config/test_controller_resources.py
"""

import re
import unittest
from pathlib import Path


HERE = Path(__file__).parent
MANIFEST = HERE / "controller-resources.yaml"


def resources(kind):
    """The container's `requests` or `limits` mapping, as written."""
    text = MANIFEST.read_text() if MANIFEST.exists() else ""
    match = re.search(rf"(?m)^ +{kind}: \{{(.*)\}}$", text)
    if not match:
        return {}
    return dict(item.strip().split(": ", 1) for item in match.group(1).split(","))


class ControllerResources(unittest.TestCase):
    def test_guaranteed_qos(self):
        requests = resources("requests")
        self.assertEqual(sorted(requests), ["cpu", "memory"])
        self.assertEqual(resources("limits"), requests)

    def test_applied_by_the_layer(self):
        layer = (HERE / "kustomization.yaml").read_text()
        self.assertIn(f"- {MANIFEST.name}\n", layer)


if __name__ == "__main__":
    unittest.main()
