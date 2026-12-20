"""Replay the measured Nexus rows through the private Python contract."""

import json
import unittest
from dataclasses import replace
from datetime import datetime, timedelta
from hashlib import sha256
from pathlib import Path

from raggard.contracts.evidence import Binding, Citation, CurrentSource, Locator
from raggard.contracts.handoff import Scope, release_batch
from raggard.contracts.query import BudgetLimits, decode_query

ROOT = Path(__file__).resolve().parents[2]
TIME = datetime.fromisoformat("2026-12-20T00:00:00+00:00")


class MixedHandoff(unittest.TestCase):
    def setUp(self):
        raw = (
            (ROOT / "eval/manifests/development.json")
            .read_bytes()
            .replace(b"\r\n", b"\n")
        )
        self.report = json.loads(
            (ROOT / "docs/phase0/platform-results/development.json").read_bytes()
        )
        self.assertEqual(self.report["manifest"], sha256(raw).hexdigest())
        data = json.loads(raw)
        self.inputs = {item["id"]: item for item in data["cases"]}
        self.sources = data["sources"]
        self.scope = Scope("lab", "reader", "generic", "policy-v1")
        self.clock = TIME

    def prepare(self, row):
        item = self.inputs[row["case"]]
        request = decode_query(
            json.dumps(
                {"query": item["query"], "source_ids": item["allowed"]}
            ).encode(),
            BudgetLimits(),
            remaining_ms=1000,
        )
        self.receipts = {}
        citations = []
        for i, hit in enumerate(row["results"]):
            key = f"E{i + 1}"
            name = hit["source_id"]
            binding = Binding(
                "lab",
                "reader",
                "generic",
                name,
                hit["git"]["commit"],
                item["id"],
                "policy-v1",
                "local",
            )
            loc = Locator(
                hit["git"]["path"], hit["line"], hit["start_byte"], hit["end_byte"]
            )
            citations.append(
                Citation(
                    key,
                    binding,
                    loc,
                    "sha256:" + hit["source_sha256"],
                    "sha256:" + sha256(hit["text"].encode()).hexdigest(),
                    TIME,
                )
            )
            source = self.sources[name]["text"].encode()
            lines = source.split(b"\n")
            line = hit["line"]
            start = sum(len(s) + 1 for s in lines[: line - 1])
            original = Locator(name + ".md", line, start, start + len(lines[line - 1]))
            self.receipts[key] = CurrentSource(
                replace(binding, source_version=sha256(source).hexdigest()),
                key,
                original,
                source,
                TIME + timedelta(seconds=1),
            )
        return request, tuple(citations)

    def snapshot(self, ids):
        return {key: self.receipts[key] for key in ids if key in self.receipts}

    def show(self, request, items):
        return release_batch(
            self.scope, request, items, self.snapshot, lambda: self.clock
        )

    def test_all_measured_citations_and_empty_grants(self):
        checked = denied = 0
        for run in self.report["runs"]:
            for row in run["rows"]:
                if row["status"] == "denied":
                    with self.assertRaises(ValueError):
                        self.prepare(row)
                    denied += 1
                    continue
                request, items = self.prepare(row)
                self.assertEqual(
                    self.show(request, items),
                    tuple(hit["text"] for hit in row["results"]),
                )
                checked += len(items)
        self.assertEqual((checked, denied), (168, 18))

    def test_no_partial_disclosure_or_mixed_scopes(self):
        row = next(
            r for r in self.report["runs"][0]["rows"] if r["case"] == "two_sources"
        )
        request, items = self.prepare(row)
        self.assertEqual(len(items), 2)
        for key in ("tenant_id", "principal_id", "context_version", "policy_revision"):
            with self.subTest(field=key):
                other = replace(self.scope, **{key: "other"})
                self.assertIsNone(
                    release_batch(other, request, items, self.snapshot, lambda: TIME)
                )
        self.assertIsNone(self.show(replace(request, source_ids=("guide",)), items))
        self.assertIsNone(self.show(request, items * 2))
        self.assertIsNone(self.show(request, (items[0], items[0])))
        self.receipts.pop(items[-1].id)
        self.assertIsNone(self.show(request, items))

    def test_earliest_grant_must_still_be_valid_after_last_read(self):
        row = next(
            r for r in self.report["runs"][0]["rows"] if r["case"] == "two_sources"
        )
        request, items = self.prepare(row)
        last = items[-1].id
        self.receipts[last] = replace(
            self.receipts[last], expires_at=TIME + timedelta(minutes=1)
        )

        def resolve(ids):
            self.assertEqual(ids, tuple(item.id for item in items))
            self.clock += timedelta(seconds=1)
            return self.snapshot(ids)

        self.assertIsNone(
            release_batch(self.scope, request, items, resolve, lambda: self.clock)
        )
