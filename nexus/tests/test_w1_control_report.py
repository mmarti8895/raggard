"""Require the control observations to agree with the guest inventory stage."""

import json
import runpy
import unittest
from pathlib import Path

validate = runpy.run_path(str(Path(__file__).with_name("w1_control_report.py")))[
    "validate"
]

CONTROLS = {
    "stage": "controls",
    "identity": 1,
    "controls": 0,
    "primary": -1,
    "quota": -1,
    "bytes": 0,
    "layers": 0,
    "filters": 0,
    "hard": -1,
    "redirects": -1,
    "detail": 0,
    "checks": [1, 1, 4, 1, 3, 1, 2, 1, 1, 1, 1, 1],
}
IDENTITY = dict(CONTROLS, stage="identity", identity=0, checks=[0] * 12)
EXPORT = dict(CONTROLS, stage="export", controls=1, primary=1, quota=1, checks=[1] * 12)
SUCCESS = dict(EXPORT, stage="ok", bytes=500, layers=8, filters=4, hard=0, redirects=0)


def encode(value: object) -> bytes:
    return json.dumps(value).encode("ascii")


class ControlReportTests(unittest.TestCase):
    def reject(self, raw: bytes) -> None:
        with self.assertRaises(ValueError) as rejected:
            validate(raw)
        self.assertEqual(str(rejected.exception), "Invalid W1 report")

    def test_retains_partial_checks_and_later_inventory(self):
        for record in (IDENTITY, CONTROLS, EXPORT, SUCCESS):
            self.assertEqual(validate(encode(record).ljust(2048)), record)

    def test_preserves_independent_failures(self):
        for index in range(12):
            for status in (2, 3):
                checks = [1] * 12
                checks[index] = status
                report = dict(CONTROLS, checks=checks)
                self.assertEqual(validate(encode(report)), report)

    def test_missing_rights_apply_only_to_privilege_inventory(self):
        for status in (4, 5, 6):
            checks = [1, 1, status] + [1] * 9
            self.assertEqual(
                validate(encode(dict(CONTROLS, checks=checks)))["checks"], checks
            )
            self.reject(encode(dict(CONTROLS, checks=[status] + [1] * 11)))

    def test_stage_and_export_preconditions(self):
        for record in (
            dict(IDENTITY, checks=[1] + [0] * 11),
            dict(CONTROLS, checks=[1] * 12),
            dict(CONTROLS, primary=1),
            dict(EXPORT, primary=0),
            dict(EXPORT, quota=0),
            dict(EXPORT, checks=[1] * 11 + [3]),
            dict(SUCCESS, checks=[2] + [1] * 11),
            dict(SUCCESS, layers=7),
        ):
            with self.subTest(record=record):
                self.reject(encode(record))

    def test_vector_bounds_and_types(self):
        values: tuple[object, ...] = (
            0,
            -1,
            7,
            True,
            1.0,
            None,
            "1",
            [1],
            {},
            float("nan"),
        )
        for value in values:
            with self.subTest(value=value):
                self.reject(encode(dict(CONTROLS, checks=[2, 1, value] + [1] * 9)))
        vectors: tuple[object, ...] = ([2] * 11, [2] * 13, None, "1" * 12, {})
        for checks in vectors:
            with self.subTest(checks=checks):
                self.reject(encode(dict(CONTROLS, checks=checks)))

    def test_frame_and_duplicate_rejection(self):
        raw = encode(SUCCESS)
        missing = SUCCESS.copy()
        del missing["checks"]
        for sample in (
            b"[]",
            b"\xff",
            b"[" * 1024 + b"]" * 1024,
            raw.ljust(2049),
            raw + raw,
            b'{"stage":"identity",' + raw[1:],
            b'{"che\\u0063ks":[],' + raw[1:],
            raw.replace(b"[1,", b'[{"a":1,"a":2},'),
            encode(missing),
            encode(dict(SUCCESS, extra="untrusted")),
        ):
            with self.subTest(size=len(sample)):
                self.reject(sample)
