import re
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

    def test_karnataka_job_mounts_every_capped_volume(self):
        # prune.sh only warns "not mounted, skipped" for a missing mount.
        text = (REPO / "infrastructure/pac-tuna-os/cache-pruner.yaml").read_text()
        block = re.search(r"^  caps-karnataka: \|\n((?:    .*\n)+)", text, re.M)[1]
        caps = {line.split()[0]: line.split()[2:] for line in block.splitlines()}
        job = next(d for d in text.split("\n---\n")
                   if "name: pac-cache-pruner-karnataka," in d)
        mounts = dict(re.findall(r"\{name: ([\w-]+), mountPath: /caches/([\w-]+)\}", job))
        volumes = dict(re.findall(
            r"- name: ([\w-]+)\n +hostPath: \{path: ([^,]+), type: Directory\}", job))

        self.assertIn("hive-lite-cache", caps)
        self.assertEqual({name: name for name in caps}, mounts)
        for name, paths in caps.items():
            self.assertIn(volumes.get(name), paths, name)

    def test_karnataka_caps_are_lowered(self):
        # tuna-os/cluster#313: karnataka's /var is short of space.
        text = (REPO / "infrastructure/pac-tuna-os/cache-pruner.yaml").read_text()
        block = re.search(r"^  caps-karnataka: \|\n((?:    .*\n)+)", text, re.M)[1]
        caps = {line.split()[0]: int(line.split()[1]) for line in block.splitlines()}
        self.assertEqual(caps, {"tuna-desktop-cache": 20, "gtk-office-suite-cache": 20,
                                "hive-lite-cache": 15})


if __name__ == "__main__":
    unittest.main()
