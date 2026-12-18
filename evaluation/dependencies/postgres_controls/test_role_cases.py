"""Exercise the pooled role oracle with synthetic PostgreSQL observations."""

import hashlib
import json
import unittest
from pathlib import Path
from unittest.mock import AsyncMock, MagicMock, call

from evaluation.dependencies.postgres_controls.role_cases import role_cases


class LiveReceipt(unittest.TestCase):
    def test_private_cluster_observations(self):
        here = Path(__file__).resolve()
        evidence = here.parents[3] / "docs/phase0/execution"
        report = json.loads(
            (evidence / "postgres-roles-38/observations.json").read_bytes()
        )
        original = json.loads((evidence / "postgres-wsl-29/driver.json").read_bytes())
        fixture = here.with_name("role_cases.py").read_bytes().replace(b"\r\n", b"\n")
        self.assertEqual(report["fixture_sha256"], hashlib.sha256(fixture).hexdigest())
        self.assertEqual(report["original_sha256"], original["script_sha256"])
        self.assertEqual(report["identity"], original["identity"])
        self.assertEqual(report["shutdown"], original["shutdown"])
        self.assertEqual(report["status"], "expected_observations")
        self.assertEqual(report["dependency_acceptance"], "withheld")
        self.assertEqual(
            report["cases"],
            [
                {key: row[key] for key in ("id", "expected", "status")}
                for row in original["cases"]
            ],
        )
        pid = report["role_cases"][0][0]
        self.assertGreater(pid, 0)
        empty = [pid, "rg_pool", "rg_pool", True, []]
        self.assertEqual(
            report["role_cases"],
            [
                empty,
                [pid, "rg_pool", "rg_a", True, ["alpha"]],
                empty,
                [pid, "rg_pool", "rg_b", True, ["bravo"]],
                empty,
            ],
        )


class RoleIsolation(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self):
        self.connect = AsyncMock()
        self.pool = MagicMock()
        self.pool.open = AsyncMock()
        self.pool.close = AsyncMock()
        self.factory = MagicMock(return_value=self.pool)
        connection = self.pool.connection.return_value.__aenter__.return_value
        self.transaction = connection.transaction = MagicMock()
        self.cursor = AsyncMock()
        connection.execute = AsyncMock(return_value=self.cursor)
        self.empty: tuple[int, str, str, bool, list[str]] = (
            71,
            "rg_pool",
            "rg_pool",
            True,
            [],
        )
        self.rows: list[tuple[int, str, str, bool, list[str]] | None] = [
            self.empty,
            (71, "rg_pool", "rg_a", True, ["alpha"]),
            self.empty,
            (71, "rg_pool", "rg_b", True, ["bravo"]),
            self.empty,
        ]

    async def test_reused_backend(self):
        self.cursor.fetchone.side_effect = self.rows
        self.assertEqual(
            await role_cases("synthetic", self.connect, self.factory), self.rows
        )
        self.assertEqual(self.pool.connection.call_count, 5)
        self.assertEqual(
            self.transaction.call_args_list,
            [
                call(force_rollback=value)
                for value in (False, False, False, True, False)
            ],
        )
        self.pool.close.assert_awaited_once_with(timeout=3)

    async def test_invalid_backend(self):
        self.cursor.fetchone.side_effect = [(0, *row[1:]) for row in self.rows if row]
        with self.assertRaisesRegex(ValueError, "role isolation mismatch"):
            await role_cases("synthetic", self.connect, self.factory)

    async def test_cleanup_on_open_failure(self):
        self.pool.open.side_effect = TimeoutError("pool unavailable")
        with self.assertRaisesRegex(TimeoutError, "pool unavailable"):
            await role_cases("synthetic", self.connect, self.factory)
        self.pool.close.assert_awaited_once_with(timeout=3)

    async def test_rejects_scope_and_backend_changes(self):
        for position, replacement in (
            (0, None),
            (0, (71, "rg_pool", "rg_pool", True, ["alpha"])),
            (1, self.empty),
            (2, self.rows[1]),
            (3, (71, "rg_pool", "rg_b", True, ["alpha", "bravo"])),
            (4, (72, "rg_pool", "rg_pool", True, [])),
            (4, (71, "rg_pool", "rg_pool", False, [])),
            (4, (71, "rg_a", "rg_pool", True, [])),
        ):
            with self.subTest(position=position, replacement=replacement):
                rows = self.rows.copy()
                rows[position] = replacement
                self.cursor.fetchone.side_effect = rows
                self.pool.close.reset_mock()
                with self.assertRaisesRegex(ValueError, "role isolation mismatch"):
                    await role_cases("synthetic", self.connect, self.factory)
                self.pool.close.assert_awaited_once_with(timeout=3)
