"""Check the Ubuntu common texts referenced by the pinned Native-34 notice ZIP."""

import io
import os
import re
import tarfile
import unittest
from pathlib import Path
from zipfile import ZipFile, ZipInfo

from evaluation.dependencies.native_inventory import checked, digest

BASE = Path(os.environ["RG_QUALIFICATION"])
ORIGINAL = (BASE / "native-34/review-only.zip").read_bytes()
PAYLOAD = (BASE / "native-38/base-files.tar").read_bytes()
MPL = "common-licenses/MPL-1.1"


def build(original: bytes, payload: bytes) -> bytes:
    archive = checked(
        original, "6e5fcde0f8939aae2b98965b5ae8988b641774defa92d640b14918fb5da9c475"
    )
    files = checked(
        payload, "df2f4a44280412616fbd87415262c4f47bdf0c9350daee9363092358876fb256"
    )
    with ZipFile(archive) as source:
        entries = {path: source.read(path) for path in source.namelist()}
    names = set()
    for path, text in entries.items():
        if path.endswith("/copyright"):
            for group in re.findall(
                rb"common-licenses/(\{[^}]+\}|[A-Za-z0-9.-]+)", text
            ):
                names.update(group.decode("ascii").strip("{}").rstrip(".").split(","))
    with tarfile.open(fileobj=files, mode="r:") as package:
        for name in names:
            path = f"common-licenses/{name}"
            stream = package.extractfile(f"./usr/share/{path}")
            assert stream is not None
            entries[path] = stream.read()
    result = io.BytesIO()
    with ZipFile(result, "w") as bundle:
        for path in sorted(entries):
            entry = ZipInfo(path)
            entry.create_system = 3
            bundle.writestr(entry, entries[path])
    return checked(
        result.getvalue(),
        "a0d4dbf3a92e27dc71a22567469402c1592d8b7449adc6e6470b6de45eb66b65",
    ).getvalue()


class CommonNotices(unittest.TestCase):
    def test_bundle(self):
        updated = build(ORIGINAL, PAYLOAD)
        with (
            ZipFile(io.BytesIO(updated)) as bundle,
            ZipFile(io.BytesIO(ORIGINAL)) as old,
        ):
            self.assertEqual(set(bundle.namelist()), {*old.namelist(), MPL})
            self.assertEqual(len(bundle.namelist()), 131)
            for path in old.namelist():
                self.assertEqual(bundle.read(path), old.read(path))
            self.assertEqual(
                digest(bundle.read(MPL)),
                "f849fc26a7a99981611a3a370e83078deb617d12a45776d6c4cada4d338be469",
            )

    def test_reject_substitution(self):
        for inputs in [(ORIGINAL[:-1], PAYLOAD), (ORIGINAL, PAYLOAD[:-1])]:
            with self.assertRaisesRegex(ValueError, "digest mismatch"):
                build(*inputs)
