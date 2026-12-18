"""Check the checkpoint recovery oracle with synthetic adapter observations."""

import hashlib
import json
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import MagicMock, call

from evaluation.dependencies.postgres_controls.checkpoint_cases import checkpoint_cases


def observed(role, version):
    return SimpleNamespace(
        config={
            "configurable": {
                "thread_id": role,
                "checkpoint_ns": "scope",
                "checkpoint_id": version,
            }
        },
        checkpoint={
            "id": version,
            "channel_values": {"inline": role, "blob": [role, version]},
            "channel_versions": {"inline": version, "blob": version},
        },
        pending_writes=[("task", "pending", role + version)],
    )


class CheckpointReceipt(unittest.TestCase):
    def test_recovery_evidence(self):
        here = Path(__file__).resolve()
        root = here.parents[3] / "docs/phase0/execution"
        previous = json.loads((root / "postgres-wsl-29/namespace.json").read_bytes())
        raw = (
            (root / "postgres-checkpoint-39/observations.json")
            .read_bytes()
            .replace(b"\r\n", b"\n")
        )
        self.assertEqual(
            hashlib.sha256(raw).hexdigest(),
            "67f2e637bc8c4c5f3e665f68f48002dfbbb11260120a3f258dd0dfcd76bdec40",
        )
        report = json.loads(raw)
        fixture = (
            here.with_name("checkpoint_cases.py").read_bytes().replace(b"\r\n", b"\n")
        )
        self.assertEqual(report["fixture_sha256"], hashlib.sha256(fixture).hexdigest())
        self.assertEqual(report["client"], previous["client"])
        self.assertEqual(report["namespace"], previous["namespace"])
        self.assertEqual(report["shutdown"], previous["shutdown"])
        self.assertEqual(report["status"], "passed")
        self.assertEqual(report["dependency_acceptance"], "withheld")
        self.assertEqual(report["matrix_result"]["tests_run"], 128)
        self.assertTrue(report["matrix_result"]["successful"])
        cases = report["checkpoints"]
        self.assertEqual([c["role"] for c in cases], ["rg_alpha", "rg_bravo"])
        for case in cases:
            self.assertNotEqual(case["writer_pid"], case["reader_pid"])
            self.assertEqual(case["checkpoint_id"], "001")
            self.assertEqual(case["counts"], [1, 1, 1])
            self.assertEqual(case["foreign_counts"], [0, 0, 0])


class Checkpoints(unittest.TestCase):
    def setUp(self):
        self.roles = ["rg_alpha", "rg_bravo"]
        self.connect = MagicMock()
        self.factory = MagicMock()
        self.conns = [MagicMock() for _ in range(5)]
        self.connect.side_effect = self.conns
        self.savers = [MagicMock() for _ in range(5)]
        self.factory.side_effect = self.savers
        self.identities = []
        self.reads = []
        self.counts = []
        for i, role in enumerate(self.roles * 2, 1):
            identity = {"pid": i, "identity": role, "active": [True] * 3}
            self.identities.append(identity)
            counts = [{"total": n} for n in [1, 1, 1, 0, 0, 0]]
            self.counts.append(counts)
            conn = self.conns[i].__enter__.return_value
            conn.execute.return_value.fetchone.side_effect = [identity, *counts]
            reads = (
                [observed(role, "002")]
                if i <= 2
                else [observed(role, "001"), observed(role, "001"), None, None]
            )
            self.reads.append(reads)
            self.savers[i].get_tuple.side_effect = reads

    def run_case(self):
        return checkpoint_cases(self.connect, self.factory, dict)

    def test_reconnect(self):
        self.assertEqual(
            self.run_case(),
            [
                {
                    "role": role,
                    "writer_pid": i,
                    "reader_pid": i + 2,
                    "checkpoint_id": "001",
                    "counts": [1, 1, 1],
                    "foreign_counts": [0, 0, 0],
                }
                for i, role in enumerate(self.roles, 1)
            ],
        )
        self.assertEqual(
            self.connect.call_args_list,
            [call(None), *[call(r) for r in self.roles * 2]],
        )
        for writer in self.conns[1:3]:
            self.assertEqual(
                writer.__enter__.return_value.transaction.call_args_list,
                [call(force_rollback=False), call(force_rollback=True)],
            )

        for reader, role, other in zip(
            self.savers[3:], self.roles, reversed(self.roles)
        ):
            self.assertEqual(
                reader.get_tuple.call_args_list,
                [
                    call(
                        {"configurable": {"thread_id": role, "checkpoint_ns": "scope"}}
                    ),
                    call(observed(role, "001").config),
                    call(observed(role, "002").config),
                    call(observed(other, "001").config),
                ],
            )

    def test_foreign_write_visible(self):
        self.counts[2][5]["total"] = 1
        self.reject()

    def reject(self):
        with self.assertRaisesRegex(ValueError, "checkpoint recovery mismatch"):
            self.run_case()

    def test_missing_provisional_write(self):
        self.reads[0][0] = None
        self.reject()

    def test_foreign_checkpoint(self):
        self.reads[2][3] = observed("rg_bravo", "001")
        self.reject()

    def test_leftover_blob(self):
        self.counts[2][1]["total"] = 2
        self.reject()

    def test_missing_pending(self):
        self.reads[3][0].pending_writes = []
        self.reject()

    def test_inactive_policy(self):
        self.identities[1]["active"] = [True, True, False]
        self.reject()

    def test_wrong_owner(self):
        self.reads[2][1].config["configurable"]["thread_id"] = "rg_bravo"
        self.reject()

    def test_same_backend(self):
        self.identities[2]["pid"] = 1
        self.reject()

    def test_rollback_leaked(self):
        self.reads[3][2] = observed("rg_bravo", "002")
        self.reject()
