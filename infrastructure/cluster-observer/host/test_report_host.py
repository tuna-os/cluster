"""Unit tests for the text parsers in report-host.py.

python3 -m unittest infrastructure/cluster-observer/host/test_report_host.py
"""

import datetime as dt
import importlib.util
import io
import json
import os
import re
import subprocess
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest import mock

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
                               "disk_containerd_gib": 20.0, "disk_other_gib": 20.0,
                               "disk_other_1_gib": 5.0})

    def test_the_runner_pool_has_its_own_row_and_is_not_other(self):
        out = self.parse("16106127360\t/var/lib/tuna-ci-scratch/pool\n" + self.TEXT)
        self.assertEqual(out["disk_pool_gib"], 15.0)
        self.assertEqual(out["disk_other_gib"], 5.0)

    def test_the_gufo_model_cache_has_its_own_row_and_is_not_other(self):
        out = self.parse("8589934592\t/var/lib/tuna-ci-scratch/gufo-models\n" + self.TEXT)
        self.assertEqual(out["disk_gufo_models_gib"], 8.0)
        self.assertEqual(out["disk_other_gib"], 12.0)
        # 8 GiB would be the largest unlisted entry if it were not listed.
        self.assertEqual({k: v for k, v in out.items() if k.startswith("disk_other_")},
                         {"disk_other_gib": 12.0, "disk_other_1_gib": 5.0})

    def test_largest_unlisted_entries_get_anonymous_rows(self):
        entries = "".join("%d\t/var/lib/tuna-ci-scratch/%s\n" % (n * 2**30, name) for n, name in
                          [(2, "a"), (9, "b c"), (4, ".d"), (6, "e"), (3, "f"), (5, "g")])
        # Under a gibibyte is noise; deeper paths are not entries of the disk.
        entries += ("1024\t/var/lib/tuna-ci-scratch/tiny\n"
                    "107374182400\t/var/lib/tuna-ci-scratch/a/deeper\n")
        out = self.parse(entries + self.TEXT)
        rows = {k: v for k, v in out.items() if k.startswith("disk_other_")}
        # self.TEXT's someones-project (5 GiB) is unlisted too.
        self.assertEqual(rows, {"disk_other_gib": 20.0, "disk_other_1_gib": 9.0, "disk_other_2_gib": 6.0,
                                "disk_other_3_gib": 5.0, "disk_other_4_gib": 5.0, "disk_other_5_gib": 4.0})
        self.assertNotIn("someones-project", json.dumps(out))

    def test_no_total_means_no_remainder(self):
        out = self.parse(self.TEXT.split("        Used")[0])
        self.assertNotIn("disk_other_gib", out)
        self.assertEqual(out["disk_containerd_gib"], 20.0)

    def test_cache_directories_have_their_own_rows_and_are_not_on_the_scratch_disk(self):
        caches = ("45097156608\t/var/lib/tuna-ci-cache/tuna-desktop\n"
                  "3221225472\t/var/lib/tuna-ci-cache/gtk-office-suite\n")
        plain, out = self.parse(self.TEXT), self.parse(caches + self.TEXT)
        self.assertEqual((out.pop("cache_tuna_desktop_gib"), out.pop("cache_gtk_office_suite_gib")), (42.0, 3.0))
        # Neither disk_other_gib nor the numbered rows change.
        self.assertEqual({k: v for k, v in out.items() if k != "disk_du_measured_at"},
                         {k: v for k, v in plain.items() if k != "disk_du_measured_at"})

    def test_cache_rows_survive_without_scratch_rows(self):
        out = self.parse("1073741824\t/var/lib/tuna-ci-cache/tuna-desktop\n")
        self.assertEqual(out.pop("cache_tuna_desktop_gib"), 1.0)
        self.assertEqual(list(out), ["disk_du_measured_at"])

    # du -d3 /var: every size includes what is under it.
    VAR = "".join("%d\t%s\n" % (gib * 2**30, path) for gib, path in [
        (4, "/var/lib/k3s-fast/pac-tunaos-ci-cache"), (3, "/var/lib/k3s-fast/hive-lite-reef-data"),
        (2, "/var/lib/k3s-fast/hive-lite-cache"), (40, "/var/lib/k3s-fast/pac-tuna-desktop-cache"),
        (6, "/var/lib/k3s-fast/someones-volume"), (56, "/var/lib/k3s-fast"),
        (30, "/var/lib/tuna-ci-cache/gtk-office-suite"), (31, "/var/lib/tuna-ci-cache"),
        (8, "/var/lib/containers/storage"), (8, "/var/lib/containers"),
        # 56 + 31 + 8 and 9 GiB of files directly in /var/lib.
        (104, "/var/lib"), (20, "/var/home/someone"), (20, "/var/home"), (7, "/var/log"), (131, "/var")])

    def test_declared_var_directories_have_their_own_rows(self):
        out = self.parse(self.VAR)
        self.assertEqual({k: v for k, v in out.items() if k.startswith("var_") and "_other_" not in k},
                         {"var_tunaos_ci_cache_gib": 4.0, "var_hive_lite_reef_data_gib": 3.0,
                          "var_hive_lite_cache_gib": 2.0})

    def test_largest_other_var_entries_get_anonymous_rows_without_overlap(self):
        out = self.parse(self.VAR + self.TEXT)
        # /var/home, the files in /var/lib, containers, log, someones-volume.
        # The declared caches are not counted again in their parents.
        self.assertEqual({k: v for k, v in out.items() if k.startswith("var_other_")},
                         {"var_other_1_gib": 20.0, "var_other_2_gib": 9.0, "var_other_3_gib": 8.0,
                          "var_other_4_gib": 7.0, "var_other_5_gib": 6.0})
        for name in ["someone", "containers", "home"]:
            self.assertNotIn(name, json.dumps(out))
        # The scratch disk rows stay as they were.
        self.assertEqual({k: v for k, v in out.items() if k.startswith("disk_") and not k.endswith("_at")},
                         {k: v for k, v in self.parse(self.TEXT).items() if not k.endswith("_at")})

    def test_without_a_var_walk_there_are_no_other_var_rows(self):
        # The unit before the walk: the kubelet is not an entry of /var.
        out = self.parse("8589934592\t/var/lib/kubelet\n" + self.TEXT)
        self.assertFalse([k for k in out if k.startswith("var_")])

    def test_missing_or_empty_file(self):
        self.assertIsNone(rh.du(self.state / "du.txt"))
        self.assertIsNone(self.parse(""))

    def test_the_unit_measures_the_listed_directories(self):
        unit = Path(__file__).with_name("cluster-observer-du.service").read_text()
        for path in [*rh.DU_DIRS, *rh.CACHE_DIRS]:
            self.assertIn(" %s " % path, unit.replace(";", " ;"))
        # The /var directories are found by the walk of /var, three levels deep.
        self.assertIn(" du -xB1 -d3 ", unit)
        for path in rh.VAR_DIRS:
            self.assertEqual(path.count("/"), 4)


class DuUnit(StateDir):
    UNIT = Path(__file__).with_name("cluster-observer-du.service").read_text()

    def command(self):
        """The unit's shell command, on a temporary root instead of /."""
        command = re.search(r"^ExecStart=/bin/sh -c '(.*)'$", self.UNIT, re.M)[1]
        command = command.replace("/run/", "@run@/")
        command = re.sub(r"/var(?=[/ ;])", lambda m: str(self.state) + "/var", command)
        return command.replace("@run@", str(self.state))

    def test_var_is_walked_without_the_scratch_disk_and_the_kubelet(self):
        for name in ["lib/k3s-fast/hive-lite-cache", "lib/tuna-ci-scratch/local-path", "lib/kubelet/pods",
                     "log/journal"]:
            self.write_blob("var/%s/blob" % name)
        subprocess.run(["/bin/sh", "-c", self.command()], check=False, capture_output=True)
        # rh knows the real paths, not the temporary root's.
        text = (self.state / "cluster-observer-du.txt").read_text().replace(str(self.state), "")
        paths = re.findall(r"^\d+\t(\S+)$", text, re.M)
        for path in ["/var", "/var/lib", "/var/lib/k3s-fast/hive-lite-cache", "/var/log"]:
            self.assertIn(path, paths)
        # Each only from the scratch disk's du.
        self.assertEqual(paths.count("/var/lib/kubelet"), 1)
        self.assertEqual(paths.count("/var/lib/tuna-ci-scratch/local-path"), 1)
        out = rh.du(self.write("parsed.txt", text))
        self.assertEqual(out["var_hive_lite_cache_gib"], 0.0)

    def test_mounted_volumes_are_not_counted_as_kubelet(self):
        # The kubelet bind-mounts local volumes and subPaths under its own
        # directory, on the same device, so du -x walks into them. Run the
        # unit's command on a copy of the layout under a temporary root.
        root = str(self.state)
        command = self.command()
        pod = "var/lib/kubelet/pods/uid/"
        mounted = [pod + "volumes/kubernetes.io~local-volume/pv", pod + "volume-subpaths/pv/build/0"]
        own = [pod + "volumes/kubernetes.io~empty-dir/tmp",
               # Only the kubelet's mount points are left out, not these names elsewhere.
               "var/lib/tuna-ci-scratch/local-path/volume-subpaths"]
        for name in mounted + own:
            self.write_blob(name + "/blob")
        subprocess.run(["/bin/sh", "-c", command], check=False, capture_output=True)
        out = (self.state / "cluster-observer-du.txt").read_text()
        sizes = {p[len(root):]: int(n) for n, p in re.findall(r"^(\d+)\t(\S+)$", out, re.M)}
        mib = 2**20
        # One blob each, plus a few directory entries.
        self.assertEqual(sizes["/var/lib/kubelet"] // mib, 1)
        self.assertEqual(sizes["/var/lib/tuna-ci-scratch/local-path"] // mib, 1)

    def test_unlisted_entries_are_measured_without_counting_twice(self):
        root = str(self.state)
        command = self.command()
        scratch = "var/lib/tuna-ci-scratch/"
        # "images" holds containerd's tree, as a bind mount's source does; a
        # symlink stands in for the mount here, followed by the trailing "/.".
        for name in ["local-path", "unlisted", ".hidden", "images/containerd"]:
            self.write_blob(scratch + name + "/blob")
        self.write_blob(scratch + "images/own/blob")
        containerd = self.state / "var/lib/rancher/k3s/agent/containerd"
        containerd.parent.mkdir(parents=True)
        containerd.symlink_to(self.state / scratch / "images/containerd")
        command = command.replace(str(containerd) + " ", str(containerd) + "/. ")
        subprocess.run(["/bin/sh", "-c", command], check=False, capture_output=True)
        out = (self.state / "cluster-observer-du.txt").read_text()
        sizes = {p[len(root) + 1:]: int(n) // 2**20
                 for n, p in re.findall(r"^(\d+)\t(\S+)$", out, re.M)}
        self.assertEqual(sizes[scratch + "unlisted"], 1)
        self.assertEqual(sizes[scratch + ".hidden"], 1)
        # containerd's blob is not counted a second time.
        self.assertEqual(sizes[scratch + "images"], 1)
        self.assertNotIn(scratch + "local-path/.", sizes)
        self.assertEqual(sum(p == scratch + "local-path" for p in sizes), 1)

    def test_cache_directories_are_measured_through_a_symlink_and_a_missing_one_loses_nothing(self):
        root = str(self.state)
        command = self.command()
        self.write_blob("var/lib/k3s-fast/pac-tuna-desktop-cache/blob")
        self.write_blob("var/lib/tuna-ci-scratch/local-path/blob")
        link = self.state / "var/lib/tuna-ci-cache/tuna-desktop"
        link.parent.mkdir(parents=True)
        link.symlink_to(self.state / "var/lib/k3s-fast/pac-tuna-desktop-cache")
        # gtk-office-suite is not there.
        subprocess.run(["/bin/sh", "-c", command], check=False, capture_output=True)
        out = rh.du(self.state / "cluster-observer-du.txt") or {}
        text = (self.state / "cluster-observer-du.txt").read_text()
        sizes = {p[len(root):]: int(n) // 2**20 for n, p in re.findall(r"^(\d+)\t(\S+)$", text, re.M)}
        self.assertEqual(sizes["/var/lib/tuna-ci-cache/tuna-desktop"], 1)
        self.assertNotIn("/var/lib/tuna-ci-cache/gtk-office-suite", sizes)
        self.assertEqual(sizes["/var/lib/tuna-ci-scratch/local-path"], 1)
        self.assertIn("Mounted on\n", text)  # df still ran
        self.assertNotIn("cache_gtk_office_suite_gib", out)

    def write_blob(self, name):
        path = self.state / name
        path.parent.mkdir(parents=True)
        path.write_bytes(b"x" * 2**20)

    def test_runs_in_a_slice_that_is_throttled_for_etcd(self):
        # system.slice, the default, is the one docs/control-plane.md protects.
        self.assertIn("\nSlice=user.slice\n", self.UNIT)


class Memory(StateDir):
    def fake(self, available_gib=54, psi="0.00"):
        files = {"proc/meminfo": "MemTotal: 131072000 kB\nMemAvailable: %d kB\nShmem: %d kB\n"
                                 % (available_gib * 2**20, 3 * 2**20),
                 "proc/pressure/memory": "some avg10=%s avg60=0.00 avg300=0.00 total=1\n"
                                         "full avg10=0.00 avg60=0.00 avg300=0.00 total=1\n" % psi}
        for name, gib in [("user.slice", 2), ("kubepods.slice", 8), ("someones.slice", 4)]:
            files["cg/%s/memory.current" % name] = "%d\n" % (gib * 2**30)
            files["cg/%s/memory.stat" % name] = "anon %d\nfile 5\n" % (gib * 2**29)
            files["cg/%s/memory.swap.current" % name] = "%d\n" % 2**30
        for name, text in files.items():
            (self.state / name).parent.mkdir(parents=True, exist_ok=True)
            self.write(name, text)

    def sample(self, save=True):
        return rh.memory(self.state / "proc", self.state / "cg", self.state / "high.json", save)

    def test_fixed_rows_only(self):
        self.fake()
        out = self.sample()
        self.assertRegex(out.pop("memory_measured_at"), r"^\d{4}-\d\d-\d\dT\d\d:\d\d:\d\dZ$")
        # No system.slice here, so no system rows; someones.slice is never named.
        self.assertEqual(out, {"mem_shmem_gib": 3.0,
                               "cgroup_user_gib": 2.0, "cgroup_user_anon_gib": 1.0, "cgroup_user_swap_gib": 1.0,
                               "cgroup_kubepods_gib": 8.0, "cgroup_kubepods_anon_gib": 4.0,
                               "cgroup_kubepods_swap_gib": 1.0})

    def test_last_high_pressure_sample_is_kept(self):
        for kwargs in [{"available_gib": 1}, {"psi": "97.15"}]:
            with self.subTest(kwargs):
                self.fake(**kwargs)
                high = self.sample()
                self.assertEqual(high["high_mem_cgroup_kubepods_gib"], 8.0)
                self.assertEqual(high["high_mem_available_gib"], kwargs.get("available_gib", 54))
                self.assertEqual(high["high_mem_psi_some_avg10"], float(kwargs.get("psi", 0)))
                self.fake()
                self.write("cg/kubepods.slice/memory.current", "0\n")
                calm = self.sample()
                self.assertEqual(calm["cgroup_kubepods_gib"], 0.0)
                self.assertEqual({k: v for k, v in calm.items() if k.startswith("high_")},
                                 {k: v for k, v in high.items() if k.startswith("high_")})

    def test_print_does_not_save(self):
        self.fake(available_gib=1)
        self.assertIn("high_mem_available_gib", self.sample(save=False))
        self.assertFalse((self.state / "high.json").exists())

    def test_saved_sample_adds_no_other_names_or_text(self):
        self.fake()
        for text in ["not json", "[1]", '{"someones_unit": 1, "cgroup_user_gib": "a name"}']:
            with self.subTest(text):
                self.write("high.json", text)
                self.assertFalse([k for k in self.sample() if k.startswith("high_")])

    def test_missing_and_malformed_inputs(self):
        self.assertEqual(self.sample(), {})
        self.fake()
        self.write("proc/meminfo", "Shmem: lots kB\n")
        self.write("proc/pressure/memory", "some avg10=. total=1\n")
        self.write("cg/user.slice/memory.current", "max\n")
        self.write("cg/user.slice/memory.stat", "anon -\n")
        self.write("cg/user.slice/memory.swap.current", "9" * 400)
        out = self.sample()
        self.assertFalse([k for k in out if k.startswith(("cgroup_user", "mem_shmem", "high_"))])
        self.assertEqual(out["cgroup_kubepods_gib"], 8.0)

    def test_unwritable_state_does_not_stop_the_report(self):
        self.fake(available_gib=1)
        (self.state / "high.json").mkdir()
        self.assertIn("high_mem_available_gib", self.sample())


class Main(StateDir):
    DU = "10737418240\t/var/lib/rancher/k3s/agent/containerd\n 53687091200 /var/lib/tuna-ci-scratch\n"

    def report(self):
        argv = ["report-host.py", "--print", "--state", str(self.state),
                "--du-file", str(self.state / "du.txt"), "--k3s-file", str(self.state / "k3s.txt"),
                # Not this machine's memory.
                "--proc", str(self.state / "proc"), "--cgroup-root", str(self.state / "cg")]
        out = io.StringIO()
        with mock.patch("sys.argv", argv), redirect_stdout(out):
            self.assertEqual(rh.main(), 0)
        return json.loads(out.getvalue())["headroom"]

    def test_disk_rows_join_the_headroom_fields(self):
        log = self.write("headroom.log", LINE)
        self.write("du.txt", self.DU)
        head = self.report()
        self.assertRegex(head.pop("disk_du_measured_at"), r"Z$")
        self.assertEqual(head, {**rh.headroom(log), "k3s_data": "missing", "disk_used_gib": 50.0,
                                "disk_containerd_gib": 10.0, "disk_other_gib": 40.0})

    def test_missing_du_file_leaves_headroom_as_it_was(self):
        log = self.write("headroom.log", LINE)
        self.assertEqual(self.report(), {**rh.headroom(log), "k3s_data": "missing"})

    def test_memory_rows_join_the_headroom_fields(self):
        self.write("headroom.log", LINE)
        (self.state / "proc").mkdir()
        self.write("proc/meminfo", "Shmem: 2097152 kB\n")
        self.assertEqual(self.report()["mem_shmem_gib"], 2.0)

    def test_missing_headroom_log_means_no_rows(self):
        self.write("du.txt", self.DU)
        self.assertIsNone(self.report())


NOW = dt.datetime(2026, 12, 30, 4, 20, tzinfo=dt.timezone.utc)


def entry(when, message, boot="a"):
    """A line of `journalctl -o json`, on 2026-12-30 (UTC)."""
    at = dt.datetime.fromisoformat("2026-12-30T%s+00:00" % when)
    return json.dumps({"__REALTIME_TIMESTAMP": str(int(at.timestamp()) * 10**6), "_BOOT_ID": boot * 32,
                       "MESSAGE": message})


def starting(when, boot="a"):
    return entry(when, "Starting k3s.service - Lightweight Kubernetes...", boot)


def exited(when, code, status, boot="a"):
    return entry(when, "k3s.service: Main process exited, code=%s, status=%s" % (code, status), boot)


def failed(when, result, boot="a"):
    return entry(when, "k3s.service: Failed with result '%s'." % result, boot)


def stopping(when, boot="a"):
    return entry(when, "Stopping k3s.service - Lightweight Kubernetes...", boot)


def deactivated(when, boot="a"):
    return entry(when, "k3s.service: Deactivated successfully.", boot)


def oom(when, cgroup, boot="a"):
    return entry(when, "oom-kill:constraint=CONSTRAINT_NONE,nodemask=(null),cpuset=secretcpuset,mems_allowed=0,"
                       "global_oom,task_memcg=%s,task=secretproc,pid=42,uid=0" % cgroup, boot)


class K3s(StateDir):
    def parse(self, *lines, age_minutes=5):
        path = self.write("k3s.txt", "".join(line + "\n" for line in lines))
        mtime = (NOW - dt.timedelta(minutes=age_minutes)).timestamp()
        os.utime(path, (mtime, mtime))
        return rh.k3s(path, NOW)

    def row(self, out, i):
        prefix = "k3s_start_%d_" % i
        return {k.removeprefix(prefix): v for k, v in out.items() if k.startswith(prefix)}

    def test_oom_kill_result(self):
        out = self.parse(exited("04:02:00", "killed", "9/KILL"), failed("04:02:01", "oom-kill"),
                         starting("04:03:00"), oom("04:01:59", "/system.slice/k3s.service"))
        self.assertEqual(out["k3s_collected_at"], "2026-12-30T04:15:00Z")
        self.assertEqual(self.row(out, 1), {"at": "2026-12-30T04:03:00Z", "prev_result": "oom-kill",
                                            "prev_signal": 9, "host_booted": "no", "oom_before": "k3s"})

    def test_non_zero_exit_and_latest_first(self):
        out = self.parse(starting("03:00:00"), entry("03:00:30", "Started k3s.service - Lightweight Kubernetes."),
                         exited("04:00:00", "exited", "1/FAILURE"), failed("04:00:00", "exit-code"),
                         starting("04:00:05"))
        self.assertEqual(self.row(out, 1), {"at": "2026-12-30T04:00:05Z", "prev_result": "exit-code",
                                            "prev_status": 1, "host_booted": "no", "oom_before": "none"})
        self.assertEqual(self.row(out, 2)["prev_result"], "unknown")

    def test_requested_stop(self):
        # `systemctl restart k3s`; a stop without the last line is one too.
        for lines in [[stopping("04:00:00"), deactivated("04:00:01")], [stopping("04:00:00")]]:
            with self.subTest(lines=lines):
                out = self.parse(starting("03:00:00"), *lines, starting("04:00:05"))
                self.assertEqual(self.row(out, 1), {"at": "2026-12-30T04:00:05Z", "prev_result": "stopped",
                                                    "prev_stop_requested": "yes",
                                                    "host_booted": "no", "oom_before": "none"})

    def test_clean_exit_without_a_stop_job(self):
        out = self.parse(starting("03:00:00"), deactivated("04:00:00"), starting("04:00:05"))
        self.assertEqual(self.row(out, 1), {"at": "2026-12-30T04:00:05Z", "prev_result": "success",
                                            "host_booted": "no", "oom_before": "none"})

    def test_failed_stop_keeps_the_failure(self):
        for result, code, status, key in [("timeout", "killed", "9/KILL", "prev_signal"),
                                          ("exit-code", "exited", "1/FAILURE", "prev_status")]:
            with self.subTest(result):
                out = self.parse(starting("03:00:00"), stopping("03:59:00"), exited("04:00:00", code, status),
                                 failed("04:00:00", result), starting("04:00:05"))
                self.assertEqual(self.row(out, 1), {"at": "2026-12-30T04:00:05Z", "prev_result": result,
                                                    key: int(status.split("/")[0]), "prev_stop_requested": "yes",
                                                    "host_booted": "no", "oom_before": "none"})

    def test_stop_request_belongs_to_one_run(self):
        out = self.parse(stopping("02:59:00"), starting("03:00:00"), failed("04:00:00", "signal"),
                         starting("04:00:05"))
        self.assertNotIn("k3s_start_1_prev_stop_requested", out)
        self.assertEqual(out["k3s_start_2_prev_stop_requested"], "yes")

    def test_host_booted_of_the_oldest_start(self):
        for end in [stopping, deactivated, lambda when, boot: failed(when, "signal", boot),
                    lambda when, boot: exited(when, "killed", "9/KILL", boot)]:
            for boot, booted in [("a", "no"), ("b", "yes")]:
                with self.subTest(booted, line=end("03:59:00", "a")):
                    out = self.parse(end("03:59:00", "a"), starting("04:00:00", boot))
                    self.assertEqual(out["k3s_start_1_host_booted"], booted)

    def test_host_reboot_and_oom_of_the_boot_before(self):
        out = self.parse(starting("03:00:00"), starting("04:00:00", "b"),
                         oom("03:50:00", "/kubepods.slice/kubepods-burstable.slice/secretpod"))
        self.assertEqual(self.row(out, 1), {"at": "2026-12-30T04:00:00Z", "prev_result": "unknown",
                                            "host_booted": "yes", "oom_before": "kubepods"})

    def test_oom_kill_in_the_new_boot_before_the_start(self):
        kill = oom("03:59:00", "/user.slice/x", "b")
        for before in [[starting("03:00:00")], [stopping("03:50:00"), deactivated("03:50:01")]]:
            with self.subTest(before=before):
                out = self.parse(*before, kill, starting("04:00:00", "b"))
                self.assertEqual(out["k3s_start_1_host_booted"], "yes")
                self.assertEqual(out["k3s_start_1_oom_before"], "other")
        # An OOM kill alone says nothing about the boot of the run before.
        self.assertEqual(self.parse(kill, starting("04:00:00", "b"))["k3s_start_1_host_booted"], "unknown")

    def test_oom_labels_and_window(self):
        for lines, label in [([oom("03:44:59", "/system.slice/k3s.service")], "none"),
                             ([oom("04:00:01", "/system.slice/k3s.service")], "none"),
                             ([oom("03:45:00", "/user.slice/secretunit")], "other"),
                             ([oom("03:50:00", "/system.slice/k3s.service/secretchild")], "k3s"),
                             ([oom("03:50:00", "/system.slice/k3s.service-other")], "other"),
                             ([oom("03:50:00", "/kubepods/burstable/x")], "kubepods"),
                             ([oom("03:50:00", "/system.slice/k3s.service"),
                               oom("03:55:00", "/user.slice")], "k3s")]:
            with self.subTest(label, lines=lines):
                self.assertEqual(self.parse(starting("04:00:00"), *lines)["k3s_start_1_oom_before"], label)

    def test_result_is_a_fixed_label(self):
        for result, label in [("signal", "signal"), ("timeout", "timeout"), ("watchdog", "watchdog"),
                              ("core-dump", "core-dump"), ("start-limit-hit", "other"), ("secret", "other")]:
            with self.subTest(result):
                out = self.parse(failed("03:59:00", result), starting("04:00:00"))
                self.assertEqual(out["k3s_start_1_prev_result"], label)

    def test_at_most_five_starts(self):
        out = self.parse(*(starting("04:0%d:00" % i) for i in range(8)))
        self.assertEqual(out["k3s_start_1_at"], "2026-12-30T04:07:00Z")
        self.assertEqual(out["k3s_start_5_at"], "2026-12-30T04:03:00Z")
        self.assertNotIn("k3s_start_6_at", out)

    def test_missing_file(self):
        self.assertEqual(rh.k3s(self.state / "k3s.txt", NOW), {"k3s_data": "missing"})

    def test_stale_file_has_no_rows(self):
        self.assertEqual(self.parse(starting("03:00:00"), age_minutes=46),
                         {"k3s_data": "stale", "k3s_collected_at": "2026-12-30T03:34:00Z"})

    def test_garbage_lines(self):
        garbage = ["secret text", "[" * 5000, "[1]", '"secret"', "{}", '{"MESSAGE": [1, 2]}', "x" * 100000,
                   '{"MESSAGE": "Starting secret", "__REALTIME_TIMESTAMP": "%s"}' % ("9" * 400),
                   entry("04:00:00", "secret Starting k3s.service")]
        out = self.parse(*garbage, starting("04:01:00"))
        self.assertEqual(out["k3s_start_1_at"], "2026-12-30T04:01:00Z")
        self.assertNotIn("k3s_start_2_at", out)
        self.assertNotIn("secret", json.dumps(out))


class K3sUnit(StateDir):
    """The shell script of cluster-observer-k3s.service, with a fake journalctl."""

    def collect(self, journalctl):
        unit = Path(__file__).with_name("cluster-observer-k3s.service").read_text()
        script = re.search(r"^ExecStart=/bin/bash -c '(.*)'$", unit, re.M)[1]
        script = script.replace("$$", "$").replace("/run/", "%s/" % self.state)
        self.write("journalctl", "#!/bin/sh\n" + journalctl).chmod(0o755)
        env = {**os.environ, "PATH": "%s:%s" % (self.state, os.environ["PATH"])}
        return subprocess.run(["bash", "-c", script], env=env).returncode

    def test_keeps_only_the_wanted_lines(self):
        code = self.collect('case "$*" in\n*_TRANSPORT=kernel*) echo usb; echo "oom-kill:constraint=x" ;;\n'
                            '*) echo "Starting k3s"; echo "Consumed CPU";'
                            ' echo "k3s.service: Deactivated successfully." ;;\nesac\n')
        self.assertEqual(code, 0)
        self.assertEqual((self.state / "cluster-observer-k3s.txt").read_text(),
                         "Starting k3s\nk3s.service: Deactivated successfully.\noom-kill:constraint=x\n")

    def test_nothing_found_is_an_empty_file(self):
        self.assertEqual(self.collect("exit 0\n"), 0)
        self.assertEqual((self.state / "cluster-observer-k3s.txt").read_text(), "")

    def test_failed_journalctl_keeps_the_old_file(self):
        for journalctl in ["exit 1\n", 'case "$*" in *_TRANSPORT=kernel*) exit 1 ;; esac\n']:
            with self.subTest(journalctl):
                self.write("cluster-observer-k3s.txt", "old")
                self.assertNotEqual(self.collect(journalctl), 0)
                self.assertEqual((self.state / "cluster-observer-k3s.txt").read_text(), "old")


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
