"""A marker can schedule the one read-only check. It grants no authority."""

import os
import runpy
import stat
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

observe = runpy.run_path(str(Path(__file__).with_name("w1_marker.py")))["observe"]
NONCE = "ab078382c45c44b3ab21cfa2cf078132"


class MarkerTests(unittest.TestCase):
    def setUp(self):
        scratch = tempfile.TemporaryDirectory()
        self.addCleanup(scratch.cleanup)
        self.root = Path(scratch.name)
        self.out = self.root / "out"
        self.out.mkdir()
        self.marker = self.out / ("ready-" + NONCE)
        self.report = self.out / "inventory.json"

    def test_marker_then_bounded_report_without_reading_contents(self):
        self.assertIsNone(observe(self.out, NONCE, 1))
        self.marker.touch()
        info = self.marker.lstat()
        expected = (info.st_dev, info.st_ino, info.st_ctime_ns)
        with patch.object(Path, "open", side_effect=AssertionError("live file read")):
            self.assertEqual(observe(self.out, NONCE, info.st_ctime_ns), expected)
        for size in (1, 2048):
            self.report.write_bytes(b"a" * size)
            self.assertEqual(observe(self.out, NONCE, 1, final=True), expected)

    def test_missing_final_files(self):
        with self.assertRaises(ValueError):
            observe(self.out, NONCE, 1, final=True)
        self.marker.touch()
        with self.assertRaises(ValueError):
            observe(self.out, NONCE, 1, final=True)
        self.marker.unlink()
        self.report.write_bytes(b"x")
        with self.assertRaises(ValueError):
            observe(self.out, NONCE, 1, final=True)

    def test_untrusted_names_and_nonce(self):
        for nonce in ("", NONCE.upper(), "g" * 32, NONCE[:-1], NONCE + "1", "../bad"):
            with self.subTest(nonce=nonce), self.assertRaises(ValueError):
                observe(self.out, nonce, 1)
        for name in ("ready-" + "0" * 32, self.marker.name.upper(), "inventory.json"):
            path = self.out / name
            path.touch()
            with self.subTest(name=name), self.assertRaises(ValueError):
                observe(self.out, NONCE, 1)
            path.unlink()

    def test_stale_marker(self):
        self.marker.touch()
        with self.assertRaises(ValueError):
            observe(self.out, NONCE, self.marker.lstat().st_ctime_ns + 1)

    def test_marker_must_be_empty_regular_file(self):
        self.marker.mkdir()
        with self.assertRaises(ValueError):
            observe(self.out, NONCE, 1)
        self.marker.rmdir()
        self.marker.write_bytes(b"x")
        with self.assertRaises(ValueError):
            observe(self.out, NONCE, 1)

    def test_extra_files(self):
        self.marker.touch()
        (self.out / "unexpected").touch()
        with self.assertRaises(ValueError):
            observe(self.out, NONCE, 1)
        self.report.write_bytes(b"{}")
        with self.assertRaises(ValueError):
            observe(self.out, NONCE, 1, final=True)

    def test_report_limits(self):
        self.marker.touch()
        for size in (0, 2049):
            self.report.write_bytes(b"x" * size)
            with self.subTest(size=size), self.assertRaises(ValueError):
                observe(self.out, NONCE, 1, final=True)

    def test_reparse_and_symlink_metadata(self):
        self.marker.touch()
        for info in (
            SimpleNamespace(st_file_attributes=stat.FILE_ATTRIBUTE_REPARSE_POINT),
            SimpleNamespace(st_mode=stat.S_IFLNK),
        ):
            with (
                patch.object(Path, "lstat", return_value=info),
                self.assertRaises(ValueError),
            ):
                observe(self.out, NONCE, 1)

    def test_hard_links_outside_mapping(self):
        self.marker.touch()
        alias = self.root / "alias"
        os.link(self.marker, alias)
        with self.assertRaises(ValueError):
            observe(self.out, NONCE, 1)
        alias.unlink()
        self.report.write_bytes(b"{}")
        os.link(self.report, alias)
        with self.assertRaises(ValueError):
            observe(self.out, NONCE, 1, final=True)
