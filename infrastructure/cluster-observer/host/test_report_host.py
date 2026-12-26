"""Unit tests for the text parsers in report-host.py.

python3 -m unittest infrastructure/cluster-observer/host/test_report_host.py
"""

import importlib.util
import tempfile
import unittest
from pathlib import Path

# The hyphen in the file name rules out a plain import.
_spec = importlib.util.spec_from_file_location(
    "report_host", Path(__file__).with_name("report-host.py"))
rh = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(rh)

# discover only loads test*.py; load the fuzz tests by path, as for report-host.py.
_fuzz = importlib.util.spec_from_file_location(
    "fuzz_report_host", Path(__file__).with_name("fuzz_report_host.py"))
fuzz = importlib.util.module_from_spec(_fuzz)
_fuzz.loader.exec_module(fuzz)
Fuzz = fuzz.Fuzz

LINE = ("2026-12-19T22:30:00Z avail=2048M swap=100/8192M tmp=12% var= 345G "
        "psi(mem=0.12 io=3.40) karnataka cpu=45% mem=60%; bihar cpu=5% mem=20%;")


class StateDir(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.state = Path(tmp.name)

    def write(self, name, text):
        path = self.state / name
        path.write_text(text)
        return path


class Headroom(StateDir):
    def parse(self, text):
        return rh.headroom(self.write("headroom.log", text))

    def test_line_without_warn(self):
        self.assertEqual(self.parse(LINE + "\n"), {
            "measured_at": "2026-12-19T22:30:00Z",
            "mem_available_gib": 2.0,
            "swap_used_mib": "100",
            "swap_total_mib": "8192",
            "tmp_used_pct": "12",
            "var_free_gib": "345",
            "psi_mem_some_avg10": "0.12",
            "psi_io_some_avg10": "3.40",
            "warnings": [],
            "node_karnataka": "cpu 45%, mem 60%",
            "node_bihar": "cpu 5%, mem 20%",
        })

    def test_warn_words_only_add_warnings(self):
        plain = self.parse(LINE)
        self.assertEqual(self.parse(LINE + " WARN disk low\n"),
                         {**plain, "warnings": ["disk", "low"]})

    def test_missing_var_only_clears_that_field(self):
        plain = self.parse(LINE)
        self.assertEqual(self.parse(LINE.replace("var= 345G ", "")),
                         {**plain, "var_free_gib": None})

    def test_last_non_blank_line_is_used(self):
        old = LINE.replace("avail=2048M", "avail=1024M") + " WARN disk\n"
        self.assertEqual(self.parse(old + LINE + "\n\n"), self.parse(LINE))

    def test_missing_file(self):
        self.assertIsNone(rh.headroom(self.state / "headroom.log"))


class Du(StateDir):
    TEXT = ("10737418240\t/var/lib/tuna-ci-scratch/local-path\n"
            "21474836480\t/var/lib/rancher/k3s/agent/containerd\n"
            "5368709120\t/var/lib/tuna-ci-scratch/someones-project\n"
            "        Used Mounted on\n"
            " 53687091200 /var/lib/tuna-ci-scratch\n")

    def parse(self, text):
        return rh.du(self.write("du.txt", text))

    def test_known_directories_and_the_remainder(self):
        out = self.parse(self.TEXT)
        self.assertRegex(out.pop("disk_du_measured_at"), r"^\d{4}-\d\d-\d\dT\d\d:\d\d:\d\dZ$")
        # A path that is not in the list is never named: it counts as "other".
        self.assertEqual(out, {"disk_used_gib": 50.0, "disk_local_path_gib": 10.0,
                               "disk_containerd_gib": 20.0, "disk_other_gib": 20.0})

    def test_no_total_means_no_remainder(self):
        out = self.parse(self.TEXT.split("        Used")[0])
        self.assertNotIn("disk_other_gib", out)
        self.assertEqual(out["disk_containerd_gib"], 20.0)

    def test_missing_or_empty_file(self):
        self.assertIsNone(rh.du(self.state / "du.txt"))
        self.assertIsNone(self.parse(""))

    def test_the_unit_measures_the_listed_directories(self):
        unit = Path(__file__).with_name("cluster-observer-du.service").read_text()
        for path in rh.DU_DIRS:
            self.assertIn(" %s " % path, unit.replace(";", " ;"))


class CiCost(StateDir):
    HEAD = "# CI cost\n\nGenerated 2026-12-19T22:00:00Z\n\n"

    def parse(self, text):
        return rh.ci_cost(self.write("ci-cost.md", text))

    def table(self, count):
        return (self.HEAD + "## Per repo (7 days)\n\n| repo | minutes |\n|---|---|\n"
                + "".join(f"| repo-{i} | {i} |\n" for i in range(count))
                + "\n## Per workflow\n\n| workflow | minutes |\n|---|---|\n| build | 9 |\n")

    def test_table_stops_at_the_next_section(self):
        self.assertEqual(self.parse(self.table(2)), {
            "generated_at": "2026-12-19T22:00:00Z",
            "columns": ["repo", "minutes"],
            "rows": [{"repo": "repo-0", "minutes": "0"},
                     {"repo": "repo-1", "minutes": "1"}],
            "rows_total": 2,
        })

    def test_rows_are_capped_but_total_is_exact(self):
        out = self.parse(self.table(43))
        self.assertEqual(len(out["rows"]), 40)
        self.assertEqual(out["rows"][-1], {"repo": "repo-39", "minutes": "39"})
        self.assertEqual(out["rows_total"], 43)

    def test_no_per_repo_section(self):
        self.assertIsNone(self.parse(
            self.HEAD + "## Per workflow\n\n| workflow | minutes |\n|---|---|\n| build | 9 |\n"))

    def test_missing_file(self):
        self.assertIsNone(rh.ci_cost(self.state / "ci-cost.md"))


if __name__ == "__main__":
    unittest.main()
