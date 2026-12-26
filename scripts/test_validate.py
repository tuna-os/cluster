"""Tests for the stage handling of validate.sh and the pipeline that calls it.

validate.sh runs with a PATH that holds only stubs and the few tools it needs,
so neither ruff nor the other validators have to be installed.
"""

import re
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent


class ValidateTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.tmp = Path(tmp.name)
        self.bin = self.tmp / "bin"
        self.bin.mkdir()
        self.ruff_args = self.tmp / "ruff-args"
        for tool in ("awk", "basename", "dirname", "find", "grep", "mkdir", "rm",
                     "sed", "sh", "sort", "tr"):
            (self.bin / tool).symlink_to(shutil.which(tool))

    def stub(self, name, body="exit 0"):
        path = self.bin / name
        path.write_text(f"#!/bin/sh\n{body}\n")
        path.chmod(0o755)

    def stub_ruff(self, status):
        self.stub("ruff", f'echo "$@" >> "{self.ruff_args}"\nexit {status}')

    def validate(self, stage, repo=REPO):
        return subprocess.run(
            ["/bin/sh", str(repo / "scripts/validate.sh"), stage],
            env={"PATH": str(self.bin)},
            capture_output=True,
            text=True,
            timeout=60,
        )

    def empty_repo(self):
        """A copy of validate.sh in a repository where every other stage passes."""
        repo = self.tmp / "repo"
        (repo / "scripts").mkdir(parents=True)
        (repo / "tests").mkdir()
        (repo / "clusters/home").mkdir(parents=True)
        (repo / "clusters/home/kustomization.yaml").write_text("resources: []\n")
        (repo / "tests/cache-pruner.sh").write_text("#!/bin/sh\nexit 0\n")
        shutil.copy(REPO / "scripts/validate.sh", repo / "scripts/validate.sh")
        for tool in ("kustomize", "kubeconform", "gitleaks", "python3"):
            self.stub(tool)
        return repo

    def test_lint_runs_ruff_on_the_python_code(self):
        self.stub_ruff(0)
        result = self.validate("lint")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(self.ruff_args.read_text(),
                         "check --no-cache infrastructure scripts\n")

    def test_lint_fails_when_ruff_fails(self):
        self.stub_ruff(1)
        result = self.validate("lint")
        self.assertEqual(result.returncode, 1, result.stderr)
        self.assertIn("FAIL: ruff check", result.stderr)

    def test_lint_fails_without_ruff(self):
        result = self.validate("lint")
        self.assertEqual(result.returncode, 1, result.stderr)
        self.assertIn("FAIL: ruff is not installed", result.stderr)

    def test_all_fails_when_ruff_fails(self):
        repo = self.empty_repo()
        self.stub_ruff(1)
        result = self.validate("all", repo)
        self.assertEqual(result.returncode, 1, result.stderr)
        self.assertIn("FAIL: ruff check", result.stderr)

    def test_all_skips_lint_without_ruff(self):
        result = self.validate("all", self.empty_repo())
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("SKIP: ruff not installed", result.stderr)

    def test_tests_stage_runs_every_directory_with_tests(self):
        args = self.tmp / "python-args"
        self.stub("python3", f'echo "$@" >> "{args}"')
        result = self.validate("tests")
        self.assertEqual(result.returncode, 0, result.stderr)
        run = set(re.findall(r" discover -s (\S+) ", args.read_text()))
        have = {str(f.parent.relative_to(REPO))
                for top in ("infrastructure", "apps", "scripts")
                for f in (REPO / top).rglob("test_*.py")}
        self.assertEqual(have - run, set())

    def test_required_check_runs_every_stage(self):
        pipeline = (REPO / ".tekton/pull-request.yaml").read_text()
        stages = re.findall(r"^ +exec sh scripts/validate\.sh ([\w-]+)$", pipeline, re.M)
        self.assertEqual(stages, ["lint", "render", "schemas", "secrets", "tests", "cache-pruner"])


if __name__ == "__main__":
    unittest.main()
