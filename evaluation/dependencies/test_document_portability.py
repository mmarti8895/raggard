"""Independent expectations for the two synthetic, immutable documents."""

import hashlib
import json
import unittest
from pathlib import Path

from evaluation.dependencies.document_portability import replay, revise_notes


def expected(owner):
    return {
        "owner": owner,
        "source": owner + "-guide",
        "revision": "v3",
        "text": "Release\nCafé opens now.\n",
        "span": [8, 24],
        "notes": {"a/b~c": ["checked", "current"]},
    }


class DocumentTransfer(unittest.TestCase):
    def test_selected_codecs_match_standard_library(self):
        root = Path(__file__).resolve().parents[2]
        receipt = json.loads(
            (
                root / "docs/phase0/execution/document-portability-47/observations.json"
            ).read_bytes()
        )
        self.assertEqual(
            receipt["versions"],
            {"jsonpatch": "1.48", "jsonpointer": "3.12", "orjson": "3.13.0"},
        )
        self.assertEqual(len(receipt["records"]), 2)
        for owner, encoded in zip(("rg_alpha", "rg_bravo"), receipt["records"]):
            raw = bytes.fromhex(encoded)
            reference = json.dumps(
                expected(owner),
                sort_keys=True,
                ensure_ascii=False,
                separators=(",", ":"),
            ).encode()
            self.assertEqual(raw, reference)
            key = (owner, owner + "-guide", "v3")
            grant = {key: hashlib.sha256(reference).hexdigest()}
            self.assertEqual(replay(raw, key, grant), "Café opens now.")
            other = "rg_bravo" if owner == "rg_alpha" else "rg_alpha"
            with self.assertRaises(PermissionError):
                replay(raw, (other, other + "-guide", "v3"), grant)
            grant.clear()
            with self.assertRaises(PermissionError):
                replay(raw, key, grant)

    def test_patch_gets_only_notes_and_cannot_mutate_the_original(self):
        doc = expected("rg_alpha")

        def revise(notes):
            notes["a/b~c"].append("new")
            return notes

        updated = revise_notes(doc, revise)
        self.assertEqual(updated["notes"]["a/b~c"], ["checked", "current", "new"])
        self.assertEqual(doc, expected("rg_alpha"))

    def test_reject_protected_field_or_changed_shape(self):
        for notes in (None, {"owner": "rg_bravo"}, {"a/b~c": [3]}, {"a/b~c": "text"}):
            with self.assertRaises(ValueError):
                revise_notes(expected("rg_alpha"), lambda _, value=notes: value)

    def setUp(self):
        self.key = ("rg_alpha", "rg_alpha-guide", "v3")
        self.raw = json.dumps(
            expected("rg_alpha"),
            sort_keys=True,
            ensure_ascii=False,
            separators=(",", ":"),
        ).encode()
        self.grants = {self.key: hashlib.sha256(self.raw).hexdigest()}

    def test_export_preserves_original_byte_span(self):
        self.assertEqual(replay(self.raw, self.key, self.grants), "Café opens now.")

    def test_only_the_current_grant_and_exact_bytes_are_accepted(self):
        with self.assertRaises(PermissionError):
            replay(self.raw, self.key, {})
        with self.assertRaises(PermissionError):
            replay(self.raw + b" ", self.key, self.grants)

    def test_reject_mislabelled_import_even_with_matching_digest(self):
        for key in [
            ("rg_bravo", "rg_alpha-guide", "v3"),
            ("rg_alpha", "rg_bravo-guide", "v3"),
            ("rg_alpha", "rg_alpha-guide", "v4"),
        ]:
            with self.assertRaises(ValueError):
                replay(self.raw, key, {key: self.grants[self.key]})

    def test_reject_bad_ranges_before_slicing(self):
        for span in ([-1, 3], [2, 2], [4, 2], [0, 26], [False, 5], [8, 12]):
            raw = json.dumps(
                dict(expected("rg_alpha"), span=span),
                sort_keys=True,
                ensure_ascii=False,
                separators=(",", ":"),
            ).encode()
            with self.assertRaises(ValueError):
                replay(raw, self.key, {self.key: hashlib.sha256(raw).hexdigest()})

    def test_reject_noncanonical_or_malformed_export_even_if_granted(self):
        for raw in (
            b'{"owner":"rg_bravo",' + self.raw[1:],
            self.raw[:-1],
            self.raw.replace(b'"notes"', b'"extra":true,"notes"'),
            self.raw.replace(b'"text":"Release', b'"text":"Release' + b"x" * 1024),
            self.raw.replace(b'"checked"', b'[["checked"]]'),
            self.raw.replace(b'"checked"', b"null"),
            self.raw.replace(b'"checked"', b"NaN"),
            b"[" * 1100 + b"]" * 1100,
            b"[]",
        ):
            with self.subTest(raw=raw[:28]), self.assertRaises(ValueError):
                replay(raw, self.key, {self.key: hashlib.sha256(raw).hexdigest()})

    def test_reject_wrong_text_and_span_types(self):
        for key in ("text", "span"):
            doc = expected("rg_alpha")
            doc[key] = None
            raw = json.dumps(doc).encode()
            with self.assertRaises(TypeError):
                replay(raw, self.key, {self.key: hashlib.sha256(raw).hexdigest()})
