"""Test cancellation only when an authorized read is observably blocked."""

import asyncio
import hashlib
import json
import unittest
from pathlib import Path

from evaluation.dependencies.postgres_controls.scoped_cancel import cancel_blocked


class Cancellation(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self):
        self.active = asyncio.Event()
        self.released = asyncio.Event()

    async def read(self):
        try:
            self.active.set()
            await asyncio.Event().wait()
        finally:
            self.released.set()

    async def test_cancel_propagates_through_checkout(self):
        await cancel_blocked(self.read, self.active.wait)
        self.assertTrue(self.released.is_set())

    async def test_refuse_a_normal_result_after_cancellation(self):
        async def suppressed():
            try:
                await self.read()
            except asyncio.CancelledError:
                return "unexpected result"

        with self.assertRaisesRegex(RuntimeError, "did not propagate"):
            await cancel_blocked(suppressed, self.active.wait)

    async def test_refuse_completed_read(self):
        async def completed():
            self.active.set()

        with self.assertRaisesRegex(RuntimeError, "already finished"):
            await cancel_blocked(completed, self.active.wait)

    async def test_failed_observation_drains_the_reader(self):
        async def failed():
            await self.active.wait()
            raise TimeoutError("no lock observed")

        with self.assertRaisesRegex(TimeoutError, "no lock observed"):
            await cancel_blocked(self.read, failed)
        self.assertTrue(self.released.is_set())

    async def test_supervisor_cancellation_is_preserved(self):
        supervisor = asyncio.create_task(
            cancel_blocked(self.read, asyncio.Event().wait)
        )
        await asyncio.wait_for(self.active.wait(), 1)
        supervisor.cancel()
        with self.assertRaises(asyncio.CancelledError):
            await supervisor
        self.assertTrue(self.released.is_set())


class ScopedCancellationReceipt(unittest.TestCase):
    def test_active_role_is_cleared_before_connection_reuse(self):
        here = Path(__file__).resolve()
        root = here.parents[3] / "docs/phase0/execution"
        prior = json.loads(
            (root / "postgres-callers-40/observations.json").read_bytes()
        )
        report = json.loads(
            (root / "postgres-cancel-42/observations.json").read_bytes()
        )
        source = here.with_name("scoped_cancel.py").read_bytes().replace(b"\r\n", b"\n")
        self.assertEqual(report["fixture_sha256"], hashlib.sha256(source).hexdigest())
        self.assertEqual(report["caller_sha256"], prior["fixture_sha256"])
        for field in (
            "identity",
            "original_sha256",
            "roles_sha256",
            "shutdown",
            "cases",
        ):
            self.assertEqual(report[field], prior[field])
        self.assertEqual(report["status"], "expected_observations")
        self.assertEqual(report["dependency_acceptance"], "withheld")
        self.assertEqual(report["bounds"]["lock_timeout_ms"], 2000)
        result = report["scoped_cancel"]
        pid, blocker = result["before"][0], result["blocker"]
        for backend in (pid, blocker):
            self.assertIs(type(backend), int)
            self.assertGreater(backend, 0)
        self.assertNotEqual(pid, blocker)
        alpha = [pid, "rg_pool", "rg_a", True, ["alpha"]]
        empty = [pid, "rg_pool", "rg_pool", True, []]
        bravo = [pid, "rg_pool", "rg_b", True, ["bravo"]]
        self.assertEqual(result["before"], alpha)
        self.assertEqual(result["active"], [pid, "rg_pool", "rg_a", "2s"])
        self.assertEqual(
            result["waiting"], [pid, "active", "Lock", "relation", [blocker], True]
        )
        self.assertIs(result["cancelled"], True)
        self.assertGreater(result["elapsed_us"], 0)
        self.assertLess(result["elapsed_us"], 1_500_000)
        self.assertEqual(result["after"], empty)
        self.assertEqual(result["sibling"], bravo)
        self.assertEqual(report["role_cases"], [empty, alpha, empty, bravo, empty])
