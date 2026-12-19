"""Replay the frozen PostgreSQL Python inventory against a private wheel directory."""

import hashlib
import json
import os
import unittest
from pathlib import Path
from unittest.mock import patch
from zipfile import ZipFile

from jsonschema import Draft7Validator
from referencing import Registry

from evaluation.dependencies import postgres_inventory as inventory


class WheelInventory(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.wheels = Path(os.environ["RG_WHEELS"])
        cls.bom = inventory.build(cls.wheels)

    def test_exact_replay(self):
        schema = json.loads((inventory.HISTORY / "bom-1.5.schema.json").read_bytes())
        validator = Draft7Validator(schema, registry=Registry())
        validator.validate(self.bom)
        self.assertFalse(
            validator.is_valid({**self.bom, "components": [{"type": "invalid"}]})
        )
        self.assertEqual(len(self.bom["components"]), 60)
        self.assertEqual(len(self.bom["dependencies"]), 61)
        edges = {d["ref"]: d["dependsOn"] for d in self.bom["dependencies"]}
        self.assertIn("cryptography", edges["pyjwt"])
        self.assertEqual(
            set(edges["postgres-evaluation"]),
            {
                "mcp",
                "langgraph",
                "langgraph-checkpoint-postgres",
                "psycopg",
                "fastapi",
                "pydantic",
            },
        )
        execution = inventory.HISTORY.parents[1]
        original = (execution / "postgres-inventory-32/python.cdx.json").read_bytes()
        self.assertEqual(
            hashlib.sha256(original.replace(b"\r\n", b"\n")).hexdigest(),
            "70950d5f580ce6e2f77db318e5622df93378a2d17ceb206f9067914e644662ae",
        )
        corrected = json.loads(original)
        for c in corrected["components"]:
            c["properties"] = [
                p for p in c["properties"] if not p["name"].endswith("/")
            ]
        self.assertEqual(self.bom, corrected)
        self.assertEqual(
            self.bom, json.loads((execution / "native-33/python.cdx.json").read_bytes())
        )

    def test_changed_wheel_rejected_before_inspection(self):
        with (
            patch.object(Path, "read_bytes", return_value=b"changed"),
            self.assertRaisesRegex(ValueError, "digest"),
        ):
            inventory.inspect(self.wheels, "annotated-doc", "0.0.7", "0" * 64, "x.whl")

    def test_metadata_conflicts(self):
        valid = {"Name": "example", "Version": "1", "Requires-Python": ">=3.10"}
        for key, value in [
            ("Name", "other"),
            ("Version", "2"),
            ("Requires-Python", ">=3.13"),
        ]:
            with self.assertRaisesRegex(ValueError, "metadata"):
                inventory.check_metadata({**valid, key: value}, "example", "1")

    def test_member_inventory(self):
        for kind, files, wheels in [
            ("notice", 74, 60),
            ("elf", 14, 12),
            ("sbom", 7, 6),
        ]:
            counts = [
                sum(p["name"].startswith(f"raggard:{kind}:") for p in c["properties"])
                for c in self.bom["components"]
            ]
            self.assertEqual((sum(counts), sum(map(bool, counts))), (files, wheels))

    def test_historical_edges(self):
        old = json.loads(
            (inventory.HISTORY / "python-evaluation.cdx.json").read_bytes()
        )
        names = {c["bom-ref"]: c["name"] for c in old["components"]}
        previous = {
            names[d["ref"]]: sorted(names[ref] for ref in d["dependsOn"])
            for d in old["dependencies"]
            if d["ref"] in names
        }
        for row in self.bom["dependencies"]:
            if row["ref"] != inventory.ROOT:
                self.assertEqual(row["dependsOn"], previous[row["ref"]])

    def test_embedded_inventory_gaps(self):
        rows = []
        for component in self.bom["components"]:
            props = {p["name"]: p["value"] for p in component["properties"]}
            with ZipFile(self.wheels / props["raggard:wheel"]) as wheel:
                for key in props:
                    if key.startswith("raggard:sbom:"):
                        payload = wheel.read(key.removeprefix("raggard:sbom:"))
                        rows.extend(json.loads(payload)["components"])
        self.assertEqual(len(rows), 242)
        self.assertEqual(
            [(row["name"], row["version"]) for row in rows if not row.get("licenses")],
            [("openssl", "4.1.1")],
        )
        self.assertCountEqual(
            [row["name"] for row in rows if not row.get("hashes")],
            [
                "cryptography-cffi",
                "cryptography-crypto",
                "cryptography-keepalive",
                "cryptography-key-parsing",
                "cryptography-openssl",
                "cryptography-x509",
                "cryptography-x509-verification",
            ],
        )

    def test_inconsistent_lock(self):
        original = inventory.LOCK.read_text("utf8")
        for text in [
            original + original,
            original.replace("annotated-doc==0.0.7", "annotated-doc==9"),
        ]:
            with patch.object(inventory, "LOCK") as lock:
                lock.read_text.return_value = text
                with self.assertRaisesRegex(ValueError, "binding"):
                    inventory.build(self.wheels)

    def test_unreachable_or_incompatible(self):
        for roots in [["mcp==1"], ["mcp==2.3.0"], ["absent==1"]]:
            with self.assertRaises(ValueError):
                inventory.resolve(roots, {"mcp": ("2.3.0", []), "other": ("1", [])})
