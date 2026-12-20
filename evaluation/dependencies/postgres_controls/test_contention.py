"""Verify the interleaving evidence against the previous isolated profile."""

import hashlib
import json
import unittest
from pathlib import Path


class ContentionTests(unittest.TestCase):
    def setUp(self):
        history = Path(__file__).resolve().parents[3] / "docs/phase0/execution"
        target = history / "postgres-contention-51"
        self.receipt = json.loads((target / "observations.json").read_bytes())
        self.initial = json.loads((target / "initial.json").read_bytes())
        self.launch = (target / "REPRODUCE.md").read_text(encoding="utf8")
        origin = history / "postgres-recovery-50"
        self.procedure = (origin / "REPRODUCE.md").read_text(encoding="utf8")
        self.baseline = json.loads((origin / "observations.json").read_bytes())
        setup = (history / "postgres-portability-45/REPRODUCE.md").read_text(
            encoding="utf8"
        )
        self.identity = setup.split('identity="""', 1)[1].split('"""', 1)[0]

    def test_same_decision_and_one_job_per_owner(self):
        self.assertEqual(self.receipt["identical"], [1, 1])
        self.assertEqual(self.receipt["conflict"], [1, 0])
        self.assertEqual(self.receipt["counts"], [2, 2])

    def test_competing_workers_observe_committed_state(self):
        self.assertEqual(self.receipt["claims"], [1, None])
        self.assertEqual(self.receipt["replacement"], [2, 0])
        self.assertEqual(self.receipt["withdrawal"], [1, 0])
        self.assertEqual(self.receipt["cancellation"], [1, 0])
        self.assertEqual(self.receipt["completion"], [1, 0])
        self.assertEqual(
            self.receipt["published"],
            [["rg_alpha", 2, self.baseline["recovered"][0]["sha256"]]],
        )
        self.assertEqual(
            self.receipt["jobs"],
            [["rg_alpha", "complete", 2], ["rg_bravo", "cancelled", 1]],
        )

    def test_observed_overlaps_and_cleanup(self):
        self.assertEqual(self.receipt["isolation"], "read committed")
        self.assertEqual(
            self.receipt["blocked"],
            [
                "identical",
                "conflict",
                "claims",
                "replacement",
                "withdrawal",
                "cancellation",
                "completion",
            ],
        )
        for field in ("client", "namespace", "server", "preflights", "sql_sha256"):
            self.assertEqual(self.receipt[field], self.baseline[field])
        self.assertEqual(self.receipt["stop_modes"], ["fast"])
        self.assertEqual(self.receipt["cleanup"], [True])
        self.assertEqual(len(self.receipt["pids"]), 1)
        self.assertGreater(self.receipt["pids"][0], 1)

    def test_only_identical_retry_changed(self):
        self.assertEqual(self.initial["identical"], [1, 0])

        def semantic(record):
            return {
                k: v
                for k, v in record.items()
                if k not in {"child_sha256", "started", "pids", "identical"}
            }

        self.assertEqual(semantic(self.receipt), semantic(self.initial))

    def test_reviewed_launcher(self):
        pin = hashlib.sha256(self.procedure.encode()).hexdigest()
        self.assertIn(f"if ($hash -ne '{pin}')", self.launch)
        prefix = self.procedure.split("child=identity+r'''", 1)[1].split(
            'with server("immediate"', 1
        )[0]
        body = self.launch.split("$body = @'\n", 1)[1].split("\n'@", 1)[0]
        original = body.replace(
            "        with c.transaction():\n"
            '            c.execute("SELECT 1 FROM access_state WHERE owner_name=%s FOR UPDATE",(owner,))\n'
            "            return decide(",
            "        return decide(",
        )
        self.assertNotEqual(original, body)
        first = self.identity + prefix + original + "\nprint(json.dumps(result))\n"
        self.assertEqual(
            hashlib.sha256(first.encode()).hexdigest(), self.initial["child_sha256"]
        )
        child = self.identity + prefix + body + "\nprint(json.dumps(result))\n"
        self.assertEqual(
            hashlib.sha256(child.encode()).hexdigest(), self.receipt["child_sha256"]
        )
