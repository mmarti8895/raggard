"""Offline replacement replay from two historical records plus synthetic writes."""

import json
import unittest
from dataclasses import replace
from hashlib import sha256
from pathlib import Path
from types import SimpleNamespace

from evaluation.dependencies.postgres_controls.portability_cases import (
    _export,
    import_record,
    read_record,
)
from evaluation.dependencies.recovery.multi import Balance, Receipt, Scope, reconcile

ORIGINAL = (
    Path(__file__).resolve().parents[3]
    / "docs/phase0/execution/postgres-portability-45/observations.json"
)
ALPHA = ("rg_alpha", "handoff", "010")
BRAVO = ("rg_bravo", "handoff", "010")
READS = [
    ("left", "read", {"fence": 1, "units": 5}),
    ("right", "read", {"fence": 2, "units": 4}),
]


def export(record, reads):
    owner, namespace, checkpoint = record["scope"]
    return _export(
        SimpleNamespace(
            config={
                "configurable": {
                    "thread_id": owner,
                    "checkpoint_ns": namespace,
                    "checkpoint_id": checkpoint,
                }
            },
            checkpoint={
                "id": record["id"],
                "channel_versions": record["versions"],
                "channel_values": record["state"],
            },
            pending_writes=[*record["writes"], *reads],
        )
    )


class ConcurrentReads(unittest.TestCase):
    def setUp(self):
        self.records: dict[Scope, bytes] = {}
        self.grants: dict[Scope, str] = {}
        self.original = {}
        for item in json.loads(ORIGINAL.read_bytes())["records"]:
            record = item["record"]
            owner, namespace, checkpoint = record["scope"]
            key = owner, namespace, checkpoint
            self.original[key] = record
            self.assertEqual(sha256(export(record, [])).hexdigest(), item["sha256"])
            raw = export(record, READS)
            self.assertEqual(len(raw), 382)
            self.grants[key] = sha256(raw).hexdigest()
            for _ in range(2):
                import_record(self.records, key, raw, self.grants)
        pin = self.grants[ALPHA]
        self.left = Receipt(pin, "left", 1, 3)
        self.right = Receipt(pin, "right", 2, 1)

    def test_checkpoint_round_trip_and_hold(self):
        self.assertEqual(len(self.records), 2)
        for key, spent in ((ALPHA, 21), (BRAVO, 42)):
            recovered = read_record(self.records, key, self.grants)
            self.assertEqual(recovered["writes"][1:], [list(row) for row in READS])
            recovered["writes"] = recovered["writes"][:1]
            self.assertEqual(recovered, self.original[key])
            self.assertEqual(
                reconcile(self.records, key, self.grants, ()),
                Balance(spent, 16, 100 - spent - 16, ("left", "right")),
            )

    def test_partial_settlement_retains_each_unproven_reservation(self):
        self.assertEqual(
            self.replay(self.left, self.left), Balance(24, 11, 65, ("right",))
        )
        self.assertEqual(self.replay(self.right), Balance(22, 12, 66, ("left",)))

    def replay(self, *receipts):
        return reconcile(self.records, ALPHA, self.grants, receipts)

    def test_join_is_order_independent_and_exact_retries_have_no_effect(self):
        for pair in ((self.left, self.right), (self.right, self.left)):
            self.assertEqual(self.replay(*pair, *pair), Balance(25, 7, 68, ()))

    def test_reordered_writes_require_matching_new_receipts(self):
        raw = export(self.original[ALPHA], reversed(READS))
        self.records[ALPHA] = raw
        pin = sha256(raw).hexdigest()
        self.grants[ALPHA] = pin
        with self.assertRaises(ValueError):
            self.replay(self.left)
        receipts = [replace(receipt, digest=pin) for receipt in (self.left, self.right)]
        self.assertEqual(self.replay(*receipts), Balance(25, 7, 68, ()))

    def test_invalid_or_conflicting_receipt_aborts_replay(self):
        original = self.records.copy()
        for change in (
            {"digest": self.grants[BRAVO]},
            {"dispatch": "missing"},
            {"dispatch": ["left"]},
            {"fence": 2},
            {"fence": True},
            {"used": -1},
            {"used": 6},
            {"used": False},
        ):
            with self.subTest(change=change), self.assertRaises(ValueError):
                self.replay(self.right, replace(self.left, **change))
        with self.assertRaises(ValueError):
            self.replay(self.left, self.right, replace(self.left, used=2))
        self.assertEqual(self.records, original)

    def test_changed_same_id_and_withdrawn_grant_block_replay(self):
        original = self.records[ALPHA]
        self.records[ALPHA] = export(self.original[ALPHA], READS[:1])
        with self.assertRaises(PermissionError):
            self.replay(self.left)
        self.records[ALPHA] = original
        del self.grants[ALPHA]
        with self.assertRaises(PermissionError):
            self.replay(self.left, self.right)

    def test_duplicate_json_keys_do_not_hide_pending_data(self):
        raw = self.records[ALPHA].replace(b'"writes":', b'"writes":[],"writes":')
        with self.assertRaises(ValueError):
            reconcile({ALPHA: raw}, ALPHA, {ALPHA: sha256(raw).hexdigest()}, ())

    def test_unsupported_mapping_fails_even_with_a_current_grant(self):
        record = self.original[ALPHA]
        for reads in (
            READS[:1],
            [READS[0]] * 2,
            [*READS, READS[0]],
            [READS[0], ("right", "unknown", {"fence": 2, "units": 4})],
            [READS[0], ("right", "read", {"units": 4})],
            [READS[0], ("right", "read", {"fence": False, "units": 4})],
            [READS[0], ("right", "read", {"fence": 2, "units": 0})],
            [READS[0], ("right", "read", {"fence": 2, "units": 70})],
            [READS[0], None],
        ):
            raw = export(record, reads)
            pin = sha256(raw).hexdigest()
            with self.assertRaises(ValueError):
                reconcile({ALPHA: raw}, ALPHA, {ALPHA: pin}, ())
        record["state"]["evidence"]["revision"] = "v4"
        raw = export(record, READS)
        with self.assertRaises(ValueError):
            reconcile({ALPHA: raw}, ALPHA, {ALPHA: sha256(raw).hexdigest()}, ())
