"""RG-P0-DEPS-POSTGRES-02 public namespace regressions against real PostgreSQL.

Requirements CORE-009, CORE-011, CORE-012 and HUB-024. These tests qualify
upstream namespace behavior only. They do not prove Raggard RLS, authorization,
pooled concurrency, vector indexes, checkpoint recovery or benchmark results.
Synthetic schemas are retained in the disposable database for inspection.
"""

import argparse
import hashlib
import importlib.metadata
import inspect
import json
from pathlib import Path
import stat
import sys
import unittest
import uuid

parser = argparse.ArgumentParser()
parser.add_argument("--socket-directory", required=True, type=Path)
parser.add_argument("--port", required=True, type=int)
parser.add_argument("--database", required=True)
parser.add_argument("--user", required=True)
parser.add_argument("--expected-store-version", required=True, choices=("3.1.1", "3.1.3"))
parser.add_argument("--control-site", type=Path)
parser.add_argument("--test", action="append")
args = parser.parse_args()
socket_directory = args.socket_directory.resolve(strict=True)
if not socket_directory.is_relative_to(Path("/tmp/raggard-resume-02")):
    parser.error("The socket must belong to this disposable evaluation run")
socket_path = socket_directory / f".s.PGSQL.{args.port}"
if not stat.S_ISSOCK(socket_path.stat().st_mode):
    parser.error("The supplied PostgreSQL Unix socket does not exist")
if args.control_site:
    sys.path.insert(0, str(args.control_site.resolve(strict=True)))

import psycopg
from psycopg import sql
from psycopg.conninfo import make_conninfo
from psycopg.rows import dict_row
from langgraph.store.base import (
    GetOp,
    InvalidNamespaceError,
    ListNamespacesOp,
    MatchCondition,
    PutOp,
    SearchOp,
)
from langgraph.store.postgres import PostgresStore
from langgraph.store.postgres.aio import AsyncPostgresStore

actual_version = importlib.metadata.version("langgraph-checkpoint-postgres")
if actual_version != args.expected_store_version:
    raise RuntimeError(f"Wrong store distribution loaded: {actual_version}")
DSN = make_conninfo(
    host=str(socket_directory), port=args.port, dbname=args.database,
    user=args.user, connect_timeout=5,
    application_name="raggard_postgres_namespace_regression",
    options="-c statement_timeout=10000 -c lock_timeout=5000",
)
RUN_PREFIX = "rgpg_" + uuid.uuid4().hex[:12] + "_"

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
        self.connection = psycopg.connect(
            DSN, autocommit=True, prepare_threshold=0, row_factory=dict_row
        )
        self.addCleanup(self.connection.close)
        self.schema = RUN_PREFIX + uuid.uuid4().hex[:12]
        self.connection.execute(sql.SQL("CREATE SCHEMA {}").format(sql.Identifier(self.schema)))
        self.connection.execute(sql.SQL("SET search_path TO {}").format(sql.Identifier(self.schema)))
        self.store = PostgresStore(self.connection)
        self.store.setup()
        await self.seed()


class AsyncNamespaceTests(NamespaceCases, unittest.IsolatedAsyncioTestCase):
    async_store = True

    async def asyncSetUp(self):
        self.connection = await psycopg.AsyncConnection.connect(
            DSN, autocommit=True, prepare_threshold=0, row_factory=dict_row
        )
        self.addAsyncCleanup(self.connection.close)
        self.schema = RUN_PREFIX + uuid.uuid4().hex[:12]
        await self.connection.execute(sql.SQL("CREATE SCHEMA {}").format(sql.Identifier(self.schema)))
        await self.connection.execute(sql.SQL("SET search_path TO {}").format(sql.Identifier(self.schema)))
        self.store = AsyncPostgresStore(self.connection)
        await self.store.setup()
        await self.seed()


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


def environment():
    with psycopg.connect(DSN, autocommit=True, row_factory=dict_row) as connection:
        server = connection.execute(
            "SELECT version() AS version, current_user AS role, current_database() AS database, "
            "inet_server_addr() AS network_address"
        ).fetchone()
        if server["network_address"] is not None:
            raise RuntimeError("Tests must connect through a private Unix socket")
    return {
        "packages": {name: importlib.metadata.version(name) for name in (
            "langgraph-checkpoint-postgres", "langgraph-checkpoint", "psycopg", "psycopg-pool"
        )},
        "store_source": inspect.getfile(PostgresStore),
        "async_store_source": inspect.getfile(AsyncPostgresStore),
        "libpq_version": psycopg.pq.version(),
        "psycopg_implementation": psycopg.pq.__impl__,
        "server": server,
        "script_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
    }


if __name__ == "__main__":
    print("ENVIRONMENT_JSON " + json.dumps(environment(), sort_keys=True), flush=True)
    if args.test:
        suite = unittest.TestSuite(
            unittest.defaultTestLoader.loadTestsFromName(name, sys.modules[__name__])
            for name in args.test
        )
    else:
        suite = unittest.defaultTestLoader.loadTestsFromModule(sys.modules[__name__])
    result = unittest.TextTestRunner(verbosity=2).run(suite)
    with psycopg.connect(DSN, autocommit=True) as connection:
        retained = connection.execute(
            "SELECT nspname FROM pg_namespace WHERE starts_with(nspname, %s)", (RUN_PREFIX,)
        ).fetchall()
    schemas_match_cases = len(retained) == result.testsRun
    print("RESULT_JSON " + json.dumps({
        "tests_run": result.testsRun,
        "failures": [test.id() for test, _ in result.failures],
        "errors": [test.id() for test, _ in result.errors],
        "skipped": [test.id() for test, _ in result.skipped],
        "retained_schema_prefix": RUN_PREFIX,
        "retained_schema_count": len(retained),
        "schemas_match_cases": schemas_match_cases,
        "successful": result.wasSuccessful() and schemas_match_cases,
    }, sort_keys=True), flush=True)
    raise SystemExit(0 if result.wasSuccessful() and schemas_match_cases else 1)
