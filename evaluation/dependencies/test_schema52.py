"""Replay the schema comparison against the independent Document-47 reader."""

import hashlib
import json
import unittest
from pathlib import Path

from evaluation.dependencies.document_portability import replay

BASE = Path(__file__).resolve().parents[2] / "docs/phase0/execution"


class SchemaComparison(unittest.TestCase):
    def setUp(self):
        self.observed = json.loads((BASE / "schema-52/observations.json").read_bytes())
        raw = (BASE / "document-portability-47/observations.json").read_text(
            encoding="utf8"
        )
        self.assertEqual(
            hashlib.sha256(raw.encode()).hexdigest(), self.observed["input_sha256"]
        )
        self.records = json.loads(raw)["records"]

    def test_profile_and_child_pins(self):
        procedure = (BASE / "schema-52/REPRODUCE.md").read_text(encoding="utf8")
        prior = (BASE / "postgres-portability-45/REPRODUCE.md").read_text(
            encoding="utf8"
        )
        reader = (
            Path(__file__)
            .with_name("document_portability.py")
            .read_text(encoding="utf8")
        )
        self.assertIn(
            f"if ($pin -ne '{hashlib.sha256(prior.encode()).hexdigest()}')", procedure
        )
        self.assertIn(
            f"assert hashlib.sha256(module).hexdigest()=='{hashlib.sha256(reader.encode()).hexdigest()}'",
            procedure,
        )
        self.assertIn(
            f"document-portability-47/observations.json','{self.observed['input_sha256']}')",
            procedure,
        )
        identity = prior.split('identity="""', 1)[1].split('"""', 1)[0]
        body = procedure.split("child=identity+module.decode()+r'''", 1)[1].split(
            "'''", 1
        )[0]
        self.assertEqual(
            hashlib.sha256((identity + reader + body).encode()).hexdigest(),
            self.observed["child_sha256"],
        )

    def test_selected_runtime_and_closed_schema(self):
        pins = json.loads((BASE / "postgres-namespace-11/closure.json").read_bytes())
        self.assertEqual(
            self.observed["versions"],
            {
                p["name"]: p["version"]
                for p in pins
                if p["name"] in ("pydantic", "pydantic-core")
            },
        )
        schema = self.observed["schema"]
        self.assertEqual(schema["properties"]["notes"], {"$ref": "#/$defs/Notes"})
        self.assertEqual(set(schema["$defs"]), {"Notes"})
        self.assertEqual(json.dumps(schema).count('"$ref"'), 1)
        self.assertNotIn("://", json.dumps(schema))
        for model, fields in (
            (schema, {"owner", "source", "revision", "notes", "text", "span"}),
            (schema["$defs"]["Notes"], {"a/b~c"}),
        ):
            self.assertIs(model["additionalProperties"], False)
            self.assertEqual(set(model["required"]), fields)
            self.assertEqual(set(model["properties"]), fields)
        span = schema["properties"]["span"]
        self.assertEqual(
            (span["minItems"], span["maxItems"], span["items"]["type"]),
            (2, 2, "integer"),
        )

    def test_preserve_grants_and_evidence(self):
        self.assertEqual(len(self.observed["cases"]), 2)
        for owner, original, row in zip(
            ("rg_alpha", "rg_bravo"), self.records, self.observed["cases"], strict=True
        ):
            self.assertEqual(row["roundtrip"], original)
            raw = bytes.fromhex(original)
            key = (owner, owner + "-guide", "v3")
            grants = {key: hashlib.sha256(raw).hexdigest()}
            self.assertEqual(replay(raw, key, grants), row["excerpt"])
            self.assertEqual(row["excerpt"], "Caf\u00e9 opens now.")
            with self.assertRaises(PermissionError):
                replay(raw, key, {})

    def test_rejected_documents(self):
        self.assertEqual(len(self.observed["cases"]), 2)
        for row in self.observed["cases"]:
            self.assertEqual(
                set(row["rejections"]),
                {
                    "duplicate",
                    "nested_duplicate",
                    "unknown",
                    "alias",
                    "coercion",
                    "bool",
                    "depth",
                    "remote",
                    "size",
                    "ordering",
                    "span_length",
                    "wrong_scope",
                    "revoked",
                },
            )
            for name, result in row["rejections"].items():
                with self.subTest(name=name):
                    self.assertEqual(result, ["rejected", "rejected"])
