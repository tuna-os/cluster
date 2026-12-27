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
            "Unowned PVCs without the janitor-retain label are deleted after "
            "24 hours",
            manifest,
        )

    def test_all_static_cache_claims_are_retained(self):
        claims = [
            document
            for document in MANIFEST.parent.glob("*.yaml")
            for document in document.read_text().split("---")
            if "kind: PersistentVolumeClaim" in document
        ]
        self.assertTrue(claims, "no static PVCs found")
        for claim in claims:
            self.assertIn("janitor.tuna-os.org/retain: \"true\"", claim)

    def run_janitor(self):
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
                '  "get pipelineruns")\n'
                '    printf "%s\\n" '
                '"ok-old 2025-12-29T23:59:59Z True" '
                '"ok-at-cut 2025-12-30T00:00:00Z True" '
                '"ok-new 2025-12-30T00:00:01Z True" '
                '"failed-old 2025-12-24T23:59:59Z False" '
                '"failed-at-cut 2025-12-25T00:00:00Z False" '
                '"failed-3d 2025-12-29T00:00:00Z False"\n'
                # Like kubectl, drop the run without completionTime only when
                # the jsonpath filters on it.
                '    case " $* " in\n'
                "      *'.items[?(@.status.completionTime)]'*) ;;\n"
                '      *) echo "pending-run  " ;;\n'
                '    esac\n'
                "    ;;\n"
                '  "get persistentvolumeclaims")\n'
                '    case " $* " in\n'
                '      *" -l !janitor.tuna-os.org/retain "*)\n'
                '        printf "%s\\n" '
                '"orphan-old 2025-12-30T23:59:59Z " '
                '"orphan-new 2025-12-31T00:00:01Z " '
                '"run-owned-old 2025-12-30T23:59:59Z PipelineRun, " '
                '"controller-owned-old 2025-12-30T23:59:59Z Deployment "\n'
                '        ;;\n'
                '      *)\n'
                '        printf "%s\\n" '
                '"orphan-old 2025-12-30T23:59:59Z " '
                '"orphan-new 2025-12-31T00:00:01Z " '
                '"run-owned-old 2025-12-30T23:59:59Z PipelineRun, " '
                '"controller-owned-old 2025-12-30T23:59:59Z Deployment " '
                '"tunaos-ci-cache 2025-12-30T23:59:59Z "\n'
                '        ;;\n'
                '    esac\n'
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
        return kubectl_calls

    def test_deletes_only_pipelineruns_past_retention(self):
        kubectl_calls = self.run_janitor()

        deletes = [
            line
            for line in kubectl_calls
            if line.startswith("delete pipelinerun ")
        ]
        self.assertEqual(
            deletes,
            [
                f"delete pipelinerun -n pac-tuna-os {name} "
                "--ignore-not-found --wait=false"
                for name in ("ok-old", "failed-old")
            ],
        )
        self.assertTrue(
            any(
                call.startswith("get pipelineruns -n pac-tuna-os -o jsonpath=")
                and ".items[?(@.status.completionTime)]" in call
                for call in kubectl_calls
            ),
            kubectl_calls,
        )

    def test_deletes_only_old_pvcs_without_owner_references(self):
        kubectl_calls = self.run_janitor()

        deletes = [
            line
            for line in kubectl_calls
            if line.startswith("delete persistentvolumeclaim ")
        ]
        self.assertEqual(
            deletes,
            [
                "delete persistentvolumeclaim -n pac-tuna-os orphan-old "
                "--ignore-not-found --wait=false"
            ],
        )
        self.assertTrue(
            any(
                "get persistentvolumeclaims -n pac-tuna-os -l "
                "!janitor.tuna-os.org/retain -o jsonpath=" in call
                for call in kubectl_calls
            ),
            kubectl_calls,
        )


if __name__ == "__main__":
    unittest.main()
