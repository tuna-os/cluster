"""The PaC watcher must run with Guaranteed QoS (issue #280).

Without requests its pod is BestEffort, among the first the kernel kills when
the node runs out of memory.

python3 scripts/test_pac_watcher_resources.py
"""

import re
import unittest
from pathlib import Path

LAYER = Path(__file__).resolve().parent.parent / "infrastructure/tekton-config"
MANIFEST = "pipelines-as-code-watcher.yaml"


class WatcherResources(unittest.TestCase):
    def test_layer_applies_the_manifest(self):
        kustomization = (LAYER / "kustomization.yaml").read_text()
        self.assertIn(f"  - {MANIFEST}\n", kustomization)

    def test_guaranteed_qos(self):
        text = (LAYER / MANIFEST).read_text()
        self.assertRegex(text, r"(?m)^ +- name: pac-watcher$")
        found = dict(re.findall(r"(?m)^ +(requests|limits): \{(.+)\}$", text))
        self.assertRegex(found.get("requests", ""), r"^cpu: \w+, memory: \w+$")
        self.assertEqual(found.get("limits"), found["requests"])


if __name__ == "__main__":
    unittest.main()
