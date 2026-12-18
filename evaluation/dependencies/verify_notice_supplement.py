"""Replay Native-35 from local archives with no network or candidate execution."""

import io
import json
import os
import tarfile
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from zipfile import ZipFile

from evaluation.dependencies import native_inventory as native
from evaluation.dependencies import notice_supplement

BASE = Path(os.environ["RG_QUALIFICATION"])


def receipt(name):
    return json.loads((native.OUT / name).read_bytes())


class NoticeSupplement(unittest.TestCase):
    def test_exact_source_members_and_repeatability(self):
        inventory = receipt("wheel-native.json")
        expected = {
            "headers/yyjson.h.txt": "14ced93743da860dc7b565b9f073fa5cba103132ff5d42048cdfccacd1b79ffc"
        }
        for crate in inventory["crates"]:
            for member, sha in crate["notices"].items():
                expected["crates/" + member] = sha
        for notices in inventory["source_notices"].values():
            for member, sha in notices.items():
                expected["sdists/" + member] = sha
        for row in receipt("wit-notices.json"):
            expected["upstream/wit-bindgen-rt-0.39.0/" + Path(row["url"]).name] = row[
                "sha256"
            ]
        for row in receipt("build-inputs.json"):
            if row["package"] in {"libyaml", "libffi"}:
                for member, sha in row["members"].items():
                    expected["candidates/" + member] = sha
        self.assertEqual(len(expected), 414)
        data = notice_supplement.build(BASE)
        self.assertEqual(
            native.digest(data),
            "18d5fb7e4fb893c4c6444d98565aa87c009ae8aaa82c39c61d6252fef008ad9c",
        )
        self.assertEqual(data, notice_supplement.build(BASE))
        with ZipFile(io.BytesIO(data)) as archive:
            self.assertEqual(archive.namelist(), sorted(expected))
            for name, sha in expected.items():
                self.assertEqual(native.digest(archive.read(name)), sha, name)

    def test_directory_cannot_supply_a_notice(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "example.tar"
            with tarfile.open(path, "w") as archive:
                member = tarfile.TarInfo("LICENSE")
                member.type = tarfile.DIRTYPE
                archive.addfile(member)
            with self.assertRaisesRegex(ValueError, "expected regular file: LICENSE"):
                list(
                    notice_supplement._members(
                        path,
                        native.digest(path.read_bytes()),
                        "crates",
                        {"LICENSE": native.digest(b"")},
                    )
                )

    def test_tampered_inputs_fail_closed(self):
        original = Path.read_bytes
        for filename, prefix, reason in (
            ("wheel-native.json", b"!", "digest mismatch"),
            ("ahash-0.8.12.crate", b"!", "digest mismatch"),
            ("LICENSE-MIT", b"!", "digest mismatch"),
            ("LICENSE-MIT", b"", "size mismatch"),
        ):

            def altered(path, target=filename, replacement=prefix):
                data = original(path)
                return replacement + data[1:] if path.name == target else data

            with (
                self.subTest(filename=filename, reason=reason),
                patch.object(Path, "read_bytes", altered),
                self.assertRaisesRegex(ValueError, reason),
            ):
                notice_supplement.build(BASE)
