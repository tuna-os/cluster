"""Fuzz tests for the report-host.py parsers of text that other timers write
(headroom.log, ci-cost.md). Standard library only; the fixed seed makes a
failure repeat.

Part of `python3 -m unittest discover -s .` through test_report_host.py. Alone:

    python3 -m unittest infrastructure/cluster-observer/host/fuzz_report_host.py
"""

import importlib.util
import json
import random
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


if __name__ == "__main__":
    unittest.main()
