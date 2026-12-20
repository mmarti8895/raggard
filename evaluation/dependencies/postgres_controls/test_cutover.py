"""Review the synthetic graph cutover without starting a database."""

import hashlib
import json
import unittest
from pathlib import Path

from evaluation.dependencies import test_migration_routes

HISTORY = Path(__file__).resolve().parents[3] / "docs/phase0/execution"
TARGET = HISTORY / "postgres-cutover-56"


class CutoverTests(unittest.TestCase):
    def setUp(self):
        self.result = json.loads((TARGET / "observations.json").read_bytes())
        self.origin = json.loads(
            (HISTORY / "postgres-portability-45/observations.json").read_bytes()
        )
        self.procedure = (TARGET / "REPRODUCE.md").read_text(encoding="utf8")

    def test_one_active_reader_per_scope(self):
        self.assertEqual(
            self.result["visibility"],
            [["rg_alpha", False, True], ["rg_bravo", True, False]],
        )
        self.assertEqual(self.result["foreign_reads"], [0, 0])
        self.assertEqual(self.result["interrupts"], ["rg_alpha", "rg_bravo"])
        self.assertEqual(self.result["charges"], ["rg_alpha", "rg_bravo"])
        self.assertEqual(self.result["fallback"], ["rg_bravo", 51, "denied"])
        self.assertEqual(self.result["counts"], [1, 1, 1, 1, 2])

    def test_exact_checkpoint_and_budget_after_switch(self):
        digests = [row["sha256"] for row in self.origin["records"]]
        self.assertEqual(self.result["exports"], digests)
        self.assertEqual(self.result["target"], ["rg_alpha", digests[0], 24, 7, 69])
        self.assertEqual(self.result["publication"], ["rg_alpha", 1, digests[0]])
        for receipt_id in self.result["review"]:
            self.assertIs(type(receipt_id), int)
        self.assertEqual(self.result["review"], [1, 1])
        self.assertEqual(self.result["settlement"], [1, 1, 1])

    def test_graph_wheels_extend_the_original_profile(self):
        routes = test_migration_routes.MigrationRoutes()
        routes.setUp()
        extra = routes.closure("langgraph") - routes.closure(
            "langgraph-checkpoint-postgres"
        )
        self.assertEqual(extra, {"langgraph", "langgraph-sdk", "langgraph-prebuilt"})
        self.assertEqual(
            self.result["extra"],
            {name: routes.history[name]["wheel_sha256"] for name in extra},
        )
        self.assertEqual(self.result["members"], 149)
        self.assertEqual(self.result["namespace"], self.origin["namespace"])
        self.assertEqual(self.result["client"], self.origin["client"])

    def test_restart_and_procedure_identity(self):
        prior = json.loads(
            (HISTORY / "postgres-handoff-55/observations.json").read_bytes()
        )
        for key in ("server", "preflights", "sql_sha256", "handoff_sha256"):
            self.assertEqual(self.result[key], prior[key])
        self.assertEqual(self.result["cleanup"], [True, True])
        self.assertEqual(self.result["stop_modes"], ["fast", "fast"])
        first, second = self.result["pids"]
        self.assertNotEqual(first, second)
        self.assertGreater(min(first, second), 1)
        for path in (
            "postgres-portability-45/REPRODUCE.md",
            "postgres-recovery-50/REPRODUCE.md",
            "workflow-54/wheels.json",
        ):
            data = (HISTORY / path).read_text(encoding="utf8")
            self.assertIn(hashlib.sha256(data.encode()).hexdigest(), self.procedure)
        self.assertIn(prior["handoff_sha256"], self.procedure)
        base = (HISTORY / "postgres-recovery-50/REPRODUCE.md").read_text(
            encoding="utf8"
        )
        setup = (HISTORY / "postgres-portability-45/REPRODUCE.md").read_text(
            encoding="utf8"
        )
        identity = setup.split('identity="""', 1)[1].split('"""', 1)[0]
        shared = base.split("child=identity+r'''", 1)[1].split(
            'with server("immediate"', 1
        )[0]
        body = self.procedure.split("$body = @'\n", 1)[1].split("\n'@", 1)[0]
        child = identity + shared + body + "\nprint(json.dumps(result))\n"
        self.assertEqual(
            hashlib.sha256(child.encode()).hexdigest(), self.result["child_sha256"]
        )
