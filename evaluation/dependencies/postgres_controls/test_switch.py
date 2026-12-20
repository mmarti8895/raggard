"""Check both observed lock orders at the graph handoff."""

import hashlib
import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3] / "docs/phase0/execution"
CURRENT = ROOT / "postgres-switch-57"
BASE = ROOT / "postgres-cutover-56"


class SwitchTests(unittest.TestCase):
    def setUp(self):
        self.run_data = json.loads((CURRENT / "observations.json").read_bytes())

    def test_commit_fences_the_waiting_worker(self):
        self.assertEqual(self.run_data["alpha"], ["transferred", "source-hidden"])
        (activation,) = self.run_data["activation"]
        owner, current = activation
        self.assertEqual(owner, "rg_alpha")
        self.assertIs(current, True)
        self.assertEqual(self.run_data["waiting"], ["rg_alpha", "rg_bravo"])

    def test_worker_commit_invalidates_stale_transfer(self):
        self.assertEqual(self.run_data["bravo"], ["denied", "checkpoint-changed"])
        self.assertEqual(self.run_data["readers"], [[0, 1], [1, 0]])
        self.assertEqual(self.run_data["retained"], ["denied", 51])
        self.assertEqual(self.run_data["charges"], ["rg_alpha", "rg_bravo"])

    def test_scoped_snapshot(self):
        baseline = json.loads((BASE / "observations.json").read_bytes())
        for key in (
            "server",
            "sql_sha256",
            "handoff_sha256",
            "namespace",
            "extra",
            "members",
            "client",
            "preflights",
            "interrupts",
            "cleanup",
            "stop_modes",
        ):
            self.assertEqual(self.run_data[key], baseline[key])
        first, second = self.run_data["pids"]
        self.assertGreater(min(first, second), 1)
        self.assertNotEqual(first, second)
        self.assertEqual(self.run_data["transferred"], baseline["exports"][0])
        source = (BASE / "REPRODUCE.md").read_text(encoding="utf8")
        procedure = (CURRENT / "REPRODUCE.md").read_text(encoding="utf8")
        self.assertIn(hashlib.sha256(source.encode()).hexdigest(), procedure)
        setup = (ROOT / "postgres-portability-45/REPRODUCE.md").read_text(
            encoding="utf8"
        )
        base = (ROOT / "postgres-recovery-50/REPRODUCE.md").read_text(encoding="utf8")
        identity = setup.split('identity="""', 1)[1].split('"""', 1)[0]
        shared = base.split("child=identity+r'''", 1)[1].split(
            'with server("immediate"', 1
        )[0]
        fixture = source.split("$body = @'\n", 1)[1].split(
            'with server("fast",run.root/"switch.log")', 1
        )[0]
        cases = procedure.split("$cases = @'\n", 1)[1].split("\n'@", 1)[0]
        child = identity + shared + fixture + cases + "\nprint(json.dumps(result))\n"
        self.assertEqual(
            hashlib.sha256(child.encode()).hexdigest(), self.run_data["child_sha256"]
        )
