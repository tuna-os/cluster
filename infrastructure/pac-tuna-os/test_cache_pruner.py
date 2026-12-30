import subprocess
import unittest
from pathlib import Path


REPO = Path(__file__).resolve().parents[2]


class CachePruner(unittest.TestCase):
    def test_cache_pruner_script(self):
        # A missing tool fails here rather than skipping: this is how the
        # required check runs the pruner tests.
        result = subprocess.run(
            ["sh", "tests/cache-pruner.sh"],
            cwd=REPO,
            capture_output=True,
            text=True,
            errors="replace",
            timeout=600,
        )
        self.assertEqual(
            result.returncode,
            0,
            f"tests/cache-pruner.sh failed\n--- stdout ---\n{result.stdout}\n"
            f"--- stderr ---\n{result.stderr}",
        )


if __name__ == "__main__":
    unittest.main()
