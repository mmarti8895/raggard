"""Negative controls for the opt-in Hermes discovery step. No client import."""

import json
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

    def test_discovery_alone_cannot_authorize_a_turn(self):
        target = ("synthetic-runtime", "synthetic-model", "http://127.0.0.1:1234/v1")
        settings = {
            "approved": target,
            "observed": target,
            "tools_verified": True,
            "budget_verified": True,
        }
        turn = runpy.run_path(str(GATE))["start_turn"]
        for field, value in (
            ("approved", None),
            ("observed", ("other", *target[1:])),
            ("observed", (target[0], "other", target[2])),
            ("observed", (*target[:2], target[2] + "/other")),
            ("tools_verified", False),
            ("budget_verified", 1),
            ("grant", None),
            ("isolated", False),
            ("consent", False),
        ):
            with (
                self.subTest(field=field, value=value),
                self.assertRaises(PermissionError),
            ):
                turn(self.launch, **{**self.inputs, **settings, field: value})
        for invalid in (
            (),
            ("", *target[1:]),
            (*target[:2], "https://external.invalid"),
        ):
            with self.subTest(target=invalid), self.assertRaises(PermissionError):
                turn(
                    self.launch,
                    **self.inputs,
                    **{**settings, "approved": invalid, "observed": invalid},
                )
        self.launch.assert_not_called()
        self.assertEqual(turn(self.launch, **self.inputs, **settings), "observed")
        self.launch.assert_called_once_with()


class TurnTests(unittest.TestCase):
    alias = "mcp__raggard__context_query"

    def setUp(self):
        self.args = {"query": "orchid", "scope": "repository"}
        self.check = runpy.run_path(str(GATE))["check_turn"]
        oracle = runpy.run_path(str(GATE.with_name("test_stdio_client_integration.py")))
        self.hit, self.miss = oracle["EXPECTED"], oracle["MISS"]

    @staticmethod
    def render(raw):
        return f"<untrusted_tool_result>{raw}</untrusted_tool_result>"

    def sample(self, args, expected, key="c1"):
        function = {"name": self.alias, "arguments": json.dumps(args)}
        call = {"id": key, "call_id": key, "type": "function", "function": function}
        start = (key, self.alias, args.copy())
        raw = json.dumps(
            {"error": expected}
            if isinstance(expected, str)
            else {"result": json.dumps(expected)}
        )
        return {
            "args": args,
            "expected": expected,
            "completed": True,
            "seen": set(),
            "render": self.render,
            "assistant": {"role": "assistant", "tool_calls": [call]},
            "tool": {
                "role": "tool",
                "name": self.alias,
                "tool_name": self.alias,
                "tool_call_id": key,
                "content": self.render(raw),
            },
            "events": [start, (*start, raw)],
        }

    def test_exact_pair_once_per_attempt(self):
        for args, expected in (
            (self.args, self.hit),
            (dict(self.args, query="zinnia"), self.miss),
            (dict(self.args, query="NoSuchIdentifierQWZT99"), self.miss),
            ({"query": "orchid", "source_ids": ["hidden"]}, "Source unavailable."),
        ):
            sample = self.sample(args, expected)
            self.check(**sample)
            with self.assertRaises(ValueError):
                self.check(**sample)

    def test_missing_or_mismatched_event_never_passes(self):
        sample = self.sample(self.args, self.hit)
        start, finish = sample["events"]
        tool = sample["tool"]
        for key, bad in (
            ("completed", False),
            ("assistant", {"role": "assistant", "content": "orchid"}),
            ("events", []),
            ("events", [start]),
            ("events", [finish, start]),
            ("events", [start, finish, finish]),
            ("events", [("c2", *start[1:]), finish]),
            ("events", [start, ("c2", *finish[1:])]),
            ("events", [start, (*start[:2], {}, finish[3])]),
            ("tool", dict(tool, tool_call_id="c2")),
            ("tool", dict(tool, name="tool_call")),
            ("tool", dict(tool, content="stale")),
            ("tool", dict(tool, content=finish[3])),
        ):
            with self.subTest(key=key), self.assertRaises(ValueError):
                self.check(**{**sample, "seen": set(), key: bad})

    def test_interrupted_call_cannot_later_complete(self):
        sample = self.sample(self.args, self.hit)
        with self.assertRaises(ValueError):
            self.check(**{**sample, "completed": False, "events": sample["events"][:1]})
        with self.assertRaises(ValueError):
            self.check(**sample)
        retry = self.sample(self.args, self.hit, "c2")
        self.check(**{**retry, "seen": sample["seen"]})

    def test_unrendered_content_cannot_establish_a_pair(self):
        sample = self.sample(self.args, self.hit)
        sample.pop("render", None)
        sample["tool"]["content"] = sample["events"][1][3]
        with self.assertRaises((TypeError, ValueError)):
            self.check(**sample)

    def test_arguments_and_callback_payload_must_be_text(self):
        for field in ("arguments", "payload"):
            sample = self.sample(self.args, self.hit)
            if field == "arguments":
                function = sample["assistant"]["tool_calls"][0]["function"]
                function["arguments"] = function["arguments"].encode()
            else:
                start, finish = sample["events"]
                sample["events"] = [start, (*start, finish[3].encode())]
                sample["render"] = lambda data: self.render(data.decode())
            with self.subTest(field=field), self.assertRaises(ValueError):
                self.check(**sample)

    def test_conflicting_or_malformed_payload_is_redacted(self):
        for raw in (
            '{"result":"private","result":"other"}',
            json.dumps(
                {"result": json.dumps(self.hit), "structuredContent": self.miss}
            ),
            "private",
        ):
            sample = self.sample(self.args, self.hit)
            start, _ = sample["events"]
            sample["events"] = [start, (*start, raw)]
            sample["tool"]["content"] = self.render(raw)
            with self.assertRaisesRegex(
                ValueError, "^Unverified Hermes tool event[.]$"
            ):
                self.check(**sample)

    def test_original_call_must_agree_with_callbacks(self):
        for key, value in (
            ("name", "tool_call"),
            ("arguments", json.dumps(dict(self.args, source_ids=["hidden"]))),
            ("arguments", '{"query":"other","query":"orchid","scope":"repository"}'),
        ):
            sample = self.sample(self.args, self.hit)
            sample["assistant"]["tool_calls"][0]["function"][key] = value
            with self.subTest(key=key), self.assertRaises(ValueError):
                self.check(**sample)

    def test_payload_must_match_independent_oracle(self):
        for actual, expected in (
            (self.hit, self.miss),
            (self.hit, "Source unavailable."),
            (dict(self.hit, claims=[]), self.hit),
            (
                dict(self.hit, evidence=[dict(self.hit["evidence"][0], start_byte=0)]),
                self.hit,
            ),
            ("Source unavailable. private detail", "Source unavailable."),
        ):
            sample = self.sample(self.args, actual)
            sample["expected"] = expected
            with self.assertRaises(ValueError):
                self.check(**sample)
