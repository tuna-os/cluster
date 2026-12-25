"""Fuzz tests for the observer.py functions that parse untrusted text (pod logs,
Kubernetes JSON). Standard library only; the fixed seed makes a failure repeat.

Part of `python3 -m unittest discover -s .` through test_observer.py. Alone:

    python3 -m unittest infrastructure/cluster-observer/src/fuzz_observer.py
"""

import os
import random
import string
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import observer as o  # noqa: E402

SEED = 115
ITERATIONS = 5000
ALNUM = string.ascii_letters + string.digits

QTY_PARTS = list("0123456789.+-_ eEnumkMGTP") + ["Ki", "Mi", "Gi", "Ti", "Pi", "Ei", "e6", "E999", "nan", "inf"]
TS_PARTS = list("0123456789-:.TZ+ ") + ["2026-12-19", "0001-01-01", "9999-12-31", "T22:30:00", "T24:00:00",
                                        "+00:00", "-23:59", ".123456789", "W51"]
# Pieces of secrets, so that random joins make whole, nested and adjacent ones.
LOG_PARTS = ["ghp_", "github_pat_", "AKIA", "A" * 16, "a1" * 10, "bearer", "Token", "password", "secret", "api_key",
             "=", ":", "\"", "'", " ", "\t", "\n", "-----BEGIN ", "RSA ", "PRIVATE KEY-----", "a", "@", "b.cc", ".",
             "http://", "https://", "/", "[redacted]", "\x1b[0m"]
# A denser mix: secrets inside secrets, where one replacement can expose the next.
NESTED_PARTS = ["token ", "secret=", "abcdef", "https://a:", "b@", "b@c.de", " "]


def text(rng, parts):
    """Random text: raw bytes, any code points (surrogates too), or joined parts."""
    kind = rng.randrange(4)
    if kind == 0:
        return rng.randbytes(rng.randrange(40)).decode("utf-8", "replace")
    if kind == 1:
        return "".join(chr(rng.randrange(0x110000)) for _ in range(rng.randrange(20)))
    return "".join(rng.choice(parts) for _ in range(rng.randrange(16)))


def chars(rng, alphabet, low, high):
    return "".join(rng.choice(alphabet) for _ in range(rng.randint(low, high)))


# One generator per SECRET_PATTERNS entry: (text to plant, part that must not
# survive). Written without the patterns, so a broken pattern cannot hide itself.
def github_token(rng):
    s = "gh" + rng.choice("pousr") + "_" + chars(rng, ALNUM, 20, 40)
    return s, s


def github_pat(rng):
    s = "github_pat_" + chars(rng, ALNUM + "_", 20, 80)
    return s, s


def assignment(rng):
    s = chars(rng, ALNUM, 12, 30)
    key = rng.choice(["bearer", "token", "password", "passwd", "secret", "apikey", "api_key", "api-key"])
    return rng.choice([key, key.upper(), key.title()]) + rng.choice(["=", ": ", " = ", " ", "\": "]) + s, s


def aws_key(rng):
    s = "AKIA" + chars(rng, string.ascii_uppercase + string.digits, 16, 16)
    return s, s


def private_key(rng):
    s = "-----BEGIN " + rng.choice(["", "RSA ", "EC ", "OPENSSH "]) + "PRIVATE KEY-----"
    return s, s


def email(rng):
    s = chars(rng, ALNUM + "._%+-", 1, 12) + "@" + chars(rng, ALNUM, 1, 10) + "." + rng.choice(["org", "com", "io"])
    return s, s


def url_login(rng):
    s = chars(rng, ALNUM, 12, 30)
    return rng.choice(["http", "https"]) + "://" + chars(rng, ALNUM, 1, 8) + ":" + s + "@localhost/x", s


SECRETS = [github_token, github_pat, assignment, aws_key, private_key, email, url_login]


class Fuzz(unittest.TestCase):
    def setUp(self):
        self.rng = random.Random(SEED)

    def test_qty(self):
        for _ in range(ITERATIONS):
            s = text(self.rng, QTY_PARTS)
            try:
                v = o.qty(s)
            except ValueError:
                continue
            except Exception as e:
                self.fail("qty(%r) raised %r" % (s, e))
            self.assertIsInstance(v, float, "qty(%r)" % s)

    def test_ts(self):
        for _ in range(ITERATIONS):
            s = text(self.rng, TS_PARTS)
            try:
                o.ts(s)
            except (ValueError, TypeError):
                continue
            except Exception as e:
                self.fail("ts(%r) raised %r" % (s, e))

    def test_redact_output_matches_no_pattern(self):
        for _ in range(ITERATIONS):
            s = text(self.rng, self.rng.choice([LOG_PARTS, NESTED_PARTS]))
            try:
                out = o.redact(s)
            except Exception as e:
                self.fail("redact(%r) raised %r" % (s, e))
            for p in o.SECRET_PATTERNS:
                self.assertIsNone(p.search(out), "redact(%r) = %r still matches %s" % (s, out, p.pattern))
            self.assertEqual(o.redact(out), out)

    def test_redact_removes_planted_secrets(self):
        self.assertEqual(len(SECRETS), len(o.SECRET_PATTERNS), "add a generator for each new pattern")
        for make in SECRETS:
            with self.subTest(make.__name__):
                for _ in range(ITERATIONS // len(SECRETS)):
                    planted, secret = make(self.rng)
                    s = "%s %s %s" % (chars(self.rng, "xyz0189 .,()", 0, 20), planted,
                                      chars(self.rng, "xyz0189 .,()", 0, 20))
                    self.assertNotIn(secret, o.redact(s), "input %r" % s)


if __name__ == "__main__":
    unittest.main()
