"""Tests for refresh.py, the script in the konflux-factory-refresh ConfigMap.

The script is YAML text, so linters never see it. These tests take the block
from factory.yaml and run it as a module, without the final main() call.
"""
import contextlib
import gzip
import hashlib
import io
import json
import os
import re
import tarfile
import tempfile
import textwrap
import time
import unittest
from pathlib import Path
from unittest import mock


MANIFEST = Path(__file__).with_name("factory.yaml")
OCI = "application/vnd.oci.image.manifest.v1+json"


def load_script():
    """Run refresh.py without main(); return its namespace."""
    match = re.search(r"(?m)^  refresh\.py: \|\n((?:    .*\n|\n)+)", MANIFEST.read_text())
    if match is None:
        raise AssertionError("refresh.py block not found in factory.yaml")
    source = textwrap.dedent(match.group(1))
    tail = "\n\nmain()\n"
    if not source.endswith(tail):
        raise AssertionError("refresh.py no longer ends with a main() call")
    namespace = {"__name__": "refresh"}
    exec(compile(source[: -len(tail)] + "\n", "refresh.py", "exec"), namespace)
    return namespace


def sha(data):
    return "sha256:" + hashlib.sha256(data).hexdigest()


class Response:
    """What urlopen returns: read() and headers. A drop is an OSError."""

    def __init__(self, data, headers=None, drop_after=None):
        self.data, self.headers, self.drop_after = data, headers or {}, drop_after
        self.pos = 0

    def read(self, size=-1):
        if self.drop_after is not None and self.pos >= self.drop_after:
            raise ConnectionResetError("dropped")
        end = len(self.data) if size < 0 else self.pos + size
        if self.drop_after is not None:
            end = min(end, self.drop_after)
        chunk = self.data[self.pos:end]
        self.pos = end
        return chunk


class Registry:
    """A fake get() for one blob. The first `drops` connections break after
    `chunk` bytes. With `drops` None every connection fails to open."""

    def __init__(self, data, drops=0, chunk=4, honour_range=True):
        self.data, self.drops, self.chunk = data, drops, chunk
        self.honour_range, self.calls, self.ranges = honour_range, 0, []

    def __call__(self, url, **headers):
        self.calls += 1
        if self.drops is None:
            raise ConnectionRefusedError("refused")
        start = int(re.fullmatch(r"bytes=(\d+)-", headers["Range"])[1])
        self.ranges.append(headers["Range"])
        if not self.honour_range:
            return Response(self.data)
        broken = self.calls <= self.drops
        return Response(self.data[start:], {
            "Content-Range": f"bytes {start}-{len(self.data) - 1}/{len(self.data)}"},
            drop_after=self.chunk if broken else None)


def layer_of(data):
    return {"digest": sha(data), "size": len(data)}


def tar_gz(files):
    buffer = io.BytesIO()
    with tarfile.open(fileobj=buffer, mode="w:gz") as tar:
        for name, content in files.items():
            info = tarfile.TarInfo(name)
            info.size = len(content)
            tar.addfile(info, io.BytesIO(content))
    return buffer.getvalue()


def write_repo(root, hrefs, present=True):
    """A tree whose metadata lists hrefs; the files exist when present."""
    (root / "repodata").mkdir(parents=True, exist_ok=True)
    (root / "repodata/repomd.xml").write_text(
        '<repomd xmlns="http://linux.duke.edu/metadata/repo">'
        '<data type="filelists"><location href="repodata/other.xml.gz"/></data>'
        '<data type="primary"><location href="repodata/primary.xml.gz"/></data>'
        "</repomd>")
    items = "".join(f'<package><location href="{h}"/></package>' for h in hrefs)
    with gzip.open(root / "repodata/primary.xml.gz", "wt") as f:
        f.write(f'<metadata xmlns="http://linux.duke.edu/metadata/common">{items}</metadata>')
    if present:
        for href in hrefs:
            (root / href).parent.mkdir(parents=True, exist_ok=True)
            (root / href).write_text(href)


class Script(unittest.TestCase):
    def setUp(self):
        self.ns = load_script()
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.cache = Path(self.temp.name) / "cache"
        self.cache.mkdir()
        self.ns["cache"] = self.cache
        self.ns["tmp"] = Path(self.temp.name)
        for key, name in (("live", "factory"), ("new", "factory.next"),
                          ("old", "factory.previous")):
            self.ns[key] = self.cache / name
        sleep = mock.patch.object(time, "sleep")
        sleep.start()
        self.addCleanup(sleep.stop)
        # The script prints progress; keep it out of the test output.
        quiet = contextlib.redirect_stdout(io.StringIO())
        quiet.__enter__()
        self.addCleanup(quiet.__exit__, None, None, None)


class BlobTest(Script):
    def blob(self, registry, data):
        self.ns["get"] = registry
        return self.ns["Blob"](layer_of(data), "Bearer t")

    def read_all(self, blob):
        out = b""
        while chunk := blob.read(4):
            out += chunk
        return out

    def test_read_resumes_after_dropped_connection(self):
        data = b"0123456789"
        registry = Registry(data, drops=1)
        blob = self.blob(registry, data)
        self.assertEqual(self.read_all(blob), data)
        self.assertEqual(registry.ranges, ["bytes=0-", "bytes=4-"])
        self.assertEqual("sha256:" + blob.sha.hexdigest(), sha(data))

    def test_read_survives_twenty_drops(self):
        data = b"0123456789"
        registry = Registry(data, drops=20, chunk=0)
        self.assertEqual(self.read_all(self.blob(registry, data)), data)

    def test_read_exits_after_more_than_twenty_drops(self):
        data = b"0123456789"
        registry = Registry(data, drops=None)
        blob = self.blob(registry, data)
        with self.assertRaises(SystemExit) as caught:
            blob.read(4)
        self.assertIn("too many dropped", str(caught.exception))
        self.assertEqual(registry.calls, 21)

    def test_connect_exits_if_resume_ignores_range(self):
        data = b"0123456789"
        registry = Registry(data, drops=0, honour_range=False)
        blob = self.blob(registry, data)
        blob.at = 4
        with self.assertRaises(SystemExit) as caught:
            blob.connect()
        self.assertIn("did not resume", str(caught.exception))

    def test_connect_accepts_a_fresh_download_without_content_range(self):
        data = b"0123456789"
        blob = self.blob(Registry(data, honour_range=False), data)
        blob.connect()
        self.assertEqual(blob.stream.read(), data)


class UnpackTest(Script):
    def unpack(self, files, layer=None):
        data = tar_gz(files)
        self.ns["get"] = Registry(data)
        self.ns["new"].mkdir()
        self.ns["unpack"](layer or layer_of(data), "Bearer t")

    def test_unpacks_repository_members(self):
        self.unpack({"repository/Packages/a.rpm": b"a", "./repository/b.rpm": b"b"})
        new = self.ns["new"]
        self.assertEqual((new / "Packages/a.rpm").read_bytes(), b"a")
        self.assertEqual((new / "b.rpm").read_bytes(), b"b")

    def test_exits_on_wrong_layer_digest(self):
        data = tar_gz({"repository/a.rpm": b"a"})
        wrong = {"digest": sha(b"something else"), "size": len(data)}
        with self.assertRaises(SystemExit) as caught:
            self.unpack({"repository/a.rpm": b"a"}, layer=wrong)
        self.assertIn("wrong checksum", str(caught.exception))

    def test_skips_members_outside_repository(self):
        self.unpack({"repository/a.rpm": b"a", "etc/passwd": b"x",
                     "repositoryx/c.rpm": b"c", "../escape": b"e"})
        found = sorted(p.name for p in self.cache.rglob("*") if p.is_file())
        self.assertEqual(found, ["a.rpm"])


class PackagesTest(Script):
    def test_lists_hrefs_of_primary_metadata(self):
        tree = self.cache / "tree"
        write_repo(tree, ["Packages/a.rpm", "Packages/b.rpm"])
        self.assertEqual(self.ns["packages"](tree), {"Packages/a.rpm", "Packages/b.rpm"})

    def test_exits_if_primary_is_not_gzip(self):
        tree = self.cache / "tree"
        write_repo(tree, ["a.rpm"])
        repomd = tree / "repodata/repomd.xml"
        repomd.write_text(repomd.read_text().replace("primary.xml.gz", "primary.xml.zst"))
        with self.assertRaises(SystemExit) as caught:
            self.ns["packages"](tree)
        self.assertIn("not gzip", str(caught.exception))


class ExchangeTest(Script):
    def test_exchange_swaps_two_directories(self):
        a, b = self.cache / "a", self.cache / "b"
        a.mkdir()
        b.mkdir()
        (a / "x").write_text("a")
        (b / "x").write_text("b")
        try:
            self.ns["exchange"](a, b)
        except OSError as error:
            self.skipTest(f"renameat2 RENAME_EXCHANGE unsupported here: {error}")
        self.assertEqual((a / "x").read_text(), "b")
        self.assertEqual((b / "x").read_text(), "a")


class MainTest(Script):
    def setUp(self):
        super().setUp()
        ns = self.ns
        self.manifest = json.dumps({"mediaType": OCI, "layers": [layer_of(b"l")]}).encode()
        self.digest = sha(self.manifest)
        self.unpacked = []
        self.new_tree = ["Packages/new.rpm"]

        def get(url, **headers):
            if "/token" in url:
                return io.BytesIO(b'{"token": "t"}')
            return io.BytesIO(self.manifest)

        def unpack(layer, auth):
            self.unpacked.append(layer)
            self.seen_stale = (ns["new"] / "stale").exists()
            write_repo(ns["new"], self.new_tree)

        def exchange(a, b):
            spare = a.with_name("spare")
            a.rename(spare)
            b.rename(a)
            spare.rename(b)

        ns.update(get=get, unpack=unpack, exchange=exchange, free_gb=lambda: 1000,
                  wait_for_disk=lambda: None, verify=mock.Mock())
        self.seen_stale = None

    def live_tree(self, hrefs, digest="sha256:old"):
        write_repo(self.ns["live"], hrefs)
        (self.ns["live"] / ".digest").write_text(digest + "\n")

    def test_leaves_live_tree_alone_when_digest_matches(self):
        self.live_tree(["Packages/a.rpm"], digest=self.digest)
        before = sorted(str(p) for p in self.cache.rglob("*"))
        self.ns["main"]()
        self.assertEqual(self.unpacked, [])
        self.ns["verify"].assert_not_called()
        self.assertEqual(sorted(str(p) for p in self.cache.rglob("*")), before)
        self.assertEqual((self.ns["live"] / ".digest").read_text().strip(), self.digest)

    def test_replaces_live_tree_when_digest_differs(self):
        self.live_tree(["Packages/a.rpm"])
        self.ns["main"]()
        live = self.ns["live"]
        self.ns["verify"].assert_called_once_with(self.digest)
        self.assertEqual((live / ".digest").read_text().strip(), self.digest)
        self.assertTrue((live / "Packages/new.rpm").is_file())
        # The dropped package stays, linked to the copy in the previous tree.
        self.assertTrue(os.path.samefile(live / "Packages/a.rpm",
                                         self.ns["old"] / "Packages/a.rpm"))

    def test_removes_stale_next_tree_before_unpacking(self):
        self.live_tree(["Packages/a.rpm"])
        self.ns["new"].mkdir()
        (self.ns["new"] / "stale").write_text("left by a stopped run")
        self.ns["old"].mkdir()
        (self.ns["old"] / "stale").write_text("two trees back")
        self.ns["main"]()
        self.assertEqual(self.seen_stale, False)
        self.assertFalse((self.ns["live"] / "stale").exists())
        self.assertFalse((self.ns["old"] / "stale").exists())

    def test_hard_link_step_ignores_dotdot_paths(self):
        live = self.ns["live"]
        self.live_tree(["Packages/a.rpm", "sub/../escaped.rpm"])
        self.ns["main"]()
        self.assertTrue((live / "Packages/a.rpm").is_file())
        self.assertFalse((live / "escaped.rpm").exists())


if __name__ == "__main__":
    unittest.main()
