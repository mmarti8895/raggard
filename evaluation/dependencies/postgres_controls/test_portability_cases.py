"""Exercise the synthetic transfer without importing the selected framework."""

import hashlib
import json
import unittest
from types import SimpleNamespace
from unittest.mock import MagicMock, call

from evaluation.dependencies.postgres_controls.portability_cases import (
    import_record,
    portability_cases,
    read_record,
)


def sample(role, spent):
    return {
        "scope": [role, "handoff", "010"],
        "id": "010",
        "versions": {"budget": "7", "evidence": "3", "approval": "2"},
        "state": {
            "approval": "waiting",
            "budget": {"limit": 100, "spent": spent, "reserved": 7},
            "evidence": {"source": role + "-guide", "revision": "v3", "bytes": [8, 24]},
        },
        "writes": [["review", "pending", role + "-proposal"]],
    }


class TransferTests(unittest.TestCase):
    def setUp(self):
        self.records = {}
        self.doc = sample("rg_alpha", 21)
        self.key = tuple(self.doc["scope"])
        self.raw = json.dumps(self.doc).encode()
        self.grants = {self.key: hashlib.sha256(self.raw).hexdigest()}

    def test_repeat_import_and_read_recheck_authority(self):
        for _ in range(2):
            import_record(self.records, self.key, self.raw, self.grants)
        view = read_record(self.records, self.key, self.grants)
        self.assertEqual(view, self.doc)
        view["writes"].clear()
        self.assertEqual(read_record(self.records, self.key, self.grants), self.doc)
        self.grants.clear()
        with self.assertRaises(PermissionError):
            read_record(self.records, self.key, self.grants)
        with self.assertRaises(PermissionError):
            import_record(self.records, self.key, self.raw, self.grants)

    def test_conflicting_restore_never_overwrites(self):
        import_record(self.records, self.key, self.raw, self.grants)
        new = json.dumps(sample("rg_alpha", 0)).encode()
        self.grants[self.key] = hashlib.sha256(new).hexdigest()
        with self.assertRaises(ValueError):
            import_record(self.records, self.key, new, self.grants)
        self.assertEqual(self.records[self.key], self.raw)
        with self.assertRaises(PermissionError):
            read_record(self.records, self.key, self.grants)

    def test_checkpoint_id_must_agree_with_scope(self):
        new = json.dumps({**self.doc, "id": "009"}).encode()
        with self.assertRaises(ValueError):
            import_record(
                self.records, self.key, new, {self.key: hashlib.sha256(new).hexdigest()}
            )
        self.assertEqual(self.records, {})

    def test_hash_alone_cannot_move_or_relabel_a_record(self):
        for scope in (
            ["rg_bravo", "handoff", "010"],
            ["rg_alpha", "other", "010"],
            ["rg_alpha", "handoff", "009"],
        ):
            new = json.dumps({**self.doc, "scope": scope}).encode()
            with self.assertRaises(ValueError):
                import_record(
                    self.records,
                    self.key,
                    new,
                    {self.key: hashlib.sha256(new).hexdigest()},
                )
        self.assertEqual(self.records, {})


class AdapterTests(unittest.TestCase):
    def setUp(self):
        self.connect = MagicMock()
        self.savers = [MagicMock() for _ in range(4)]
        self.factory = MagicMock(side_effect=self.savers)
        self.results = []
        for saver, (owner, spent) in zip(
            self.savers[2:], [("rg_alpha", 21), ("rg_bravo", 42)]
        ):
            row = sample(owner, spent)
            result = SimpleNamespace(
                config={
                    "configurable": {
                        "thread_id": owner,
                        "checkpoint_ns": "handoff",
                        "checkpoint_id": "010",
                    }
                },
                checkpoint={
                    "id": "010",
                    "channel_versions": row["versions"],
                    "channel_values": row["state"],
                },
                pending_writes=[tuple(row["writes"][0])],
            )
            saver.get_tuple.side_effect = [result, None]
            self.results.append(result)

    def run_cases(self):
        return portability_cases(self.connect, self.factory, dict)

    def test_round_trip(self):
        receipt = self.run_cases()
        self.assertEqual(
            self.connect.call_args_list, [call("rg_alpha"), call("rg_bravo")] * 2
        )
        self.assertEqual([row["remaining"] for row in receipt], [72, 51])
        for i, owner in enumerate(("rg_alpha", "rg_bravo")):
            other = ("rg_bravo", "rg_alpha")[i]
            row = receipt[i]
            self.assertEqual(row["record"], sample(owner, (21, 42)[i]))
            raw = json.dumps(
                row["record"], sort_keys=True, separators=(",", ":")
            ).encode()
            self.assertEqual(row["sha256"], hashlib.sha256(raw).hexdigest())
            self.assertEqual(row["bytes"], len(raw))
            query = {
                "configurable": {
                    "thread_id": owner,
                    "checkpoint_ns": "handoff",
                    "checkpoint_id": "010",
                }
            }
            self.savers[i].put_writes.assert_called_once_with(
                query, [("pending", owner + "-proposal")], "review"
            )
            self.assertEqual(
                self.savers[i + 2].get_tuple.call_args_list,
                [
                    call(query),
                    call(
                        {"configurable": {**query["configurable"], "thread_id": other}}
                    ),
                ],
            )

    def test_corrupt_source_is_rejected(self):
        for field, value in (
            ("budget", {"limit": 100, "spent": False, "reserved": 7}),
            ("approval", "approved"),
            ("evidence", {"source": "other"}),
        ):
            self.setUp()
            self.results[0].checkpoint["channel_values"][field] = value
            with self.assertRaises(PermissionError):
                self.run_cases()

    def test_foreign_row_is_rejected(self):
        self.savers[2].get_tuple.side_effect = [self.results[0], self.results[1]]
        with self.assertRaises(ValueError):
            self.run_cases()

    def test_lost_pending_write_is_rejected(self):
        self.results[1].pending_writes = []
        with self.assertRaises(PermissionError):
            self.run_cases()
