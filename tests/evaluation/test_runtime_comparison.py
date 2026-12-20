"""Behavioral oracle for task 1.1. Run LangGraph only in the pinned WSL recipe."""

import json
import os
import unittest
from dataclasses import asdict, replace

from evaluation.runtime.comparison import (
    Binding,
    Broker,
    Pending,
    Receipt,
    Root,
    langgraph,
    narrow,
)


class PairedReads(unittest.TestCase):
    def exercise(self, engine):
        proposal = Binding(
            "org", "reports", "job", "wf2", "node3", "v4", "digest5", "lee"
        )
        reads: list[Binding] = []
        receipts: list[Receipt] = []

        def read(binding):
            reads.append(binding)
            return "citation:" + binding.digest

        missing = Broker(None, Root(1), 1, read, receipts.append)
        with self.assertRaises(PermissionError):
            Pending(engine, missing)
        self.assertEqual(missing.dispatch(proposal), ("denied", None))

        for field in (
            "tenant",
            "node",
            "run",
            "workflow",
            "version",
            "policy",
            "digest",
            "reviewer",
        ):
            with self.subTest(changed=field):
                broker = Broker(proposal, Root(2), 1, read, receipts.append)
                pending = Pending(engine, broker)
                broker.current = replace(proposal, **{field: "other"})
                self.assertIsNone(pending.resume("lee", "A", True))
                self.assertEqual((broker.root.calls, broker.calls), (2, 1))

        for reason in (
            "expired",
            "cancelled",
            "withdrawn",
            "wrong reviewer",
            "invalid choice",
        ):
            with self.subTest(reason=reason):
                broker = Broker(proposal, Root(2), 1, read, receipts.append)
                pending = Pending(engine, broker)
                actor = "lee"
                choice = True
                if reason == "expired":
                    broker.now = broker.expires
                elif reason == "cancelled":
                    broker.cancelled = True
                elif reason == "withdrawn":
                    broker.current = None
                elif reason == "wrong reviewer":
                    actor = "kim"
                else:
                    choice = json.loads("1")
                self.assertIsNone(pending.resume(actor, "A", choice))
                self.assertEqual((broker.root.calls, broker.calls), (2, 1))

        self.assertEqual((reads, receipts), ([], []))
        for decision, root, child, status in (
            (False, 2, 1, "denied"),
            (True, 0, 1, "budget_exhausted"),
            (True, 2, 0, "budget_exhausted"),
        ):
            with self.subTest(decision=decision, root=root, child=child):
                broker = Broker(proposal, Root(root), child, read, receipts.append)
                pending = Pending(engine, broker)
                prior = len(receipts)
                expected = Receipt("A", status, None)
                self.assertEqual(pending.resume("lee", "A", decision), expected)
                self.assertEqual(pending.resume("lee", "A", decision), expected)
                self.assertEqual(receipts[prior:], [expected])
                self.assertEqual((broker.root.calls, broker.calls), (root, child))
                self.assertEqual(reads, [])

        shared = Root(1)
        first = Broker(proposal, shared, 1, read, receipts.append)
        other = replace(proposal, node="finance", digest="digest7")
        sibling = Broker(other, shared, 1, read, receipts.append)
        a, b = Pending(engine, first), Pending(engine, sibling)
        self.assertEqual(reads, [])
        with self.assertRaises(ValueError):
            Pending(engine, first)
        self.assertIsNone(a.resume("lee", "", True))
        self.assertEqual(reads, [])
        expected = Receipt("A", "complete", "citation:digest5")
        self.assertEqual(a.resume("lee", "A", True), expected)
        self.assertEqual(a.resume("lee", "A", True), expected)
        self.assertIsNone(a.resume("lee", "A", False))
        self.assertIsNone(a.resume("lee", "B", True))
        self.assertIsNone(a.resume("other", "A", True))
        first.current = None
        self.assertIsNone(a.resume("lee", "A", True))
        exhausted = Receipt("A", "budget_exhausted", None)
        self.assertEqual(b.resume("lee", "A", True), exhausted)
        self.assertEqual((shared.calls, first.calls, sibling.calls), (0, 0, 1))

        # Same run and decision key in another tenant cannot share an outcome.
        tenant = replace(proposal, tenant="bravo", digest="digest9")
        independent = Broker(tenant, Root(2), 2, read, receipts.append)
        other_task = Pending(engine, independent)
        second = Receipt("A", "complete", "citation:digest9")
        self.assertEqual(other_task.resume("lee", "A", True), second)
        self.assertEqual((independent.root.calls, independent.calls), (1, 1))
        self.assertEqual(reads, [proposal, tenant])
        self.assertEqual(receipts[3:], [expected, exhausted, second])

        def cancel_read(binding):
            late.cancelled = True
            return read(binding)

        late = Broker(proposal, Root(1), 1, cancel_read, receipts.append)
        task = Pending(engine, late)
        self.assertEqual(task.resume("lee", "C", True), Receipt("C", "denied", None))
        self.assertEqual((late.root.calls, late.calls), (0, 0))
        self.assertEqual(reads, [proposal, tenant, proposal])
        self.assertEqual(receipts[6:], [Receipt("C", "denied", None)])
        return {
            "reads": [asdict(item) for item in reads],
            "receipts": [asdict(item) for item in receipts],
        }

    def test_narrow(self):
        self.exercise(narrow)

    @unittest.skipUnless(
        os.environ.get("RAGGARD_PAIRED_LAB") == "1",
        "Use docs/phase0/runtime-results/REPRODUCE.md for the isolated paired run",
    )
    def test_pair(self):
        results = {
            engine.__name__: self.exercise(engine) for engine in (narrow, langgraph)
        }
        self.assertEqual(results["langgraph"], results["narrow"])
        print(json.dumps(results, sort_keys=True))
