"""Reconcile the WSL observations with the Phase 0 disposition map offline."""

import hashlib
import json
import unittest
from pathlib import Path

from evaluation.dependencies import test_postgres_index as fixture

ROOT = Path(__file__).resolve().parents[3]
EXECUTION = ROOT / "docs/phase0/execution"
WSL = EXECUTION / "postgres-wsl-29"


class Dispositions(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.mapping = json.loads(
            (EXECUTION / "postgres-dispositions-30/map.json").read_bytes()
        )
        cls.runs = json.loads((WSL / "runs.json").read_bytes())
        cls.index = json.loads((WSL / "index.json").read_bytes())
        cls.driver = json.loads((WSL / "driver.json").read_bytes())

    def test_profile(self):
        files = json.loads((ROOT / "eval/manifests/postgresql-wsl.json").read_bytes())[
            "files"
        ]
        prefix = "evaluation/dependencies/postgres_controls/"
        fixture_path = "evaluation/dependencies/test_postgres_index.py"
        source = (ROOT / fixture_path).read_bytes().replace(b"\r\n", b"\n")
        self.assertEqual(
            hashlib.sha256(source).hexdigest(), files[fixture_path]["output"]
        )
        for name, script, digest in [
            ("driver", "qualify.py", self.driver["script_sha256"]),
            ("index", "index.py", self.index["entry_observed_sha256"]),
        ]:
            self.assertEqual(files[prefix + script]["output"], digest)
            data = (WSL / f"{name}.json").read_bytes().replace(b"\r\n", b"\n")
            self.assertEqual(
                hashlib.sha256(data).hexdigest(), self.runs["observations"][name]
            )
        self.assertEqual(self.index["client"]["packages"], self.mapping["packages"])
        self.assertEqual(
            self.driver["identity"]["packages"],
            {k: self.mapping["packages"][k] for k in ("psycopg", "psycopg-pool")},
        )
        self.assertEqual(self.driver["dependency_acceptance"], "withheld")
        self.assertEqual(self.index["dependency_acceptance"], "withheld")
        self.assertEqual(self.index["functional_index_acceptance"], "withheld")

    def test_preferred_async_index(self):
        profile = json.loads(
            (ROOT / "evaluation/dependencies/postgres-index.json").read_bytes()
        )
        case = profile["preferred_async_case"]
        self.assertEqual(case, "async_hnsw")
        self.assertIn(case, self.mapping["direct_positive"])
        self.assertEqual(
            self.runs["index_cases"][case + ".case.json"]["classification"], "positive"
        )
        self.assertEqual(
            profile["adapter_version"],
            self.index["client"]["packages"]["langgraph-checkpoint-postgres"],
        )
        lock = (ROOT / "evaluation/dependencies/postgres.lock").read_text("utf-8")
        self.assertIn(
            f"langgraph-checkpoint-postgres=={profile['adapter_version']} "
            "--hash=sha256:050ae583223e24d97747f27b9e06e7345bf13c972f1fb6ed33bb3d1f9c11cee4",
            lock.splitlines(),
        )
        self.assertCountEqual(
            fixture.CASES, [c["case"] for c in self.index["matrix_result"]["cases"]]
        )
        config = fixture.configuration(case.split("_")[1], [])
        self.assertEqual(profile["ann_index_config"], config["ann_index_config"])
        self.assertEqual(profile["distance_type"], config["distance_type"])
        self.assertEqual(profile["fallbacks"], [])

    def test_driver_controls(self):
        cases = {c["id"]: c for c in self.driver["cases"]}
        controls = self.mapping["driver_controls"]
        self.assertEqual(len(self.driver["cases"]), 13)
        self.assertEqual(len(cases), 13)
        self.assertEqual(
            {k for k, c in cases.items() if c["status"] == "behavior_failure"},
            set(controls),
        )
        self.assertCountEqual(
            self.mapping["cancellation"], ["pool-cancel-waiting", "pool-cancel-query"]
        )
        for key in set(cases) - set(controls):
            self.assertEqual(cases[key]["status"], "pass")
        for kind in ("empty", "error"):
            key = f"prepared-{kind}-0"
            self.assertEqual(
                controls[key], [f"prepared-{kind}-None", "prepared-valid-0"]
            )
            for case, counts in zip(
                [key, *controls[key]], [[0, 10, 20], [0, 0, 0], [0, 1, 1]], strict=True
            ):
                self.assertEqual(
                    [s["server_count"] for s in cases[case]["samples"]], counts
                )
        marker = "marker-reset-False-normal"
        self.assertCountEqual(
            controls[marker],
            [f"marker-reset-True-{end}" for end in ("normal", "error", "cancel")],
        )
        self.assertEqual(cases[marker]["samples"][1]["marker"], "synthetic-tenant-a")
        for case in controls[marker]:
            first, reused = cases[case]["samples"]
            self.assertEqual(first["backend_pid"], reused["backend_pid"])
            self.assertEqual(reused["marker"], "")
        self.assertEqual(controls["stalled-unclosed"], ["stalled-managed"])
        self.assertTrue(cases["stalled-unclosed"]["process"]["timed_out"])
        self.assertFalse(cases["stalled-managed"]["process"]["timed_out"])
        for case in self.mapping["cancellation"]:
            self.assertEqual(cases[case]["backend_pid"], cases[case]["reused_pid"])
            self.assertEqual(cases[case]["observation"]["pending_tasks"], [])

    def test_direct_and_bootstrap_are_distinct(self):
        matrix = self.index["matrix_result"]["cases"]
        self.assertEqual(len(matrix), 5)
        self.assertCountEqual(
            self.mapping["direct_positive"], ["sync_flat", "sync_hnsw", "async_hnsw"]
        )
        expected = {case: "positive" for case in self.mapping["direct_positive"]}
        self.assertEqual(self.mapping["excluded"], "async_flat")
        self.assertEqual(self.mapping["experimental"], "async_flat_sync_bootstrap")
        expected[self.mapping["excluded"]] = "dependency_finding"
        expected[self.mapping["experimental"]] = "positive"
        self.assertEqual({c["case"]: c["classification"] for c in matrix}, expected)
        details = self.runs["index_cases"]
        for case, status in expected.items():
            self.assertEqual(details[case + ".case.json"]["classification"], status)
        self.assertEqual(
            details["async_flat.case.json"]["exception"],
            "Invalid index_type for pgvector: flat",
        )
        handoff = details["async_flat_sync_bootstrap.case.json"]
        self.assertEqual(handoff["upstream_support"], "unverified")
        self.assertTrue(handoff["connections_closed"])
        self.assertEqual(
            handoff["lifecycle"],
            [
                "Connection.connect",
                "PostgresStore.setup",
                "Connection.close",
                "AsyncConnection.connect",
                "AsyncPostgresStore.aput:alpha",
                "AsyncPostgresStore.aput:beta",
                "AsyncPostgresStore.aput:gamma",
                "AsyncPostgresStore.asearch",
                "AsyncConnection.close",
            ],
        )
