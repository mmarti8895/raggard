"""Synthetic caller grants on a reused PostgreSQL connection."""

import hashlib
import json
import unittest
from pathlib import Path
from unittest.mock import AsyncMock, MagicMock

from evaluation.dependencies.postgres_controls.caller_cases import scoped_read


class CallerCases(unittest.IsolatedAsyncioTestCase):
    def setUp(self):
        self.pool = MagicMock()
        self.checkout = self.pool.connection.return_value
        self.conn = self.checkout.__aenter__.return_value = MagicMock()
        self.conn.execute = AsyncMock()
        self.fetch = self.conn.execute.return_value.fetchone
        self.fetch.return_value = (71, "rg_pool", "rg_a", True, ["alpha"])
        self.key = ("reader-a", "alpha")
        self.grants = {self.key: object(), ("reader-b", "bravo"): object()}

    async def test_denial_before_checkout(self):
        for principal, tenant in (
            (None, None),
            (None, "alpha"),
            ("reader-a", None),
            ("reader-a", "bravo"),
            ("reader-b", "alpha"),
            ("unknown", "alpha"),
        ):
            with (
                self.subTest(principal=principal, tenant=tenant),
                self.assertRaises(PermissionError),
            ):
                await scoped_read(self.pool, self.grants, principal, tenant)
        self.pool.connection.assert_not_called()

    async def test_missing_grant_or_unknown_mapping(self):
        for grants, key in (({}, self.key), ({("x", "y"): object()}, ("x", "y"))):
            with self.assertRaises(PermissionError):
                await scoped_read(self.pool, grants, *key)
        self.pool.connection.assert_not_called()

    async def test_withdrawal_during_checkout(self):
        def withdraw():
            self.grants.clear()
            return self.conn

        self.checkout.__aenter__.side_effect = withdraw
        with self.assertRaises(PermissionError):
            await scoped_read(self.pool, self.grants, *self.key)
        self.conn.execute.assert_not_awaited()
        self.checkout.__aexit__.assert_awaited_once()

    async def test_withdrawal_after_role_selection(self):
        self.conn.execute.side_effect = lambda *a, **kw: self.grants.clear()
        with self.assertRaises(PermissionError):
            await scoped_read(self.pool, self.grants, *self.key)
        self.assertEqual(self.conn.execute.await_count, 1)

    async def test_new_grant_cannot_release_old_result(self):
        def replace(*args):
            self.grants[self.key] = object()

        self.checkout.__aexit__.side_effect = replace
        with self.assertRaises(PermissionError):
            await scoped_read(self.pool, self.grants, *self.key)
        self.fetch.assert_awaited_once()

    async def test_scoped_read(self):
        self.assertEqual(
            await scoped_read(self.pool, self.grants, *self.key),
            (71, "rg_pool", "rg_a", True, ["alpha"]),
        )
        self.conn.transaction.assert_called_once_with(force_rollback=False)
        sql, params = self.conn.execute.await_args.args
        self.assertIn("WHERE owner = %s", sql)
        self.assertEqual(params, ("rg_a",))
        self.checkout.__aexit__.assert_awaited_once()

    async def test_reject_missing_or_foreign_observation(self):
        for row in (
            None,
            (0, "rg_pool", "rg_a", True, ["alpha"]),
            (71, "rg_pool", "rg_b", True, ["bravo"]),
            (71, "rg_pool", "rg_a", False, ["alpha"]),
            (71, "rg_pool", "rg_a", True, ["alpha", "bravo"]),
        ):
            self.fetch.return_value = row
            with self.assertRaisesRegex(ValueError, "scope mismatch"):
                await scoped_read(self.pool, self.grants, *self.key)

    async def test_rollback_sibling(self):
        self.fetch.return_value = (71, "rg_pool", "rg_b", True, ["bravo"])
        row = await scoped_read(
            self.pool, self.grants, "reader-b", "bravo", rollback=True
        )
        self.assertEqual(row, (71, "rg_pool", "rg_b", True, ["bravo"]))
        self.conn.transaction.assert_called_once_with(force_rollback=True)
        self.assertEqual(self.conn.execute.await_args.args[1], ("rg_b",))


class LiveReceipt(unittest.TestCase):
    def test_caller_decisions_on_one_backend(self):
        here = Path(__file__).resolve()
        root = here.parents[3] / "docs/phase0/execution"
        report = json.loads(
            (root / "postgres-callers-40/observations.json").read_bytes()
        )
        prior = json.loads((root / "postgres-roles-38/observations.json").read_bytes())
        fixture = here.with_name("caller_cases.py").read_bytes().replace(b"\r\n", b"\n")
        self.assertEqual(report["fixture_sha256"], hashlib.sha256(fixture).hexdigest())
        self.assertEqual(report["roles_sha256"], prior["fixture_sha256"])
        for field in ("identity", "original_sha256", "shutdown", "cases", "bounds"):
            self.assertEqual(report[field], prior[field])
        self.assertEqual(report["status"], "expected_observations")
        self.assertEqual(report["dependency_acceptance"], "withheld")
        pid = report["role_cases"][0][0]
        self.assertIs(type(pid), int)
        self.assertGreater(pid, 0)
        empty = [pid, "rg_pool", "rg_pool", True, []]
        alpha = [pid, "rg_pool", "rg_a", True, ["alpha"]]
        bravo = [pid, "rg_pool", "rg_b", True, ["bravo"]]
        self.assertEqual(report["role_cases"], [empty, alpha, empty, bravo, empty])
        read = ["checkout", "SET", "SELECT"]
        self.assertEqual(
            report["caller_cases"],
            {
                "missing": [[], "denied", empty],
                "wrong": [[], "denied", empty],
                "commit": [read, alpha, empty],
                "queued": [["checkout"], "denied", empty],
                "withdrawn": [[], "denied", empty],
                "rollback": [read, bravo, empty],
                "release": [read, "denied", empty],
                "sibling": [read, bravo, empty],
            },
        )
