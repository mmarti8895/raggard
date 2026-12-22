"""Only consistent, bounded diagnostic evidence may leave the W1 harness."""

import json
import runpy
import unittest
from pathlib import Path

validate = runpy.run_path(str(Path(__file__).with_name("wfp_report.py")))["validate"]
FIELDS = [
    "stage",
    "identity",
    "controls",
    "primary",
    "quota",
    "bytes",
    "layers",
    "filters",
    "hard",
    "redirects",
    "detail",
]
STAGES = {
    "identity": (0, 0, -1, -1, 0, 0, 0, -1, -1),
    "controls": (1, 0, -1, -1, 0, 0, 0, -1, -1),
    "export": (1, 1, 0, 1, 0, 0, 0, -1, -1),
    "file": (1, 1, 1, 0, 0, 0, 0, -1, -1),
    "xml": (1, 1, 1, 1, 1, 0, 0, -1, -1),
    "layers": (1, 1, 0, 0, 512, 7, 0, -1, -1),
    "filters": (1, 1, 0, 1, 512, 8, 0, -1, -1),
    "counts": (1, 1, 1, 0, 512, 8, 1, -1, -1),
    "ok": (1, 1, 0, 1, 33554432, 8, 999999, 1, 999998),
}


def record(stage: str, **changes: object) -> dict[str, object]:
    return dict(zip(FIELDS, (stage, *STAGES[stage], 0), strict=True)) | changes


def encode(value: object) -> bytes:
    return json.dumps(value).encode("ascii")


class ReportTests(unittest.TestCase):
    def test_stage_specific_detail_codes(self):
        for stage, upper in (("file", 4), ("xml", 1), ("ok", 0)):
            for code in range(upper + 1):
                expected = record(stage, detail=code)
                self.assertEqual(validate(encode(expected)), expected)
            for code in (-1, upper + 1):
                with self.assertRaises(ValueError):
                    validate(encode(record(stage, detail=code)))

    def test_preserves_each_completed_check(self):
        for stage in STAGES:
            expected = record(stage)
            self.assertEqual(
                validate(encode(dict(reversed(expected.items())))), expected
            )
        for expected in (
            record("layers", layers=0),
            record("layers", layers=8),
            record("filters", filters=999999),
            record("ok", filters=1, hard=0, redirects=0),
        ):
            self.assertEqual(validate(encode(expected)), expected)

    def test_rejects_inconsistent_progress(self):
        for stage, changes in (
            ("identity", {"identity": 1, "controls": 1, "primary": 1, "quota": 0}),
            ("controls", {"identity": 0, "controls": 1, "primary": 0, "quota": 1}),
            ("export", {"controls": 0, "bytes": 1, "primary": -1, "quota": 2}),
            ("file", {"identity": 0, "bytes": 1, "layers": 1}),
            ("xml", {"bytes": 0, "layers": 1, "filters": 1}),
            ("layers", {"bytes": 33554433, "layers": 9, "filters": 1}),
            ("filters", {"layers": 7, "filters": 1000000, "hard": 0}),
            ("counts", {"filters": 0, "hard": 0, "redirects": 0}),
            ("ok", {"layers": -1, "filters": 1000000, "hard": -1, "redirects": -1}),
        ):
            for key, value in changes.items():
                with self.subTest(stage=stage, key=key), self.assertRaises(ValueError):
                    validate(encode(record(stage, **{key: value})))
        with self.assertRaises(ValueError):
            validate(encode(record("ok", hard=2)))

    def test_accepts_only_explicit_fields_and_types(self):
        good = record("ok")
        invalid: tuple[object, ...] = (None, True, 1.0, "unknown", [], {}, float("nan"))
        for key in FIELDS:
            missing = good.copy()
            del missing[key]
            with self.assertRaises(ValueError):
                validate(encode(missing))
            with self.assertRaises(ValueError):
                validate(encode(missing | {"extra": 1}))
            for value in invalid:
                with self.subTest(key=key), self.assertRaises(ValueError):
                    validate(encode(good | {key: value}))
        with self.assertRaises(ValueError):
            validate(encode(good | {"extra": 1}))

    def test_rejects_duplicate_keys_even_with_escapes(self):
        raw = encode(record("ok"))
        for key in (b'"stage"', b'"sta\\u0067e"'):
            with self.assertRaises(ValueError):
                validate(b"{" + key + b':"ok",' + raw[1:])

    def test_enforces_frame_and_hides_untrusted_detail(self):
        raw = encode(record("ok"))
        self.assertEqual(validate(raw.ljust(2048)), record("ok"))
        for sample in (
            b"",
            b"\xff",
            b"[",
            b"null",
            raw.ljust(2049),
            raw + raw,
            b"[" * 1024 + b"]" * 1024,
            encode(list(record("ok").items())),
            encode(record("ok", hard="untrusted")),
        ):
            with self.assertRaises(ValueError) as rejected:
                validate(sample)
            self.assertEqual(str(rejected.exception), "Invalid W1 report")
