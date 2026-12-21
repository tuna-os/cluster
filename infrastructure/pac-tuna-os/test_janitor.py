import os
import re
import subprocess
import tempfile
import textwrap
import unittest
from pathlib import Path


MANIFEST = Path(__file__).with_name("janitor.yaml")


class Janitor(unittest.TestCase):
    def test_pvc_access_is_limited_and_age_is_documented(self):
        manifest = MANIFEST.read_text()
        self.assertIn(
            "resources: [persistentvolumeclaims]\n"
            "    verbs: [get, list, delete]",
            manifest,
        )
        self.assertIn(
            "PVCs without an owner reference are deleted after 24 hours", manifest
        )

    def test_deletes_only_old_pvcs_without_owner_references(self):
        manifest = MANIFEST.read_text()
        match = re.search(
            r"(?m)^              command:\n"
            r"                - /bin/sh\n"
            r"                - -c\n"
            r"                - \|\n"
            r"((?:                  .*(?:\n|$))*)",
            manifest,
        )
        self.assertIsNotNone(match, "janitor shell command not found")
        script = textwrap.dedent(match.group(1))

        with tempfile.TemporaryDirectory() as temp_dir:
            temp = Path(temp_dir)
            bin_dir = temp / "bin"
            bin_dir.mkdir()
            kubectl_log = temp / "kubectl.log"
            (bin_dir / "date").write_text(
                "#!/bin/sh\n"
                'if [ "$2" = "+%s" ]; then echo 1767225600; '
                'elif [ "$2" = "-d" ]; then\n'
                '  case "$3" in\n'
                '    @1767139200) echo 2025-12-31T00:00:00Z ;;\n'
                '    @1767052800) echo 2025-12-30T00:00:00Z ;;\n'
                '    @1766620800) echo 2025-12-25T00:00:00Z ;;\n'
                "    *) exit 2 ;;\n"
                "  esac\n"
                "else exit 2; fi\n"
            )
            (bin_dir / "kubectl").write_text(
                "#!/bin/sh\n"
                'printf "%s\\n" "$*" >> "$KUBECTL_LOG"\n'
                'case "$1 $2" in\n'
                '  "get pipelineruns") ;;\n'
                '  "get persistentvolumeclaims")\n'
                '    printf "%s\\n" '
                '"orphan-old 2025-12-30T23:59:59Z " '
                '"orphan-new 2025-12-31T00:00:01Z " '
                '"run-owned-old 2025-12-30T23:59:59Z PipelineRun, " '
                '"controller-owned-old 2025-12-30T23:59:59Z Deployment,"\n'
                "    ;;\n"
                "esac\n"
            )
            for executable in (bin_dir / "date", bin_dir / "kubectl"):
                executable.chmod(0o755)

            result = subprocess.run(
                ["/bin/sh", "-c", script],
                env={
                    **os.environ,
                    "PATH": f"{bin_dir}:{os.environ['PATH']}",
                    "KUBECTL_LOG": str(kubectl_log),
                },
                capture_output=True,
                text=True,
                check=False,
            )
            kubectl_calls = (
                kubectl_log.read_text().splitlines() if kubectl_log.exists() else []
            )

        self.assertEqual(result.returncode, 0, result.stderr)
        deletes = [line for line in kubectl_calls if line.startswith("delete ")]
        self.assertEqual(
            deletes,
            [
                "delete persistentvolumeclaim -n pac-tuna-os orphan-old "
                "--ignore-not-found --wait=false"
            ],
        )


if __name__ == "__main__":
    unittest.main()
