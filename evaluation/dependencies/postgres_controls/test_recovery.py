"""Check synthetic PostgreSQL recovery evidence against independent inputs."""

import hashlib
import json
import unittest
from pathlib import Path


class RecoveryTests(unittest.TestCase):
    def setUp(self):
        root = Path(__file__).resolve().parents[3]
        self.history = history = root / "docs/phase0/execution"
        self.receipt = json.loads(
            (history / "postgres-recovery-50/observations.json").read_bytes()
        )
        self.prior = json.loads(
            (history / "postgres-portability-45/observations.json").read_bytes()
        )

    def test_original_states_survive_wal_replay(self):
        self.assertIs(self.receipt["redo"], True)
        for entry in self.receipt["recovered"]:
            data = json.dumps(
                entry["record"], sort_keys=True, separators=(",", ":")
            ).encode()
            self.assertEqual(len(data), entry["bytes"])
            self.assertEqual(hashlib.sha256(data).hexdigest(), entry["sha256"])
            budget = entry["record"]["state"]["budget"]
            self.assertEqual(
                budget["limit"] - budget["reserved"] - budget["spent"],
                entry["remaining"],
            )
        self.assertEqual(self.receipt["recovered"], self.prior["records"])
        self.assertEqual([r["remaining"] for r in self.receipt["recovered"]], [72, 51])
        self.assertEqual(self.receipt["owner_rows"], [1, 1])
        self.assertEqual(self.receipt["revoked_rows"], 0)
        self.assertEqual(self.receipt["import_counts"], [1, 0, 1, 0])
        self.assertEqual(self.receipt["malformed_rejections"], 2)

    def test_decisions_and_fenced_replay(self):
        self.assertEqual(self.receipt["rollback"], [0, 0])
        self.assertEqual(self.receipt["replayed_decision"], [1, 1])
        self.assertEqual(self.receipt["invalid_decisions"], [0, 0, 0, 0])
        self.assertEqual(self.receipt["denied"], [1, 0])
        self.assertEqual(self.receipt["claims"], [1, 0, 2])
        self.assertEqual(
            self.receipt["publication"],
            {
                "stale": 0,
                "revoked": 0,
                "expired": 0,
                "lease_expired": 0,
                "changed_revision": 0,
                "wrong_worker": 0,
                "accepted": 1,
                "replay": 0,
                "cancelled": 0,
            },
        )
        self.assertEqual(self.receipt["outcomes"], [["rg_alpha", 2]])
        self.assertEqual(
            self.receipt["states"],
            [["rg_alpha", "complete"], ["rg_bravo", "cancelled"]],
        )

    def test_isolation_and_cleanup(self):
        self.assertEqual(self.receipt["client"], self.prior["client"])
        server = self.prior["server"].copy()
        server[4] = "/tmp/raggard-resume-02/pgdg16-namespace-recovery50/data"
        self.assertEqual(self.receipt["server"], server)
        self.assertEqual(self.receipt["namespace"], self.prior["namespace"])
        self.assertEqual(
            self.receipt["preflights"], ["driver-pre", "ns-pre", "index-pre"]
        )
        self.assertEqual(self.receipt["durability"], ["on", "on", "on"])
        self.assertEqual(self.receipt["stop_modes"], ["immediate", "fast"])
        self.assertEqual(len(self.receipt["pids"]), 2)
        self.assertEqual(len(set(self.receipt["pids"])), 2)
        for pid in self.receipt["pids"]:
            self.assertGreater(pid, 1)
        self.assertEqual(self.receipt["cleanup"], [True, True])
        sql = (
            Path(__file__)
            .with_name("recovery.sql")
            .read_bytes()
            .replace(b"\r\n", b"\n")
        )
        self.assertEqual(self.receipt["sql_sha256"], hashlib.sha256(sql).hexdigest())
        setup = (self.history / "postgres-portability-45/REPRODUCE.md").read_text(
            encoding="utf8"
        )
        procedure = (self.history / "postgres-recovery-50/REPRODUCE.md").read_text(
            encoding="utf8"
        )
        prior = (self.history / "postgres-portability-45/observations.json").read_text(
            encoding="utf8"
        )
        self.assertIn(
            f"if ($pin -ne '{hashlib.sha256(setup.encode()).hexdigest()}')", procedure
        )
        self.assertIn(
            "previous=checked(native.parents[1]/'postgres-portability-45/observations.json',"
            f"'{hashlib.sha256(prior.encode()).hexdigest()}')",
            procedure,
        )
        self.assertIn(
            f"assert hashlib.sha256(sql).hexdigest()=='{hashlib.sha256(sql).hexdigest()}'",
            procedure,
        )
        identity = setup.split('identity="""', 1)[1].split('"""', 1)[0]
        body = procedure.split("child=identity+r'''", 1)[1].split("'''", 1)[0]
        self.assertEqual(
            self.receipt["child_sha256"],
            hashlib.sha256((identity + body).encode()).hexdigest(),
        )
