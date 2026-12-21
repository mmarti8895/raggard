"""Offline Native-40 checks for fixed, digest-verified qualification inputs only."""

import gzip
import io
import json
import os
import struct
import tarfile
import unittest
import zlib
from pathlib import Path
from zipfile import ZipFile

from evaluation.dependencies.native_inventory import checked, digest

CACHE = Path(os.environ["RG_QUALIFICATION"])
SOURCES = CACHE / "native-33/rg-native33-sources"
DOCS = Path("docs/phase0/execution")
PINS = json.load(
    checked(
        (DOCS / "native-37/publication.json").read_bytes().replace(b"\r\n", b"\n"),
        "d9b3c68a63e7349da090f9f5bbf1dd9d278027809f13ad2eed8b68d4eef8afe7",
    )
)


def read_pin(path: Path, sha: str, limit: int = 8000000) -> bytes:
    with path.open("rb") as f:
        return checked(f.read(limit + 1), sha).getvalue()


def wheel(name: str) -> bytes:
    return read_pin(
        CACHE / "native-33/rg-inventory32" / PINS[name]["wheel"],
        PINS[name]["wheel_sha256"],
    )


def source(name: str) -> bytes:
    return read_pin(SOURCES / (name + ".tar.gz"), PINS[name]["sdist_sha256"])


def build_member(
    kind: str, artifact_id: str, size: int, sha: str, member_sha: str
) -> bytes:
    data = read_pin(CACHE / "native-39" / (artifact_id + ".zip"), sha, size)
    with ZipFile(io.BytesIO(data)) as z:
        (member,) = [
            i for i in z.infolist() if Path(i.filename).name == PINS["zstandard"][kind]
        ]
        with z.open(member) as stream:
            return checked(stream.read(8000000), member_sha).getvalue()


class Archives(unittest.TestCase):
    def test_wheel(self) -> None:
        published = wheel("zstandard")
        built = build_member(
            "wheel",
            "15871075581",
            5485524,
            "146113d097b508f47291dbf58c5116939572e2d17373e09034edec4295eb3aaf",
            "042c199059beec1fa2a634818dea4121f7e2be839554599191e4ba17da28996a",
        )
        self.assertEqual(len(published), len(built))
        self.assertEqual(sum(x != y for x, y in zip(published, built)), 56)
        for data in (published, built):
            self.assertEqual(
                digest(self.normalize_wheel(data)),
                "960743bd95425b2c8175db4b78dc093b671edbe0b482d5688f112eca9b133641",
            )

    def test_source(self) -> None:
        published = source("zstandard")
        built = build_member(
            "sdist",
            "15867309658",
            731239,
            "25c7c21d391781a48bfde62cdc42c44a5cf225a863c61673f1ad468e69485944",
            "a620ca8a1e5a7d1cf593a642979ebb0cb592bf4f2123969a8a02770de37579f2",
        )
        self.assertNotEqual(len(published), len(built))
        for data in (published, built):
            self.assertEqual(
                digest(self.normalize_source(data)),
                "a29c356456ca72949afb03f5dc127888819aea310c8470acb181e496f30da2a1",
            )

    def test_substitutions(self) -> None:
        with self.assertRaisesRegex(ValueError, "digest mismatch"):
            read_pin(SOURCES / "zstandard.tar.gz", PINS["zstandard"]["wheel_sha256"])
        data = wheel("zstandard")
        altered = bytearray(data)
        central = struct.unpack_from("<I", data, len(data) - 6)[0]
        altered[central + 38] ^= 1
        self.assertNotEqual(
            self.normalize_wheel(bytes(altered)), self.normalize_wheel(data)
        )
        data = source("zstandard")
        raw = bytearray(gzip.decompress(data))
        with tarfile.open(fileobj=io.BytesIO(raw)) as archive:
            member = archive.getmembers()[0]
            member.mode ^= 1
            raw[member.offset : member.offset_data] = member.tobuf()
        changed = (
            data[:31]
            + zlib.compress(raw, 9, wbits=-15)
            + struct.pack("<II", zlib.crc32(raw), len(raw))
        )
        self.assertNotEqual(self.normalize_source(changed), self.normalize_source(data))

    def normalize_wheel(self, data: bytes) -> bytes:
        result = bytearray(data)
        central = struct.unpack_from("<I", data, len(data) - 6)[0]
        with ZipFile(io.BytesIO(data)) as z:
            entries = z.infolist()
            self.assertEqual(len(entries), 14)
            self.assertEqual(len({i.filename for i in entries}), 14)
            self.assertEqual(sum(i.is_dir() for i in entries), 3)
            self.assertIsNone(z.testzip())
            for info in entries:
                local = info.header_offset
                self.assertEqual(data[local : local + 4], b"PK\x03\x04")
                self.assertEqual(data[central : central + 4], b"PK\x01\x02")
                self.assertEqual(struct.unpack_from("<I", data, central + 42)[0], local)
                self.assertEqual(
                    data[local + 10 : local + 14], data[central + 12 : central + 16]
                )
                # DOS time only. Leave both date fields and every other byte intact.
                result[local + 10 : local + 12] = b"\x00\x00"
                result[central + 12 : central + 14] = b"\x00\x00"
                central += 46 + sum(struct.unpack_from("<HHH", data, central + 28))
        self.assertEqual(central, len(data) - 22)
        return bytes(result)

    def normalize_source(self, data: bytes) -> bytes:
        raw = gzip.decompress(data)
        self.assertEqual(len(raw), 3717120)
        header = b"\x1f\x8b\x08\x08" + data[4:8] + b"\x02\xffzstandard-0.26.0.tar\x00"
        trailer = struct.pack("<II", zlib.crc32(raw), len(raw))
        self.assertEqual(data, header + zlib.compress(raw, 9, wbits=-15) + trailer)
        result = bytearray(raw)
        with tarfile.open(fileobj=io.BytesIO(raw), mode="r:") as archive:
            members = archive.getmembers()
            self.assertEqual(len(members), 114)
            self.assertEqual(len({i.name for i in members}), 114)
            self.assertEqual(sum(i.isfile() for i in members), 104)
            self.assertEqual(sum(i.isdir() for i in members), 10)
            for member in members:
                interval = slice(member.offset, member.offset_data)
                self.assertEqual(member.pax_headers, {"mtime": str(member.mtime)})
                self.assertEqual(member.tobuf(), raw[interval])
                member.mtime = 0
                member.pax_headers = {"mtime": "0"}
                normalized = member.tobuf()
                self.assertEqual(len(normalized), len(raw[interval]))
                result[interval] = normalized
        return bytes(result)
