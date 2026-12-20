"""Offline component checks for the checked-in schemas in the private profile."""

import json
import unittest
from dataclasses import asdict, replace
from datetime import UTC, datetime, timedelta
from hashlib import sha256
from importlib import import_module
from pathlib import Path

from raggard.contracts.evidence import Binding, Citation, CurrentSource, Locator
from raggard.contracts.handoff import Scope, release_batch
from raggard.contracts.query import BudgetLimits, decode_query

ROOT = Path(__file__).resolve().parents[2]
NOW = datetime(2026, 12, 20, tzinfo=UTC)


def validator(name):
    schema = json.loads(
        (ROOT / f"docs/contracts/local-{name}.schema.json").read_bytes()
    )
    jsonschema = import_module("jsonschema")
    validator_type = jsonschema.Draft202012Validator
    validator_type.check_schema(schema)
    checker = jsonschema.FormatChecker()

    @checker.checks("date-time", raises=ValueError)
    def calendar(value):
        if isinstance(value, str):
            datetime.fromisoformat(value)
        return True

    return validator_type(schema, format_checker=checker)


class PrivateFoundation(unittest.TestCase):
    def setUp(self):
        self.query = validator("query")
        self.evidence = validator("evidence")
        section = (
            (ROOT / "PRD.md")
            .read_text(encoding="utf8")
            .split("## 8. Data contracts")[1]
        )
        self.raw = section.split("```json")[1].split("```")[0].encode()
        self.request = decode_query(self.raw, BudgetLimits(), remaining_ms=15000)
        binding = Binding(
            "lab", "reader", "notes", "repo-123", "v1", "acl1", "policy1", "local"
        )
        prefix = "Résumé 📎\r\n".encode()
        quote = b"Mask tokens before export."
        raw = prefix + quote
        locator = Locator("guide.md", 2, len(prefix), len(raw))
        self.source = CurrentSource(
            binding, "E1", locator, raw, NOW + timedelta(seconds=1)
        )
        self.citation = Citation(
            "E1",
            binding,
            locator,
            "sha256:" + sha256(raw).hexdigest(),
            "sha256:" + sha256(quote).hexdigest(),
            NOW,
        )
        self.wire = asdict(self.citation) | {"retrieved_at": NOW.isoformat()}

    def test_prd_request_and_runtime_only_limits(self):
        self.query.validate(json.loads(self.raw))
        self.assertEqual(self.request.budget.timeout_ms, 15000)
        for limits, remaining in [
            (BudgetLimits(), 14999),
            (BudgetLimits(max_tool_calls=9), 15000),
        ]:
            with self.assertRaises(ValueError):
                decode_query(self.raw, limits, remaining_ms=remaining)

    def test_invalid_selections_and_overrides(self):
        invalid: tuple[dict[str, object], ...] = (
            {"principal_id": "reader"},
            {"source_ids": []},
            {"source_ids": ["repo-123"] * 2},
            {"source_ids": ["repo-123\n"]},
            {"source_ids": ["a" * 65]},
            {"budget": {"max_cost_usd": 1}},
            {"query": "x" * 501},
        )
        for change in invalid:
            with self.subTest(change=change):
                payload = json.loads(self.raw) | change
                self.assertFalse(self.query.is_valid(payload))
                with self.assertRaises(ValueError):
                    decode_query(
                        json.dumps(payload).encode(), BudgetLimits(), remaining_ms=15000
                    )

    def test_invalid_serialized_citations(self):
        self.evidence.validate(self.wire)
        self.evidence.validate(self.wire | {"retrieved_at": "2026-12-20T00:00:00Z"})
        for change in (
            {"extra": True},
            {"content_sha256": "sha256:1234"},
            {"binding": self.wire["binding"] | {"source_id": "notes/1"}},
            {"locator": self.wire["locator"] | {"path": " "}},
            {"locator": self.wire["locator"] | {"line": 0}},
            {"locator": self.wire["locator"] | {"start_byte": -1}},
            {"locator": self.wire["locator"] | {"end_byte": 400001}},
            {"retrieved_at": "2026-02-30T00:00:00Z"},
            {"retrieved_at": "2026-12-20T00:00:00+01:00"},
            {"retrieved_at": NOW.isoformat() + "\n"},
            {"retrieved_at": None},
        ):
            with self.subTest(change=change):
                self.assertFalse(self.evidence.is_valid(self.wire | change))

    def test_shape_alone_never_authorizes_disclosure(self):
        self.evidence.validate(self.wire)
        snapshot = {"E1": self.source}

        def show():
            return release_batch(
                Scope("lab", "reader", "notes", "policy1"),
                self.request,
                (self.citation,),
                lambda ids: {k: snapshot[k] for k in ids if k in snapshot},
                lambda: NOW,
            )

        self.assertEqual(show(), ("Mask tokens before export.",))
        changed = b"X" + self.source.content[1:]
        snapshot["E1"] = replace(self.source, content=changed)
        self.assertIsNone(show())
        snapshot.clear()
        self.assertIsNone(show())
