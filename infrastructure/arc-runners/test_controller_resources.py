"""The ARC controller must run with Guaranteed QoS (issue #269).

Without requests its pod is BestEffort, the first one the kernel kills when the
node runs out of memory.

python3 infrastructure/arc-runners/test_controller_resources.py
"""

import re
import textwrap
import unittest
from pathlib import Path


MANIFEST = Path(__file__).with_name("controller.yaml")


def resources():
    """The chart's `resources` value, as {"requests": {...}, "limits": {...}}."""
    match = re.search(r"(?m)^ {4}resources:\n((?: {6,}.*\n)+)", MANIFEST.read_text())
    found = {}
    section = None
    for line in textwrap.dedent(match.group(1) if match else "").splitlines():
        key, _, value = line.strip().partition(":")
        if not line.startswith(" "):
            section = found.setdefault(key, {})
        else:
            section[key] = value.strip().strip('"')
    return found


class ControllerResources(unittest.TestCase):
    def test_guaranteed_qos(self):
        found = resources()
        self.assertEqual(sorted(found.get("requests", {})), ["cpu", "memory"])
        self.assertEqual(found.get("limits"), found.get("requests"))


if __name__ == "__main__":
    unittest.main()
