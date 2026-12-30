"""What this repository sets on the operator-owned Konflux CR (issue #270).

The build-service controller must run with Guaranteed QoS: when the node runs
out of memory, a higher limit alone does not protect its pod.
"""

import re
import textwrap
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MANIFEST = ROOT / "infrastructure/konflux-config/konflux.yaml"


def manager_resources():
    """build-service's manager `resources`, as {"requests": {...}, "limits": {...}}."""
    path = r"buildService:\s+spec:\s+buildControllerManager:\s+manager:\s+"
    match = re.search(path + r"resources:\n((?:(?P<i> +).*\n)(?:(?P=i).*\n)*)", MANIFEST.read_text())
    found = {}
    section = None
    for line in textwrap.dedent(match.group(1) if match else "").splitlines():
        key, _, value = line.strip().partition(":")
        if not line.startswith(" "):
            section = found.setdefault(key, {})
        else:
            section[key] = value.strip().strip('"')
    return found


class BuildServiceResources(unittest.TestCase):
    def test_guaranteed_qos(self):
        found = manager_resources()
        self.assertEqual(sorted(found.get("requests", {})), ["cpu", "memory"])
        self.assertEqual(found.get("limits"), found.get("requests"))

    def test_memory_limit_is_at_least_the_upstream_default(self):
        self.assertEqual(manager_resources().get("limits", {}).get("memory"), "1Gi")

    def test_cr_is_never_pruned(self):
        # Deleting the Konflux CR uninstalls Konflux.
        self.assertIn("kustomize.toolkit.fluxcd.io/prune: disabled", MANIFEST.read_text())

    def test_flux_applies_the_layer(self):
        flux = (ROOT / "clusters/home/infrastructure.yaml").read_text()
        self.assertIn("path: ./infrastructure/konflux-config\n", flux)

    def test_layer_needs_a_code_owner_review(self):
        # The CR drives the whole Konflux install: any field can be set here.
        owners = (ROOT / ".github/CODEOWNERS").read_text()
        self.assertRegex(owners, r"(?m)^/infrastructure/konflux-config/\s+@hanthor$")
        policy = (ROOT / "GUARDED_PATHS.md").read_text()
        self.assertIn("\n| `infrastructure/konflux-config/**` |", policy)


if __name__ == "__main__":
    unittest.main()
