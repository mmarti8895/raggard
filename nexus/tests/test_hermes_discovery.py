"""Negative controls for the opt-in Hermes discovery step. No client import."""

import runpy
import unittest
from pathlib import Path
from typing import Any
from unittest.mock import Mock, patch

GATE = Path(__file__).with_name("hermes_discovery.py")
COUNTS = {"excluded": 0, "ignored": 0, "nonregular": 0, "unsupported": 0}
PIN = "b072a0976c97f8f3de2cd540290a2022ac79a0f1"


class DiscoveryTests(unittest.TestCase):
    def setUp(self):
        self.launch = Mock(return_value="observed")
        self.inputs: dict[str, Any] = {
            "consent": True,
            "isolated": True,
            "grant": {
                "commit": PIN,
                "sources": [{"path": f"docs/guide-{i:02}.md"} for i in range(21)],
                "skipped": COUNTS,
            },
        }

    def run_gate(self):
        return runpy.run_path(str(GATE))["discover"](self.launch, **self.inputs)

    def test_missing_authority_never_starts_client(self):
        for key in self.inputs:
            with self.subTest(key=key):
                saved = self.inputs[key]
                self.inputs[key] = None
                with self.assertRaises(PermissionError):
                    self.run_gate()
                self.launch.assert_not_called()
                self.inputs[key] = saved

    def test_consent_and_isolation_require_explicit_true(self):
        for key in ("consent", "isolated"):
            for value in (False, 1, "yes"):
                with (
                    self.subTest(key=key, value=value),
                    patch.dict(self.inputs, {key: value}),
                    self.assertRaises(PermissionError),
                ):
                    self.run_gate()
                self.launch.assert_not_called()

    def test_changed_or_partial_selection_stops(self):
        grant = self.inputs["grant"]
        for field, bad in (
            ("commit", "a" * 40),
            ("skipped", {**COUNTS, "ignored": 1}),
            ("skipped", None),
            ("skipped", {"ignored": 0}),
            ("skipped", {**COUNTS, "excluded": None}),
            ("skipped", {**COUNTS, "excluded": False}),
            ("skipped", {**COUNTS, "unexpected": 0}),
            ("sources", grant["sources"][:-1]),
            ("sources", [*grant["sources"], {"path": "outside.md"}]),
        ):
            with self.subTest(field=field, case=bad):
                self.launch.reset_mock()
                with (
                    patch.dict(grant, {field: bad}),
                    self.assertRaises(PermissionError),
                ):
                    self.run_gate()
                self.launch.assert_not_called()

    def test_one_explicit_attempt(self):
        self.assertEqual(self.run_gate(), "observed")
        self.launch.assert_called_once_with()
