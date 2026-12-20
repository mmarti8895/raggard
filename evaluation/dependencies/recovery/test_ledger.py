"""Replay checks against the actual isolated PostgreSQL handoff."""

import json
import unittest
from hashlib import sha256
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3] / "docs/phase0/execution"


def procedure(name: str) -> str:
    return (ROOT / name / "REPRODUCE.md").read_text(encoding="utf8")


def evidence(name: str) -> dict:
    return json.loads((ROOT / name / "observations.json").read_bytes())


class HandoffTests(unittest.TestCase):
    def setUp(self):
        self.live = evidence("recovery")

    def test_full_thread_and_access_checks(self):
        self.assertEqual(self.live["abandoned"], [0, 0])
        self.assertEqual(
            self.live["changes"],
            ["checkpoint_writes", "checkpoints", "checkpoint_blobs"],
        )
        self.assertEqual(
            self.live["denials"], ["active=false", "revision=2", "tick=20"]
        )
        self.assertEqual(
            self.live["versions"], [["langgraph/1.2.25", "lightweight/1"]] * 2
        )
        self.assertEqual(self.live["receipts"], [1, 2])

    def test_only_proven_usage_settles(self):
        original = evidence("postgres-portability-45")["records"][0]
        self.assertEqual(self.live["charges"], ["rg_alpha", "rg_bravo"])
        self.assertEqual(self.live["rollback"], [[21, 12, 67], [42, 12, 46]])
        self.assertEqual(self.live["final"], [[24, 7, 69], [42, 12, 46]])
        self.assertEqual(
            self.live["jobs"], [["rg_alpha", "complete", 2], ["rg_bravo", "running", 1]]
        )
        self.assertEqual(
            self.live["counts"],
            {
                "saved": 2,
                "migrated": 2,
                "decision": 2,
                "review_receipt": 2,
                "job": 2,
                "dispatch": 2,
                "outcomes": 1,
                "publication": 1,
                "journal": 3,
            },
        )
        self.assertEqual(
            self.live["publication"],
            [
                [
                    "rg_alpha",
                    original["sha256"],
                    original["record"]["state"]["evidence"],
                    2,
                ]
            ],
        )

    def test_three_lifetimes_and_preserved_inputs(self):
        baseline = evidence("postgres-cutover-56")
        for key in (
            "client",
            "preflights",
            "namespace",
            "server",
            "extra",
            "members",
            "sql_sha256",
            "handoff_sha256",
            "interrupts",
        ):
            self.assertEqual(self.live[key], baseline[key])
        self.assertEqual(self.live["durability"], ["on"] * 3)
        self.assertEqual(self.live["stop_modes"], ["fast", "immediate", "fast"])
        self.assertEqual(len(set(self.live["pids"])), 3)
        self.assertEqual(len(self.live["cleanup"]), 3)
        for clean in self.live["cleanup"]:
            self.assertIs(clean, True)

    def test_replay_binds_executed_code(self):
        sql = Path(__file__).with_name("recover.sql").read_text(encoding="utf8")
        self.assertEqual(sha256(sql.encode()).hexdigest(), self.live["recovery_sql"])
        base = procedure("postgres-cutover-56")
        trial = procedure("recovery")
        self.assertIn(sha256(base.encode()).hexdigest(), trial)
        identity = (
            procedure("postgres-portability-45")
            .split('identity="""', 1)[1]
            .split('"""', 1)[0]
        )
        startup = (
            procedure("postgres-recovery-50")
            .split("child=identity+r'''", 1)[1]
            .split('with server("immediate"', 1)[0]
        )
        first = base.split("$body = @'\n", 1)[1].split(
            'with server("fast",run.root/"switch.log")', 1
        )[0]
        cases = trial.split("$cases = @'\n", 1)[1].split("\n'@", 1)[0]
        child = identity + startup + first + cases + "\nprint(json.dumps(result))\n"
        self.assertEqual(sha256(child.encode()).hexdigest(), self.live["child_sha256"])
