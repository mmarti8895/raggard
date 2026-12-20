import unittest
from dataclasses import FrozenInstanceError, replace
from datetime import datetime, timedelta
from hashlib import sha256

from raggard.contracts.evidence import (
    Binding,
    Citation,
    CurrentSource,
    Locator,
    disclose,
)


class Handoff(unittest.TestCase):
    def setUp(self):
        self.t = datetime.fromisoformat("2026-12-20T00:00:00+00:00")
        self.prefix = "Résumé 📎\r\n".encode()
        self.quote = "L’orchidée."
        raw = self.prefix + self.quote.encode()
        self.binding = Binding(
            "tenant",
            "principal",
            "node@v3",
            "notes",
            "rev1",
            "acl1",
            "policy1",
            "internal",
        )
        self.source = CurrentSource(
            self.binding,
            "E1",
            Locator("guide.md", 2, len(self.prefix), len(raw)),
            raw,
            self.t + timedelta(seconds=1),
        )
        self.citation = Citation(
            "E1",
            self.binding,
            Locator("guide.md", 2, len(self.prefix), len(raw)),
            "sha256:" + sha256(raw).hexdigest(),
            "sha256:" + sha256(self.quote.encode()).hexdigest(),
            self.t,
        )
        self.revoked = False
        self.calls = []

    def resolve(self, citation_id):
        self.calls.append(citation_id)
        return None if self.revoked else self.source

    def show(self, citation):
        return disclose(citation, self.resolve, lambda: self.t)

    def test_release_reloads_and_only_returns_the_verified_quote(self):
        self.assertEqual(self.show(self.citation), self.quote)
        self.assertRaises(
            FrozenInstanceError, setattr, self.citation.locator, "line", 3
        )
        self.revoked = True
        self.assertIsNone(self.show(self.citation))
        self.assertEqual(self.calls, ["E1", "E1"])

    def test_grant_changes_invalidate_evidence_even_for_identical_bytes(self):
        for key in vars(self.binding):
            with self.subTest(field=key):
                self.source = replace(
                    self.source, binding=replace(self.binding, **{key: "changed"})
                )
                self.assertIsNone(self.show(self.citation))
        self.source = replace(
            self.source, binding=self.binding, content=self.source.content + b"!"
        )
        self.assertIsNone(self.show(self.citation))

    def test_deny_stale_or_invalid_clock(self):
        for instant in [
            self.source.expires_at,
            self.t - timedelta(seconds=1),
            self.t.replace(tzinfo=None),
        ]:
            self.t = instant
            self.assertIsNone(self.show(self.citation))
        self.t = self.citation.retrieved_at
        self.assertIsNone(
            self.show(replace(self.citation, retrieved_at=self.t.replace(tzinfo=None)))
        )
        self.source = replace(self.source, expires_at=self.t.replace(tzinfo=None))
        self.assertIsNone(self.show(self.citation))

    def test_deny_mismatched_or_malformed_locations(self):
        for fields in (
            {"path": "elsewhere"},
            {"start_byte": -1},
            {"end_byte": 999},
            {"start_byte": True},
            {"line": 2.0},
            {"end_byte": False},
            {"line": 1},
            {"end_byte": len(self.prefix)},
            {"start_byte": len(self.prefix) + 1},
            {"start_byte": len(self.prefix) + 2},
            {"start_byte": 2},
        ):
            with self.subTest(fields=fields):
                self.assertIsNone(
                    self.show(
                        replace(
                            self.citation,
                            locator=replace(self.citation.locator, **fields),
                        )
                    )
                )

    def test_repeated_quotes_cannot_change_citation_identity_or_position(self):
        self.assertIsNone(self.show(replace(self.citation, id="E2")))
        doubled = self.source.content + b"\n" + self.quote.encode()
        self.source = replace(self.source, content=doubled)
        original = replace(
            self.citation, content_sha256="sha256:" + sha256(doubled).hexdigest()
        )
        self.assertEqual(self.show(original), self.quote)
        shifted = Locator(
            "guide.md", 3, len(self.prefix) + len(self.quote.encode()) + 1, len(doubled)
        )
        self.assertIsNone(self.show(replace(original, locator=shifted)))

    def test_inconsistent_source_receipt_is_not_disclosable(self):
        original = self.citation.locator
        for loc in (
            replace(original, line=1),
            replace(original, start_byte=len(self.prefix) + 2),
            replace(original, start_byte=len(self.prefix) + 1),
            replace(original, start_byte=-1),
            replace(original, end_byte=999),
        ):
            self.source = replace(self.source, locator=loc)
            self.assertIsNone(self.show(replace(self.citation, locator=loc)))

    def test_missing_metadata_is_never_a_grant(self):
        self.assertIsNone(self.show(replace(self.citation, id="")))
        self.assertIsNone(self.show(replace(self.citation, content_sha256="bad")))
        bad = replace(self.binding, principal_id="")
        self.source = replace(self.source, binding=bad)
        self.assertIsNone(self.show(replace(self.citation, binding=bad)))
