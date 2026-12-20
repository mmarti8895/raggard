"""Offline regression for the isolated decision and accounting handoff."""

import hashlib
import json
import unittest
from pathlib import Path

HISTORY = Path(__file__).resolve().parents[3] / "docs/phase0/execution"
TARGET = HISTORY / "postgres-handoff-55"


class HandoffTests(unittest.TestCase):
    def setUp(self):
        self.receipt = json.loads((TARGET / "observations.json").read_bytes())
        self.source = json.loads(
            (HISTORY / "postgres-portability-45/observations.json").read_bytes()
        )

    def test_reviewer_identity_and_reauthorized_replay(self):
        self.assertEqual(
            self.receipt["login"], ["rg_review", "rg_review", False, False, False]
        )
        self.assertEqual(
            self.receipt["review_rule"], ["local", ["rg_review"], "scram-sha-256"]
        )
        for receipt_id in self.receipt["decisions"]:
            self.assertIn(type(receipt_id), (int, type(None)))
        self.assertEqual(
            self.receipt["decisions"], [1, 1, None, None, None, None, None, 1]
        )
        self.assertEqual(self.receipt["decision_counts"], [1, 1, 1, 1])

    def test_audit_failure_leaves_no_charge_or_publication(self):
        self.assertEqual(self.receipt["failure_constraint"], "reject_completion")
        self.assertEqual(self.receipt["after_failure"], ["running", None, 0, 0, 67])
        self.assertEqual(self.receipt["after_mismatch"], ["running", None, 0, 0, 67])
        self.assertEqual(self.receipt["withdrawn"], 0)
        self.assertEqual(self.receipt["reservations"], [0, 1, 0])
        self.assertEqual(self.receipt["completions"], [1, 0])
        self.assertEqual(self.receipt["audit"], [["decision", 1], ["publication", 1]])

    def test_reconnect_retains_original_reservations_and_new_usage(self):
        expected = []
        for item, usage in zip(self.source["records"], (3, 0), strict=True):
            doc = item["record"]
            budget = doc["state"]["budget"]
            raw = json.dumps(doc, sort_keys=True, separators=(",", ":")).encode()
            expected.append(
                [
                    doc["scope"][0],
                    hashlib.sha256(raw).hexdigest(),
                    budget["spent"] + usage,
                    budget["reserved"],
                    budget["limit"] - budget["spent"] - usage - budget["reserved"],
                ]
            )
        self.assertEqual(self.receipt["accounts"], expected)
        self.assertEqual(self.receipt["outcome"], ["complete", 3, 1, 1, 69])
        self.assertEqual(self.receipt["published"], [["rg_alpha", 1, expected[0][1]]])

    def test_pinned_procedure_and_cleanup(self):
        prior = json.loads(
            (HISTORY / "postgres-recovery-50/observations.json").read_bytes()
        )
        for key in ("client", "server", "namespace", "preflights", "sql_sha256"):
            self.assertEqual(self.receipt[key], prior[key])
        self.assertEqual(self.receipt["stop_modes"], ["fast"])
        self.assertEqual(self.receipt["cleanup"], [True])
        self.assertEqual(len(self.receipt["pids"]), 1)
        self.assertGreater(self.receipt["pids"][0], 1)
        procedure = (TARGET / "REPRODUCE.md").read_text(encoding="utf8")
        sql = Path(__file__).with_name("handoff.sql").read_text(encoding="utf8")
        self.assertEqual(
            hashlib.sha256(sql.encode()).hexdigest(), self.receipt["handoff_sha256"]
        )
        self.assertIn(self.receipt["handoff_sha256"], procedure)
        setup = (HISTORY / "postgres-portability-45/REPRODUCE.md").read_text(
            encoding="utf8"
        )
        base = (HISTORY / "postgres-recovery-50/REPRODUCE.md").read_text(
            encoding="utf8"
        )
        for text in (setup, base):
            self.assertIn(hashlib.sha256(text.encode()).hexdigest(), procedure)
        identity = setup.split('identity="""', 1)[1].split('"""', 1)[0]
        shared = base.split("child=identity+r'''", 1)[1].split(
            'with server("immediate"', 1
        )[0]
        body = procedure.split("$body = @'\n", 1)[1].split("\n'@", 1)[0]
        child = identity + shared + body + "\nprint(json.dumps(result))\n"
        self.assertEqual(
            hashlib.sha256(child.encode()).hexdigest(), self.receipt["child_sha256"]
        )
