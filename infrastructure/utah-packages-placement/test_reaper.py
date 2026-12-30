import os
import re
import subprocess
import tempfile
import textwrap
import unittest
from pathlib import Path


MANIFEST = Path(__file__).with_name("reaper.yaml")

# PVC rows as the script's jsonpath prints them: name, owning run, its uid.
# mock-root volumes are owned by their pod, so they have no run.
PVCS = (
    "pvc-done run-done uid-1",
    "pvc-running run-running uid-2",
    "pvc-reused run-reused uid-old",
    "pvc-gone run-gone uid-4",
    "pvc-mock-root  ",
)
RUNS = {
    "run-done": "uid-1 2026-12-30T10:00:00Z",
    "run-running": "uid-2 ",
    "run-reused": "uid-new 2026-12-30T10:00:00Z",
}


class Reaper(unittest.TestCase):
    def run_reaper(self):
        match = re.search(
            r"(?m)^              command:\n"
            r"                - /bin/sh\n"
            r"                - -c\n"
            r"                - \|\n"
            r"((?:(?:                  .*)?(?:\n|$))*)",
            MANIFEST.read_text(),
        )
        self.assertIsNotNone(match, "reaper shell command not found")
        script = textwrap.dedent(match.group(1))

        with tempfile.TemporaryDirectory() as temp_dir:
            temp = Path(temp_dir)
            log = temp / "kubectl.log"
            runs = "".join(
                f'      {name}) printf "%s" "{row}" ;;\n' for name, row in RUNS.items()
            )
            (temp / "kubectl").write_text(
                "#!/bin/sh\n"
                'printf "%s\\n" "$*" >> "$KUBECTL_LOG"\n'
                'case "$1 $2" in\n'
                '  "get persistentvolumeclaims")\n'
                + "".join(f'    echo "{row}"\n' for row in PVCS)
                + "    ;;\n"
                '  "get pipelinerun")\n'
                '    case "$3" in\n' + runs + "    esac\n"
                "    ;;\n"
                "esac\n"
            )
            (temp / "kubectl").chmod(0o755)
            result = subprocess.run(
                ["/bin/sh", "-c", script],
                env={**os.environ, "PATH": f"{temp}:{os.environ['PATH']}", "KUBECTL_LOG": str(log)},
                capture_output=True,
                text=True,
                check=False,
            )
            calls = log.read_text().splitlines()

        self.assertEqual(result.returncode, 0, result.stderr)
        return calls

    def test_deletes_only_scratch_volumes_of_finished_runs(self):
        calls = self.run_reaper()
        self.assertEqual(
            [c for c in calls if c.startswith("delete ")],
            ["delete persistentvolumeclaim -n default-tenant pvc-done --ignore-not-found --wait=false"],
        )
        listing = [c for c in calls if c.startswith("get persistentvolumeclaims ")]
        self.assertEqual(len(listing), 1, calls)
        self.assertIn('.items[?(@.spec.storageClassName=="konflux-scratch")]', listing[0])

    def test_role_allows_what_the_script_does(self):
        manifest = MANIFEST.read_text()
        self.assertIn("resources: [persistentvolumeclaims]\n    verbs: [list, delete]", manifest)
        self.assertIn('apiGroups: [tekton.dev]\n    resources: [pipelineruns]\n    verbs: [get]', manifest)


if __name__ == "__main__":
    unittest.main()
