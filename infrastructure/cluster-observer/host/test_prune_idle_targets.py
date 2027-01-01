"""karnataka's build-output cleanup keeps the scratch disk (disk/karnataka/root) in bounds."""
import pathlib
import subprocess
import unittest

REPO = pathlib.Path(__file__).resolve().parents[3]


class PruneIdleTargets(unittest.TestCase):
    def test_script(self):
        result = subprocess.run(
            ["bash", "tests/prune-idle-targets.sh"], cwd=REPO, capture_output=True, text=True, timeout=120)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)


if __name__ == "__main__":
    unittest.main()
