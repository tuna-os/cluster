"""Fuzz tests for the report-host.py parsers of text that other timers write
(headroom.log, ci-cost.md) and of the journal lines cluster-observer-k3s
collects. Standard library only; the fixed seed makes a
failure repeat.

Part of `python3 -m unittest discover -s .` through test_report_host.py. Alone:

    python3 -m unittest infrastructure/cluster-observer/host/fuzz_report_host.py
"""

import datetime as dt
import importlib.util
import json
import random
import re
import tempfile
import unittest
from pathlib import Path

# The hyphen in the file name rules out a plain import.
_spec = importlib.util.spec_from_file_location(
    "report_host", Path(__file__).with_name("report-host.py"))
rh = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(rh)

SEED = 131
ITERATIONS = 2000

# A digit run too long for a float, so that random joins make absurd numbers.
HEADROOM_PARTS = ["2026-12-19T22:30:00Z", " ", "\n", "avail=", "swap=", "tmp=", "var=", "psi(mem=", "io=", ")",
                  "/", "M", "G", "%", ".", "0", "7", "9" * 400, "WARN", "karnataka", " cpu=", " mem=", ";",
                  "é", "٣", "\x00"]
CI_COST_PARTS = ["# CI cost\n", "Generated ", "2026-12-19T22:00:00Z", "## Per repo", " (7 days)", "\n", "\n\n",
                 "## ", "|", "---", " ", "repo", "minutes", "7", "é", "\x00"]
K3S_PARTS = ['{"__REALTIME_TIMESTAMP":"', "1798603200000000", '","_BOOT_ID":"', '","MESSAGE":"', '"}', "\n",
             "Starting ", "Stopping ", "k3s.service: ", "Deactivated successfully.", "Main process exited, code=",
             "exited", "killed",
             ", status=", "Failed with result '", "'", "oom-kill:constraint=", ",task_memcg=", "/kubepods",
             "/system.slice/k3s.service", "secret", "1", "9" * 400, "[" * 100, " ", "é", "\x00"]
# Every key and value that may leave the host from those lines.
STAMP = r"\d{4}-\d\d-\d\dT\d\d:\d\d:\d\dZ"
K3S_ROWS = {r"k3s_data": r"missing|stale", r"k3s_collected_at": STAMP, r"k3s_start_[1-5]_at": STAMP,
            r"k3s_start_[1-5]_prev_result":
                r"success|stopped|exit-code|signal|oom-kill|timeout|watchdog|core-dump|other|unknown",
            r"k3s_start_[1-5]_prev_(status|signal)": r"\d{1,3}",
            r"k3s_start_[1-5]_prev_stop_requested": r"yes",
            r"k3s_start_[1-5]_host_booted": r"yes|no|unknown",
            r"k3s_start_[1-5]_oom_before": r"none|k3s|kubepods|other"}


def data(rng, parts):
    """Random file content: raw bytes (often not UTF-8), any code points, or joined parts."""
    kind = rng.randrange(4)
    if kind == 0:
        return rng.randbytes(rng.randrange(80))
    if kind == 1:
        s = "".join(chr(rng.randrange(0x110000)) for _ in range(rng.randrange(40)))
    else:
        s = "".join(rng.choice(parts) for _ in range(rng.randrange(40)))
    return s.encode("utf-8", "surrogatepass")


class Fuzz(unittest.TestCase):
    def check(self, parse, parts):
        rng = random.Random(SEED)
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "input"
            for _ in range(ITERATIONS):
                raw = data(rng, parts)
                path.write_bytes(raw)
                try:
                    out = parse(path)
                    json.dumps(out)
                except Exception as e:
                    self.fail("%s(%r) raised %r" % (parse.__name__, raw, e))
                self.assertIsInstance(out, (dict, type(None)), "%s(%r)" % (parse.__name__, raw))

    def test_headroom(self):
        self.check(rh.headroom, HEADROOM_PARTS)

    def test_ci_cost(self):
        # Most random text has no table: half the runs start with a heading.
        self.check(rh.ci_cost, CI_COST_PARTS + ["\n## Per repo\n|", "|\n|"] * 4)

    def test_k3s(self):
        def k3s(path):
            out = rh.k3s(path, dt.datetime.now(dt.timezone.utc))
            for key, value in out.items():
                self.assertTrue(any(re.fullmatch(k, key) and re.fullmatch(v, str(value))
                                    for k, v in K3S_ROWS.items()), "%r: %r" % (key, value))
            return out

        # Whole entries too, so that random runs reach the row building.
        line = '{"__REALTIME_TIMESTAMP":"1798603200000000","MESSAGE":"%s"}\n'
        self.check(k3s, K3S_PARTS + [line % m for m in (
            "Starting secret", "Stopping secret", "k3s.service: Deactivated successfully. secret",
            "k3s.service: Failed with result 'secret'.",
            "k3s.service: Main process exited, code=killed, status=9/secret",
            "oom-kill:constraint=secret,task_memcg=/secret,task=secret")] * 3)


if __name__ == "__main__":
    unittest.main()
