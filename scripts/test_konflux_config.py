"""The limit this repository sets on the operator-owned Konflux CR."""

import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MANIFEST = ROOT / "infrastructure/konflux-config/konflux.yaml"


class BuildServiceMemory(unittest.TestCase):
    def test_manager_limit_is_above_the_limit_it_was_oomkilled_at(self):
        text = MANIFEST.read_text()
        path = r"buildService:\s+spec:\s+buildControllerManager:\s+manager:\s+resources:\s+limits:\s+memory: (\d+)Gi\n"
        found = re.search(path, text)
        self.assertIsNotNone(found)
        self.assertGreaterEqual(int(found.group(1)) * 1024, 1024)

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
