"""Exercise the synthetic transfer without importing the selected framework."""

import hashlib
import json
import unittest
from pathlib import Path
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


class InputReceipt(unittest.TestCase):
    def test_failed_qualification_inputs(self):
        root = Path(__file__).resolve().parents[3]
        run = root / "docs/phase0/execution"
        receipt = json.loads(
            (run / "postgres-portability-44/preflight.json").read_bytes()
        )
        self.assertEqual(receipt["status"], "blocked_before_setup")
        host = run / "native-33/host"
        original = json.loads((host / "inventory.json").read_bytes())["host_elf"]
        staged = json.loads((host / "replacements.json").read_bytes())[
            "security_replacements"
        ]
        expected = {p: v["sha256"] for p, v in original.items()}
        replacements = {
            v["path"].removeprefix("."): v["sha256"]
            for a in staged
            for v in a["matches"].values()
        }
        observed = receipt["observed_host"]
        self.assertEqual(set(observed), set(original))
        self.assertEqual(len(observed), 49)
        changed = {p: h for p, h in observed.items() if expected[p] != h}
        self.assertEqual(len(changed), 26)
        self.assertEqual(changed, replacements)
        self.assertEqual(receipt["archives_verified"], len(staged))
        manifest = json.loads(
            (root / "eval/manifests/postgresql-wsl.json").read_bytes()
        )
        self.assertEqual(receipt["lab_files_verified"], len(manifest["files"]))
        pin = manifest["files"][
            "evaluation/dependencies/postgres_controls/namespace.py"
        ]["replace"]["6aadb2fdb67d93edade833a074619e6be6b060d25ef47b0cebb6f0aa952bd410"]
        self.assertEqual(receipt["expected_python"], pin)
        self.assertEqual(
            receipt["observed_python"],
            "665275d9e92ca17f6d04903b20c235ff1071d121c0a920ce1e08b6f234c7091a",
        )
        self.assertNotEqual(receipt["observed_python"], pin)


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

    def test_absent_and_foreign_records_deny_the_same_way(self):
        import_record(self.records, self.key, self.raw, self.grants)
        for key in (self.key, ("rg_bravo", "handoff", "010")):
            with self.assertRaises(PermissionError):
                read_record(self.records, key, {})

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
            expected = sample(owner, (21, 42)[i])
            self.savers[i].put.assert_called_once_with(
                {"configurable": {"thread_id": owner, "checkpoint_ns": "handoff"}},
                {
                    "id": "010",
                    "channel_values": expected["state"],
                    "channel_versions": expected["versions"],
                },
                {},
                expected["versions"],
            )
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
