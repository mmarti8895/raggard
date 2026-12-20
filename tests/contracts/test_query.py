import json
import unittest
from dataclasses import FrozenInstanceError, dataclass, replace
from pathlib import Path
from unittest.mock import patch

from raggard.contracts.query import (
    BudgetLimits,
    QueryRequest,
    decode_query,
    schema_json,
)

ROOT = Path(__file__).resolve().parents[2]
EXAMPLE = {"query": "Where is token redaction implemented?", "source_ids": ["repo-123"]}


def parse(**fields):
    return decode_query(
        json.dumps(EXAMPLE | fields).encode(), BudgetLimits(), remaining_ms=60000
    )


class QueryTests(unittest.TestCase):
    def test_prd_and_immutable_records(self):
        raw = (
            (ROOT / "PRD.md")
            .read_text(encoding="utf8")
            .split("## 8. Data contracts")[1]
            .split("```json")[1]
            .split("```")[0]
        )
        result = decode_query(raw.encode(), BudgetLimits(), remaining_ms=20000)
        self.assertEqual(
            result,
            QueryRequest(
                "Where is token redaction implemented?",
                ("repo-123",),
                BudgetLimits(max_tool_calls=10, timeout_ms=15000),
            ),
        )
        for item, field in ((result, "source_ids"), (result.budget, "max_cost_usd")):
            with self.assertRaises(FrozenInstanceError):
                setattr(item, field, None)
        self.assertEqual(parse().budget, BudgetLimits())
        self.assertEqual(
            parse(query="🙂" * 500, source_ids=[str(i) for i in range(20)]).query,
            "🙂" * 500,
        )

    def test_invalid_records(self):
        for query in ("", "  ", "x" * 501, "x\x00", 2, "\ud800"):
            with self.assertRaises(ValueError):
                parse(query=query)
        for sources in (
            None,
            "repo",
            [],
            [2],
            ["x", "x"],
            ["a\n"],
            ["x" * 65],
            [str(i) for i in range(21)],
        ):
            with self.assertRaises(ValueError):
                parse(source_ids=sources)
        for field, value in (
            ("tenant", "t"),
            ("principal", "me"),
            ("policy", {}),
            ("credential", "c"),
            ("mode", "rlm"),
            ("answer_mode", "raw"),
            ("as_of", False),
            ("budget", None),
        ):
            with self.assertRaises(ValueError):
                parse(**{field: value})
        for field, invalid in (("budget", {}), ("source_ids", ["x"])):
            with self.assertRaises(ValueError):
                replace(parse(), **{field: invalid})

    def test_strict_json(self):
        for raw in (
            b"\xff",
            b"[]",
            b"{}",
            b'{"query":"q"}',
            b'{"source_ids":["a"]}',
            b'{"query":"a","query":"b","source_ids":["a"]}',
            b'{"query":"q","source_ids":["a"],"budget":{"timeout_ms":1,"timeout_ms":1}}',
            b"[" * 1500 + b"]" * 1500,
            b"null",
            b"{",
            b" " * 16385,
            json.loads('"text"'),
        ):
            with self.assertRaises(ValueError):
                decode_query(raw, BudgetLimits(), remaining_ms=50)
        raw = (
            json.dumps(EXAMPLE | {"query": "🙂"}, ensure_ascii=False)
            .encode()
            .ljust(16384)
        )
        self.assertEqual(decode_query(raw, BudgetLimits(), remaining_ms=1).query, "🙂")
        with self.assertRaises(ValueError):
            decode_query(raw + b" ", BudgetLimits(), remaining_ms=1)

    def test_deadline_and_trusted_caps(self):
        limits = BudgetLimits(max_tool_calls=3, timeout_ms=12000)
        raw = json.dumps(EXAMPLE).encode()
        self.assertEqual(
            decode_query(raw, limits, remaining_ms=5000).budget,
            replace(limits, timeout_ms=5000),
        )
        self.assertEqual(decode_query(raw, limits, remaining_ms=13000).budget, limits)
        for deadline in json.loads("[0,-1,true,0.5]"):
            with self.assertRaises(ValueError):
                decode_query(raw, limits, remaining_ms=deadline)
        for field, value in (("timeout_ms", 5001), ("max_tool_calls", 4)):
            with self.assertRaises(ValueError):
                decode_query(
                    json.dumps(EXAMPLE | {"budget": {field: value}}).encode(),
                    limits,
                    remaining_ms=5000,
                )
        for field, invalid in (
            ("max_tool_calls", True),
            ("timeout_ms", 0),
            ("timeout_ms", 60001),
            ("max_depth", 1),
            ("max_model_calls", 13),
            ("max_cost_usd", 1),
            ("max_input_tokens", -1),
            ("max_output_tokens", 1.0),
            ("extra", 0),
        ):
            with self.assertRaises(ValueError):
                parse(budget={field: invalid})
        self.assertEqual(parse(budget={"max_model_calls": 0}).budget.max_model_calls, 0)
        with self.assertRaises(ValueError):
            BudgetLimits(max_tool_calls=31)

    def test_noncanonical_wire_values(self):
        parse(source_ids=["t" * 64], budget={"max_cost_usd": 0, "max_depth": 0})
        for spelling in (
            "NaN",
            "Infinity",
            "-Infinity",
            "1e999",
            "0.0",
            '"0"',
            "true",
            "null",
            "{}",
        ):
            raw = (
                b'{"query":"q","source_ids":["a"],"budget":{"max_cost_usd":'
                + spelling.encode()
                + b"}}"
            )
            with self.assertRaises(ValueError):
                decode_query(raw, BudgetLimits(), remaining_ms=100)
        for raw in (b"\xef\xbb\xbf", b"\xfe\xff"):
            with self.assertRaises(ValueError):
                decode_query(
                    raw + json.dumps(EXAMPLE).encode(), BudgetLimits(), remaining_ms=100
                )

    def test_unreviewed_request_field_cannot_pass_schema_check(self):
        @dataclass(frozen=True)
        class Unreviewed(QueryRequest):
            extra: str = ""

        with (
            patch("raggard.contracts.query.QueryRequest", Unreviewed),
            self.assertRaisesRegex(ValueError, "Review QueryRequest schema fields"),
        ):
            schema_json()

    def test_schema_matches_recorded_bytes(self):
        expected = (ROOT / "docs/contracts/local-query.schema.json").read_text(
            encoding="utf8"
        )
        self.assertEqual(schema_json(), expected)
        schema = json.loads(expected)
        self.assertEqual(schema["required"], ["query", "source_ids"])
        pattern = schema["properties"]["source_ids"]["items"]["not"]["pattern"]
        self.assertRegex("t\n", pattern)
        self.assertNotRegex("repo-123", pattern)
