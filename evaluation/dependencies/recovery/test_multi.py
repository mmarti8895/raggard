"""Offline replacement replay from two historical records plus synthetic writes."""

import json
import unittest
from dataclasses import replace
from hashlib import sha256
from pathlib import Path
from types import SimpleNamespace

from evaluation.dependencies.postgres_controls.portability_cases import (
    _export,
    read_record,
)
from evaluation.dependencies.recovery.multi import (
    Balance,
    Receipt,
    Scope,
    import_and_reconcile,
    reconcile,
)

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
                import_and_reconcile(self.records, key, raw, self.grants, ())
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

    def test_failed_import_leaves_only_bravo_and_allows_corrected_retry(self):
        alpha = self.records[ALPHA]
        bravo = self.records[BRAVO]
        missing = export(self.original[ALPHA], READS[:1])
        excess = [READS[0], ("right", "read", {"fence": 2, "units": 70})]
        overbudget = export(self.original[ALPHA], excess)
        foreign = replace(self.left, digest=self.grants[BRAVO])
        for reason, raw, receipts in (
            ("foreign checkpoint", bravo, ()),
            ("missing read", missing, ()),
            ("over budget", overbudget, ()),
            ("foreign receipt", alpha, (foreign,)),
            ("conflicting usage", alpha, (self.left, replace(self.left, used=2))),
        ):
            with self.subTest(reason=reason):
                target = {BRAVO: bravo}
                grants = {**self.grants, ALPHA: sha256(raw).hexdigest()}
                with self.assertRaises(ValueError):
                    import_and_reconcile(target, ALPHA, raw, grants, receipts)
                self.assertEqual(target, {BRAVO: bravo})
                balance = import_and_reconcile(
                    target, ALPHA, alpha, self.grants, (self.left,)
                )
                self.assertEqual(balance, Balance(24, 11, 65, ("right",)))
                self.assertEqual(target, self.records)

    def test_conflicting_import_keeps_the_original_checkpoint(self):
        original = self.records.copy()
        raw = export(self.original[ALPHA], reversed(READS))
        grants = {ALPHA: sha256(raw).hexdigest()}
        with self.assertRaisesRegex(ValueError, "Conflicting checkpoint"):
            import_and_reconcile(self.records, ALPHA, raw, grants, ())
        self.assertEqual(self.records, original)

    def test_withdrawn_grant_blocks_import(self):
        bravo = self.records[BRAVO]
        target = {BRAVO: bravo}
        grants = {BRAVO: self.grants[BRAVO]}
        with self.assertRaises(PermissionError):
            import_and_reconcile(target, ALPHA, self.records[ALPHA], grants, ())
        self.assertEqual(target, {BRAVO: bravo})

    def test_invalid_dispatch_or_fence_blocks_import(self):
        for dispatch, fence in (
            ("r\0", 2),
            ("r\ud800", 2),
            ("right", 0),
            ("right", 2**31),
        ):
            with self.subTest(dispatch=dispatch, fence=fence):
                reads = [READS[0], (dispatch, "read", {"fence": fence, "units": 4})]
                raw = export(self.original[ALPHA], reads)
                grants = {ALPHA: sha256(raw).hexdigest()}
                target: dict[Scope, bytes] = {}
                with self.assertRaises(ValueError):
                    import_and_reconcile(target, ALPHA, raw, grants, ())
                self.assertEqual(target, {})

    def test_utf8_dispatch_and_largest_integer_fence_can_settle(self):
        fence = 2**31 - 1
        reads = [READS[0], ("右", "read", {"fence": fence, "units": 4})]
        raw = export(self.original[ALPHA], reads)
        pin = sha256(raw).hexdigest()
        receipt = Receipt(pin, "右", fence, 1)
        self.assertEqual(
            import_and_reconcile({}, ALPHA, raw, {ALPHA: pin}, (receipt,)),
            Balance(22, 12, 66, ("left",)),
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
