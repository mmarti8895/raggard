"""RG-P0-DEPS SQLite regressions for CORE-009/011/012 and HUB-024.

Exercises public APIs against real in-memory SQLite. This is namespace encoding
evidence, not Raggard authorization, Postgres, sandbox, or production qualification.
"""

import inspect
import sqlite3
import unittest

from langgraph.store.base import (
    GetOp,
    InvalidNamespaceError,
    ListNamespacesOp,
    MatchCondition,
    PutOp,
    SearchOp,
)
from langgraph.store.sqlite import SqliteStore
from langgraph.store.sqlite.aio import AsyncSqliteStore


VICTIM = ("tenant", "bob")
OWN = ("tenant", "alice")
OPERATIONS = ("get", "search", "put", "delete", "prefix", "suffix")
INVALID_PATHS = {
    "dotted": ("tenant.bob",),
    "empty_label": ("tenant", ""),
    "nonstring_label": ("tenant", 7),
    "nul_label": ("tenant", "bo\x00b"),
}


def operation(kind, namespace):
    if kind == "get":
        return GetOp(namespace, "record")
    if kind == "search":
        return SearchOp(namespace)
    if kind == "put":
        return PutOp(namespace, "record", {"owner": "intruder"})
    if kind == "delete":
        return PutOp(namespace, "record", None)
    return ListNamespacesOp((MatchCondition(kind, namespace),))


class NamespaceCases:
    async def call(self, method, *args, **kwargs):
        name = "a" + method if self.async_store else method
        result = getattr(self.store, name)(*args, **kwargs)
        return await result if inspect.isawaitable(result) else result

    async def seed(self):
        await self.call("put", VICTIM, "record", {"owner": "bob"})
        await self.call("put", OWN, "record", {"owner": "alice"})
        self.assertEqual((await self.call("get", VICTIM, "record")).value, {"owner": "bob"})
        self.assertEqual((await self.call("get", OWN, "record")).value, {"owner": "alice"})

    async def snapshot(self):
        rows = await self.call("search", (), limit=1000)
        return sorted((row.namespace, row.key, row.value["owner"]) for row in rows)

    async def invalid_case(self, kind, path, batch, mixed=False):
        before = await self.snapshot()
        caught = None
        returned = None
        try:
            if batch:
                ops = [operation(kind, path)]
                if mixed:
                    ops.insert(0, PutOp(OWN, "should-not-exist", {"owner": "alice"}))
                returned = await self.call("batch", iter(ops))
            elif kind in ("prefix", "suffix"):
                returned = await self.call("list_namespaces", **{kind: path})
            elif kind == "search":
                returned = await self.call("search", path)
            elif kind == "put":
                returned = await self.call("put", path, "record", {"owner": "intruder"})
            else:
                returned = await self.call(kind, path, "record")
        except Exception as exc:
            caught = exc
        self.assertEqual(await self.snapshot(), before, "Rejected input must not mutate any namespace")
        self.assertIsInstance(caught, InvalidNamespaceError, f"Invalid path returned {returned!r}; error={caught!r}")
        self.assertIsNone(returned, "Rejected input must not return stored data")

    async def test_valid_direct_and_batch_controls(self):
        await self.call("put", OWN, "direct", {"owner": "alice-direct"})
        self.assertEqual((await self.call("get", OWN, "direct")).value, {"owner": "alice-direct"})
        await self.call("delete", OWN, "direct")
        self.assertIsNone(await self.call("get", OWN, "direct"))
        await self.call("batch", [PutOp(OWN, "batch", {"owner": "alice-batch"})])
        read, search, listed = await self.call("batch", [
            GetOp(OWN, "batch"),
            SearchOp(OWN),
            ListNamespacesOp((MatchCondition("prefix", OWN),)),
        ])
        self.assertEqual(read.value, {"owner": "alice-batch"})
        self.assertEqual({row.key for row in search}, {"record", "batch"})
        self.assertEqual(listed, [OWN])
        await self.call("batch", [PutOp(OWN, "batch", None)])
        self.assertIsNone(await self.call("get", OWN, "batch"))
        self.assertEqual((await self.call("get", VICTIM, "record")).value, {"owner": "bob"})

    async def test_dotted_batch_rejection_preserves_victim(self):
        with self.assertRaises(InvalidNamespaceError):
            await self.call("batch", [GetOp(("tenant.bob",), "record")])
        self.assertEqual((await self.call("get", VICTIM, "record")).value, {"owner": "bob"})

    async def test_suffix_boundaries_and_metacharacters(self):
        for label in ("alice", "malice", "user_1", "userX1", "user%1", "userZZ1", "ALICE"):
            await self.call("put", ("suffix-test", label), "record", {"owner": label})
        for label in ("alice", "user_1", "user%1", "ALICE"):
            expected = [("suffix-test", label)]
            with self.subTest(label=label):
                self.assertEqual(await self.call("list_namespaces", prefix=("suffix-test",), suffix=(label,)), expected)
                result = await self.call("batch", [ListNamespacesOp((
                    MatchCondition("prefix", ("suffix-test",)), MatchCondition("suffix", (label,)),
                ))])
                self.assertEqual(result, [expected])

    async def test_wildcard_matches_exactly_one_segment(self):
        namespaces = [
            ("wild", "a", "leaf"), ("wild", "b", "leaf"),
            ("wild", "a", "deep", "leaf"), ("wild", "leaf"),
            ("wild", "a", "leaf2"), ("other", "a", "leaf"),
        ]
        for path in namespaces:
            await self.call("put", path, "record", {"owner": "synthetic"})
        expected = [("wild", "a", "leaf"), ("wild", "b", "leaf")]
        self.assertEqual(await self.call("list_namespaces", prefix=("wild", "*", "leaf")), expected)
        self.assertEqual(await self.call("list_namespaces", suffix=("wild", "*", "leaf")), expected)
        results = await self.call("batch", [
            ListNamespacesOp((MatchCondition("prefix", ("wild", "*", "leaf")),)),
            ListNamespacesOp((MatchCondition("suffix", ("wild", "*", "leaf")),)),
        ])
        self.assertEqual(results, [expected, expected])


class SyncNamespaceTests(NamespaceCases, unittest.IsolatedAsyncioTestCase):
    async_store = False

    async def asyncSetUp(self):
        self.connection = sqlite3.connect(":memory:", check_same_thread=False, isolation_level=None)
        self.store = SqliteStore(self.connection)
        self.store.setup()
        await self.seed()

    async def asyncTearDown(self):
        self.connection.close()


class AsyncNamespaceTests(NamespaceCases, unittest.IsolatedAsyncioTestCase):
    async_store = True

    async def asyncSetUp(self):
        self.context = AsyncSqliteStore.from_conn_string(":memory:")
        self.store = await self.context.__aenter__()
        await self.store.setup()
        await self.seed()

    async def asyncTearDown(self):
        await self.context.__aexit__(None, None, None)


def invalid_test(kind, path, batch, mixed=False):
    async def test(self):
        await self.invalid_case(kind, path, batch, mixed)
    return test


def prefix_test(own_label, other_label):
    async def test(self):
        own = ("prefix-test", own_label)
        child = own + ("child",)
        other = ("prefix-test", other_label)
        for path in (own, child, other):
            await self.call("put", path, "record", {"owner": "synthetic"})
        expected = [own, child]
        rows = await self.call("search", own)
        self.assertEqual(sorted(row.namespace for row in rows), expected)
        self.assertEqual(await self.call("list_namespaces", prefix=own), expected)
        rows, listed = await self.call("batch", [
            SearchOp(own), ListNamespacesOp((MatchCondition("prefix", own),)),
        ])
        self.assertEqual(sorted(row.namespace for row in rows), expected)
        self.assertEqual(listed, expected)
    return test


for case_class in (SyncNamespaceTests, AsyncNamespaceTests):
    for path_name, path in INVALID_PATHS.items():
        for kind in OPERATIONS:
            for batch in (False, True):
                mode = "batch" if batch else "direct"
                setattr(case_class, f"test_reject_{path_name}_{mode}_{kind}", invalid_test(kind, path, batch))
    for kind in OPERATIONS:
        setattr(case_class, f"test_mixed_batch_rejected_before_mutation_{kind}", invalid_test(kind, ("tenant.bob",), True, True))
    for case_name, labels in {
        "numeric_sibling": ("1", "12"),
        "text_sibling": ("alice", "alice2"),
        "underscore": ("user_1", "userX1"),
        "percent": ("user%1", "userZZ1"),
        "case": ("alice", "ALICE"),
        "glob_metacharacters": ("user[1]", "user1"),
    }.items():
        setattr(case_class, "test_prefix_" + case_name, prefix_test(*labels))


del case_class


if __name__ == "__main__":
    unittest.main(verbosity=2)
