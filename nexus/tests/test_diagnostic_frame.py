"""Exercise untrusted diagnostic frames with synthetic values only."""

import json
import runpy
import unittest
from pathlib import Path

validate = runpy.run_path(str(Path(__file__).with_name("diagnostic_frame.py")))[
    "validate"
]


def encode(values: list[int]) -> bytes:
    return json.dumps(values, separators=(",", ":")).encode("ascii")


class DiagnosticFrameTests(unittest.TestCase):
    def reject(self, raw: bytes) -> None:
        with self.assertRaises(ValueError) as raised:
            validate(raw)
        self.assertEqual(str(raised.exception), "13")

    def test_identity_failure_suppresses_observations(self):
        self.assertEqual(validate(encode([0] * 9)), [0] * 9)
        for index in range(1, 9):
            values = [0] * 9
            values[index] = 1
            self.reject(encode(values))

    def test_privilege_codes(self):
        for right in range(8):
            for code in range(9, 15):
                values = [1, right, code, 1, 0, 0, 0, 0, 0]
                if (right in (1, 4, 5, 6) and code in (10, 11)) or (
                    right == 3 and code in (12, 13)
                ):
                    self.assertEqual(validate(encode(values)), values)
                else:
                    self.reject(encode(values))
        self.reject(b"[2,1,10,1,0,0,0,0,0]")

    def test_home_counts(self):
        for homes in (
            [1, 0, 0, 0, 0, 0],
            [2, 1, 0, 0, 0, 0],
            [2, 0, 1, 0, 0, 0],
            [2, 0, 0, 1, 0, 0],
            [2, 10, 11, 11, 0, 0],
            [3, 0, 0, 0, 0, 0],
            [3, 0, 0, 0, 0, 1],
            [3, 0, 0, 0, 32, 0],
            [3, 8, 8, 8, 8, 0],
        ):
            values = [1, 4, 10, *homes]
            self.assertEqual(validate(encode(values)), values)

    def test_inconsistent_home_counts(self):
        for homes in (
            [0, 0, 0, 0, 0, 0],
            [4, 0, 0, 0, 0, 0],
            [1, 1, 0, 0, 0, 0],
            [1, 0, 0, 0, 0, 1],
            [2, 0, 0, 0, 0, 0],
            [2, 0, 0, 0, 1, 0],
            [2, 1, 0, 0, 0, 1],
            [2, 11, 11, 11, 0, 0],
            [3, 1, 0, 0, 0, 0],
            [3, 0, 0, 0, 1, 1],
            [3, 0, 0, 0, 0, 2],
            [3, 32, 0, 0, 1, 0],
        ):
            self.reject(encode([1, 1, 10, *homes]))

    def test_noncanonical_and_malformed_frames(self):
        frame = b"[1,4,10,1,0,0,0,0,0]"
        for raw in (
            b"",
            b"{}",
            b"[]",
            frame[:-3] + b"]",
            frame[:-1] + b",0]",
            b" " + frame,
            frame + b"\n",
            frame + b"\xff",
            frame.ljust(65),
        ):
            self.reject(raw)
        for value in (
            b" 4",
            b"04",
            b"100",
            b"-4",
            b"4.0",
            b"4e0",
            b"true",
            b"null",
            b'"4"',
            b"[4]",
        ):
            self.reject(frame.replace(b"4", value))
