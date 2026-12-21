"""Independent expected ledger, join and isolation checks for the live drill."""

import json
import unittest
from hashlib import sha256
from pathlib import Path

from evaluation.dependencies.recovery.test_ledger import ROOT, evidence, procedure

LAB = ROOT / "recovery-multi"


class JoinDrill(unittest.TestCase):
    def setUp(self):
        self.live = json.loads((LAB / "joins.json").read_bytes())
        self.records = evidence("postgres-portability-45")["records"]

    def test_reservations_survive_crash_and_settle_once(self):
        self.assertEqual(self.live["rollback"], [[24, 11, 65], [42, 16, 42]])
        self.assertEqual(self.live["initial"], [[21, 16, 63], [42, 16, 42]])
        self.assertEqual(self.live["final"], [[25, 7, 68], [42, 16, 42]])
        self.assertEqual(
            self.live["slots"],
            [
                ["rg_alpha", "left", 5, 1, 3, 1],
                ["rg_alpha", "right", 4, 1, 1, 2],
                ["rg_bravo", "left", 5, 1, None, None],
                ["rg_bravo", "right", 4, 1, None, None],
            ],
        )
        self.assertEqual(
            self.live["jobs"],
            [["rg_alpha", "complete", 2], ["rg_bravo", "cancelled", 2]],
        )
        self.assertEqual(self.live["receipts"], [1, 2])
        self.assertEqual(
            self.live["journal"],
            [
                ["rg_alpha", "decision", 1],
                ["rg_alpha", "publication", 7],
                ["rg_bravo", "decision", 1],
            ],
        )

    def test_serialized_competitors(self):
        self.assertEqual(
            self.live["source_locks"],
            ["checkpoint_blobs", "checkpoint_writes", "checkpoints"],
        )
        self.assertEqual(
            [entry[:4] for entry in self.live["races"]],
            [
                ["cap", 1, 0, 0],
                ["writer_first", 1, 0, 0],
                ["join_first", 1, 1, 0],
                ["rollback", 1, 1, 0],
                ["commit", 1, 0, 1],
                ["withdraw", None, "blocked", 1],
            ],
        )
        for _, _, _, _, holder, peer, blockers in self.live["races"]:
            self.assertNotEqual(holder, peer)
            self.assertEqual(blockers, [holder])

    def test_marker_preserves_source_isolation_without_disclosing_metadata(self):
        self.assertEqual(self.live["source_inserts_denied"], 7)
        self.assertEqual(
            self.live["visibility"],
            [
                ["initial", "rg_alpha", 1, 0, 6, 1],
                ["initial", "rg_bravo", 1, 0, 6, 1],
                ["withdrawn", "rg_alpha", 1, 0, 6, 0],
                ["restored", "rg_alpha", 1, 0, 6, 0],
                ["cancelled", "rg_bravo", 1, 0, 6, 1],
                ["expired", "rg_bravo", 1, 0, 6, 0],
                ["superseded", "rg_bravo", 1, 0, 6, 0],
            ],
        )
        self.assertEqual(
            self.live["reviewer_denied"],
            [
                "migrated",
                "current_owner",
                "access_state",
                "saved",
                "read_slot",
                "grant_history",
                "join_balance",
                "apply_read",
                "track_grant",
                "guard_join",
            ],
        )

    def test_refused_transitions(self):
        self.assertEqual(
            self.live["revision_change"],
            {
                "owner": "rg_bravo",
                "digest": self.records[1]["sha256"],
                "revision": 2,
                "approval": None,
                "owner_rows": 0,
                "settled": 0,
                "recorded": 0,
                "grants": [[1, True], [2, True]],
            },
        )
        self.assertEqual(
            self.live["denials"],
            [
                "UPDATE access_state SET active=false,revision=2",
                "UPDATE access_state SET revision=2",
                "UPDATE fixture_clock SET tick=20",
                "UPDATE job SET state='cancelled'",
                "UPDATE checkpoint_writes SET task_path='changed'",
                "UPDATE read_slot SET evidence='{}' WHERE branch='right' AND used IS NOT NULL",
            ],
        )
        self.assertEqual(
            self.live["faults"],
            [
                "Single dispatch disabled",
                "Incomplete or unauthorized join",
                "Grant revision must advance",
                "Publication failed",
            ],
        )

    def test_restored_sources_and_newer_withdrawal(self):
        alpha = self.records[0]
        self.assertEqual(self.live["publication"], [["rg_alpha", alpha["sha256"], 2]])
        self.assertEqual(
            self.live["evidence"], [alpha["record"]["state"]["evidence"]] * 2
        )
        self.assertEqual(
            self.live["versions"], [["langgraph/1.2.25", "lightweight/1"]] * 2
        )
        self.assertEqual(self.live["sources"], [r["sha256"] for r in self.records])
        self.assertEqual(
            self.live["history"],
            [["rg_alpha", 1, True], ["rg_bravo", 1, True], ["rg_alpha", 2, False]],
        )
        self.assertEqual(self.live["restored_reads"], [[], ["rg_bravo"]])
        self.assertEqual(
            self.live["quarantined"], ["rg_alpha", "rg_bravo", "rg_review"]
        )
        self.assertEqual(self.live["restored_bytes"], self.live["backup_bytes"])
        self.assertGreater(self.live["backup_bytes"], 0)

    def test_inputs_shutdown_and_code_identity(self):
        baseline = evidence("recovery")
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
            "durability",
            "changes",
            "abandoned",
            "recovery_sql",
        ):
            self.assertEqual(self.live[key], baseline[key], key)
        self.assertEqual(
            self.live["stop_modes"],
            ["fast", "immediate", "fast", "fast", "fast", "fast"],
        )
        self.assertEqual(len(set(self.live["pids"])), 6)
        self.assertEqual(self.live["cleanup"], [True] * 6)
        recipe = (LAB / "JOIN-LAB.md").read_text(encoding="utf8")
        parent = procedure("recovery")
        self.assertIn(sha256(parent.encode()).hexdigest(), recipe)
        sql = Path(__file__).with_name("joins.sql").read_text(encoding="utf8")
        self.assertIn(sha256(sql.encode()).hexdigest(), recipe)
        self.assertEqual(self.live["join_sql"], sha256(sql.encode()).hexdigest())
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
        graph = (
            procedure("postgres-cutover-56")
            .split("$body = @'\n", 1)[1]
            .split('with server("fast",run.root/"switch.log")', 1)[0]
        )
        before = parent.split("$cases = @'\n", 1)[1].split(
            '        result["receipts"]=[]', 1
        )[0]
        guard = f'        assert result["recovery_sql"]=="{baseline["recovery_sql"]}"'
        self.assertIn(guard, recipe)
        apply_sql = "        db.execute(script)"
        before = before.replace(apply_sql, guard + "\n" + apply_sql)
        scenario = recipe.split("$scenario = @'\n", 1)[1].split("\n'@", 1)[0]
        child = (
            identity
            + startup
            + graph
            + before
            + scenario
            + "\nprint(json.dumps(result))\n"
        )
        self.assertEqual(self.live["child_sha256"], sha256(child.encode()).hexdigest())
