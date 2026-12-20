"""Bind the live checkpoint selection to the active PostgreSQL wheel graph."""

import hashlib
import json
import unittest
from pathlib import Path

from evaluation.dependencies import verified_profile


def check_selection(bom, selection, client):
    edges = {row["ref"]: row["dependsOn"] for row in bom["dependencies"]}
    components = {row["bom-ref"]: row for row in bom["components"]}
    pending = {"langgraph-checkpoint-postgres"}
    wheels = {}
    while pending:
        ref = pending.pop()
        item = components[ref]
        properties = {p["name"]: p["value"] for p in item["properties"]}
        wheels[ref] = (
            item["version"],
            properties["raggard:wheel"],
            item["hashes"][0]["content"],
        )
        pending.update(set(edges[ref]) - wheels.keys())

    recorded = {
        row["name"]: (row["version"], row["filename"], row["sha256"])
        for row in selection
    }
    if len(recorded) != len(selection) or recorded != wheels:
        raise ValueError("wheel selection differs from the active dependency graph")
    adapters = (
        "langgraph-checkpoint-postgres",
        "langgraph-checkpoint",
        "psycopg",
        "psycopg-pool",
    )
    if client != {name: wheels[name][0] for name in adapters}:
        raise ValueError("live client versions differ from the wheel selection")
    return len(wheels)


class CheckpointProfile(unittest.TestCase):
    def setUp(self):
        root = Path(__file__).resolve().parents[3] / "docs/phase0/execution"
        inventory = verified_profile.INVENTORY.read_bytes()
        verified_profile.verified(
            (verified_profile.HERE / "postgres.in").read_text("utf-8"),
            (verified_profile.HERE / "postgres.lock").read_text("utf-8"),
            inventory,
        )
        self.bom = json.loads(inventory)
        receipt = json.loads(
            (root / "postgres-checkpoint-39/observations.json").read_bytes()
        )
        raw = (
            (root / "postgres-namespace-11/closure.json")
            .read_bytes()
            .replace(b"\r\n", b"\n")
        )
        self.assertEqual(
            hashlib.sha256(raw).hexdigest(), receipt["namespace"]["selection_sha256"]
        )
        self.selection = json.loads(raw)
        self.assertEqual(len(self.selection), receipt["namespace"]["wheel_count"])
        self.client = receipt["client"]["packages"]

    def test_current_profile_covers_exact_checkpoint_wheels(self):
        self.assertEqual(check_selection(self.bom, self.selection, self.client), 38)

    def test_reject_modified_wheel(self):
        for field in ("name", "filename", "version", "sha256"):
            with (
                self.subTest(field=field),
                self.assertRaisesRegex(ValueError, "wheel selection"),
            ):
                changed = dict(self.selection[0])
                changed[field] += "x"
                check_selection(self.bom, [changed, *self.selection[1:]], self.client)

    def test_reject_subset_and_duplicates(self):
        for rows in (self.selection[:-1], [*self.selection, self.selection[0]]):
            with self.assertRaisesRegex(ValueError, "wheel selection"):
                check_selection(self.bom, rows, self.client)

    def test_reject_unrelated_client(self):
        self.client["psycopg"] = "0"
        with self.assertRaisesRegex(ValueError, "live client"):
            check_selection(self.bom, self.selection, self.client)
