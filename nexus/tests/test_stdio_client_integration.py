"""Offline controls for the optional SDK integration gate."""

import asyncio
import io
import json
import os
import runpy
import sys
import unittest
from contextlib import (
    asynccontextmanager,
    nullcontext,
    redirect_stderr,
    redirect_stdout,
)
from hashlib import sha256
from importlib import metadata
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace as Record
from typing import Any
from unittest.mock import AsyncMock, Mock, call, patch

example = runpy.run_path(str(Path(__file__).with_name("test_stdio_query.py")))
HIT, MISS, ROW, reply = (example[k] for k in ("HIT", "MISS", "ROW", "reply"))

SCRIPT = Path(__file__).with_name("stdio_client_integration.py")
PIN = "b072a0976c97f8f3de2cd540290a2022ac79a0f1"
BLOB = "Résumé.\r\nOrchid blooms.".encode()
TEXT = "Orchid blooms."
TARGET = "docs/guide-20.md"
EXPECTED = dict(
    HIT,
    answer=TEXT,
    evidence=[
        dict(
            ROW,
            source_id="id20",
            source_sha256=sha256(BLOB).hexdigest(),
            git={"commit": PIN, "path": TARGET},
            text=TEXT,
            end_byte=25,
        )
    ],
    claims=[{"text": TEXT, "evidence_ids": ["e1"]}],
)


def refused(message):
    return Record(
        is_error=True,
        structured_content=None,
        content=[Record(type="text", text=message)],
    )


class Fixture(unittest.TestCase):
    case = "query"

    def setUp(self):
        temp = TemporaryDirectory(prefix="SDK test ")
        self.addCleanup(temp.cleanup)
        root = Path(temp.name).resolve()
        self.paths = [
            str(root / n) for n in ("node", "stdio.mjs", "agent catalog.json")
        ]
        self.catalog = Path(self.paths[2])
        self.sources = {
            f"id{i}": {
                "repository": str(root / "checkout"),
                "commit": PIN,
                "path": f"docs/guide-{i:02}.md",
            }
            for i in range(21)
        }
        self.grant = {
            "principal": "local-reader",
            "sources": self.sources,
            "keywordIndex": sha256(b"index").hexdigest(),
        }
        Path(self.paths[2] + ".keywords").write_bytes(b"index")
        self.hello = Record(
            protocol_version="2025-06-18", capabilities=Record(tools=Record())
        )
        self.props: dict[str, Any] = {
            "scope": {"const": "repository"},
            "query": {"type": "string"},
            "source_ids": {"type": "array", "items": {"enum": list(self.sources)}},
            "retrieval": {"enum": ["lexical"]},
        }
        self.tool = Record(
            name="context_query",
            annotations=Record(read_only_hint=True, open_world_hint=False),
            input_schema={
                "type": "object",
                "required": ["query"],
                "properties": self.props,
                "additionalProperties": False,
                "oneOf": [{"required": ["source_ids"]}, {"required": ["scope"]}],
            },
        )
        self.listing = Record(next_cursor=None, tools=[self.tool])
        self.session = AsyncMock()
        self.session.initialize.return_value = self.hello
        self.session.list_tools.return_value = self.listing
        self.sdk = Mock()
        self.sdk.stdio_client.return_value = AsyncMock()
        self.sdk.stdio_client.return_value.__aenter__.return_value = ("in", "out")
        self.sdk.ClientSession.return_value = AsyncMock()
        self.sdk.ClientSession.return_value.__aenter__.return_value = self.session
        self.clock = Mock()
        self.clock.current_time.return_value = 10
        self.scope = Record(deadline=30, cancel_called=False)
        self.clock.fail_after.return_value = nullcontext(self.scope)
        self.replies = [
            reply(EXPECTED),
            reply(MISS),
            reply(MISS),
            refused("Source unavailable."),
            refused(
                "Use scope repository with a keyword query and optional hybrid mode."
            ),
            reply(EXPECTED),
        ]
        self.blob = BLOB
        self.cli = EXPECTED

    def invoke(self, expected=1, paths=None):
        self.catalog.write_text(json.dumps(self.grant), encoding="utf8")
        stdout, stderr = io.StringIO(), io.StringIO()
        self.session.call_tool.side_effect = self.replies
        with (
            patch.dict(sys.modules, {"mcp": self.sdk, "anyio": self.clock}),
            patch.object(metadata, "version", return_value="2.3.0"),
            patch(
                "subprocess.check_output",
                side_effect=[self.blob, json.dumps(self.cli).encode()] * 12,
            ) as child,
            patch.object(
                sys,
                "argv",
                [
                    str(SCRIPT),
                    "--case",
                    self.case,
                    *(self.paths if paths is None else paths),
                ],
            ),
            redirect_stdout(stdout),
            redirect_stderr(stderr),
            self.assertRaises(SystemExit) as end,
        ):
            self.child = child
            runpy.run_path(str(SCRIPT), run_name="__main__")
        self.output = stdout.getvalue().lower()
        self.assertEqual(end.exception.code, expected, stderr.getvalue())
        self.assertNotIn("SDK test", stdout.getvalue() + stderr.getvalue())
        self.assertNotIn(TEXT, stdout.getvalue() + stderr.getvalue())
        if expected:
            self.assertEqual(stdout.getvalue(), "")
            self.assertTrue(stderr.getvalue())
        else:
            self.assertEqual(stderr.getvalue(), "")
            self.assertIn("2.3.0", stdout.getvalue())
            self.assertIn("2025-06-18", stdout.getvalue())


class IntegrationTests(Fixture):
    def test_single_session_and_exact_requests(self):
        self.invoke(0)
        self.sdk.StdioServerParameters.assert_called_once_with(
            command=self.paths[0], args=self.paths[1:], env={}
        )
        self.session.initialize.assert_awaited_once()
        self.session.list_tools.assert_awaited_once()
        hit = {"query": "orchid", "scope": "repository"}
        self.assertEqual(
            self.session.call_tool.await_args_list,
            [
                call("context_query", arguments=a)
                for a in [
                    hit,
                    dict(hit, query="NoSuchIdentifierQWZT99"),
                    dict(hit, query="zinnia"),
                    {"query": "orchid", "source_ids": ["hidden"]},
                    dict(hit, source_ids=["id20"]),
                    hit,
                ]
            ],
        )
        self.sdk.stdio_client.return_value.__aexit__.assert_awaited_once()
        self.clock.fail_after.assert_called_once_with(20)
        self.assertEqual(self.scope.deadline, 15)

    def test_no_implicit_scope_or_browser_grant(self):
        self.invoke(paths=[])
        self.invoke(paths=["node", *self.paths[1:]])
        browser = self.catalog.with_name("browser catalog.json")
        browser.write_bytes(self.catalog.read_bytes())
        Path(str(browser) + ".keywords").write_bytes(b"index")
        self.invoke(paths=[*self.paths[:2], str(browser)])
        self.grant["keywordIndex"] = "f" * 64
        self.invoke()
        self.grant["keywordIndex"] = sha256(b"index").hexdigest()
        self.sources["id0"]["commit"] = "f" * 40
        self.invoke()
        self.sources["id0"]["commit"] = PIN
        self.sources["id0"]["path"] = "outside.md"
        self.invoke()
        self.sources.pop("id0")
        self.invoke()
        self.sdk.stdio_client.assert_not_called()

    def test_original_and_cli_are_independent_controls(self):
        self.blob = BLOB.replace(b"\r", b" ")
        self.invoke()
        self.blob = BLOB
        self.cli = MISS
        self.invoke()
        self.sdk.stdio_client.assert_not_called()

    def test_refuse_incompatible_discovery(self):
        self.hello.protocol_version = "old"
        self.invoke()
        self.session.list_tools.assert_not_awaited()
        self.hello.protocol_version = "2025-06-18"
        self.hello.capabilities.tools = None
        self.invoke()
        self.hello.capabilities.tools = Record()
        self.listing.tools.append(self.tool)
        self.invoke()
        self.listing.tools.pop()
        self.tool.annotations.read_only_hint = False
        self.invoke()
        self.tool.annotations.read_only_hint = True
        self.props["scope"]["const"] = "other"
        self.invoke()
        self.props["scope"]["const"] = "repository"
        self.props["source_ids"]["items"]["enum"].append("extra")
        self.invoke()
        self.session.call_tool.assert_not_awaited()

    def test_shifted_citation_even_if_cli_agrees(self):
        self.cli = dict(EXPECTED, evidence=[dict(EXPECTED["evidence"][0], line=1)])
        self.replies[0] = reply(self.cli)
        self.invoke()

    def test_stale_data_errors_and_mismatched_text(self):
        for i in range(6):
            with self.subTest(i=i):
                saved = self.replies[i]
                self.replies[i] = reply(MISS if i in (0, 5) else EXPECTED)
                self.invoke()
                self.replies[i] = saved
        self.replies[3].structured_content = EXPECTED
        self.invoke()
        self.replies[3].structured_content = None
        self.replies[4].content[0].text = TEXT
        self.invoke()
        self.replies[4].content[
            0
        ].text = "Use scope repository with a keyword query and optional hybrid mode."
        self.replies[1].content[0].text = json.dumps(EXPECTED)
        self.invoke()

    def test_redacted_sdk_failure(self):
        self.session.initialize.side_effect = RuntimeError(TEXT)
        self.invoke()
        self.sdk.stdio_client.return_value.__aexit__.assert_awaited_once()

    def test_import_is_inert(self):
        with patch("subprocess.check_output") as command:
            runpy.run_path(str(SCRIPT))
        command.assert_not_called()

    def test_failure_does_not_extend_cancelled_scope(self):
        self.scope.cancel_called = True
        self.session.initialize.side_effect = RuntimeError(TEXT)
        self.invoke()
        self.assertEqual(self.scope.deadline, 30)

    def test_cancelled_scope_cannot_report_success(self):
        self.scope.cancel_called = True
        self.invoke()

    def test_schema_must_allow_the_reviewed_query(self):
        self.tool.input_schema["required"] = ["source_ids"]
        self.invoke()
        self.tool.input_schema["required"] = ["query"]
        self.props["query"]["type"] = "integer"
        self.invoke()
        self.session.call_tool.assert_not_awaited()

    def test_extra_result_data_is_refused(self):
        for obj, key in (
            (self.replies[3], "meta"),
            (self.replies[2].content[0], "meta"),
            (self.replies[4], "model_extra"),
            (self.replies[1].content[0], "annotations"),
        ):
            with self.subTest(field=key):
                setattr(obj, key, {"source": TEXT})
                self.invoke()
                delattr(obj, key)

    def test_private_bounded_pair(self):
        index = Path(str(self.catalog) + ".keywords")
        index.with_name("browser.keywords").hardlink_to(index)
        self.invoke()
        index.with_name("browser.keywords").unlink()
        with index.open("wb") as file:
            file.truncate(16 * 1024 * 1024 + 1)
        self.grant["keywordIndex"] = sha256(index.read_bytes()).hexdigest()
        self.invoke()
        self.sdk.stdio_client.assert_not_called()

    def test_no_inherited_settings(self):
        with patch.dict(
            "os.environ", {"NODE_OPTIONS": "synthetic", "GIT_DIR": "synthetic"}
        ):
            self.invoke(0)
        for invocation in self.child.call_args_list:
            self.assertNotIn(
                "NODE_OPTIONS",
                invocation.kwargs.get("env", {"NODE_OPTIONS": "unfiltered"}),
            )
            self.assertEqual(invocation.kwargs["env"]["GIT_ALLOW_PROTOCOL"], "")
            self.assertNotIn("GIT_DIR", invocation.kwargs["env"])


class Closed(Exception):
    code = -32000
    data = None
    message = "Connection closed"


class RecoveryTests(Fixture):
    def setUp(self):
        super().setUp()
        self.retry = self.catalog.parent / "retry" / self.catalog.name
        self.retry.parent.mkdir()
        self.retry_sources = {
            k: dict(v, repository=str(self.retry.parent / "checkout"))
            for k, v in self.sources.items()
        }
        self.retry.write_text(
            json.dumps(dict(self.grant, sources=self.retry_sources)), encoding="utf8"
        )
        Path(str(self.retry) + ".keywords").write_bytes(b"index")
        self.env = {
            "RAGGARD_S2_WITHDRAW": str(self.catalog),
            "RAGGARD_S2_RETRY": str(self.retry),
        }
        self.sdk.MCPError = Closed
        self.sdk.StdioServerParameters.side_effect = lambda **kwargs: Record(**kwargs)
        self.sdk.stdio_client = self.transport
        self.spawn = AsyncMock()
        self.stdio = Record(_create_platform_compatible_process=self.spawn)
        self.sessions = []
        self.events = []
        self.fault = ""
        self.case = "recovery"

    @asynccontextmanager
    async def transport(self, server, errlog):
        path = Path(server.args[-1])
        phase = len(self.sessions)
        self.sessions.append(path)
        proc = Record(
            returncode=None, stdin=AsyncMock(), wait=AsyncMock(return_value=0)
        )

        async def close():
            self.events.append("EOF")
            if self.fault == "slow EOF":
                self.clock.current_time.return_value += 6
            if self.fault == "split cleanup":
                self.clock.current_time.return_value += 4
            proc.returncode = 0

        proc.stdin.aclose.side_effect = close
        self.spawn.return_value = proc
        await self.stdio._create_platform_compatible_process()

        async def receive():
            if proc.returncode is not None and self.fault != "false disconnect":
                raise Closed()
            return Record(
                message=Record(
                    result={
                        "structuredContent": EXPECTED,
                        "content": [{"type": "text", "text": json.dumps(EXPECTED)}],
                    }
                )
            )

        stream = Record(receive=receive)

        async def initialize():
            if phase == 4:
                self.assertFalse(path.exists())
                self.assertFalse(Path(str(path) + ".keywords").exists())
                if self.fault == "late reconnect":
                    self.scope.deadline = self.clock.current_time()
                if self.fault == "wrong error":
                    raise ValueError
                if self.fault != "restored":
                    raise Closed()
            await stream.receive()
            return self.hello

        async def listing():
            if path.exists() or self.fault == "stale list":
                return self.listing
            return Record(
                tools=[],
                next_cursor=None,
                meta={"source": TEXT} if self.fault == "listing metadata" else None,
            )

        async def tool(name, arguments):
            self.assertEqual(name, "context_query")
            self.assertEqual(arguments, {"query": "orchid", "scope": "repository"})
            if phase < 3:
                task = asyncio.create_task(stream.receive())
                try:
                    await asyncio.shield(task)
                except asyncio.CancelledError:
                    self.events.append("cancelled")
                    if self.fault == "late success":
                        return reply(EXPECTED)
                    raise
            if not path.exists() and self.fault != "stale call":
                self.events.append("refusal")
                return refused("Source unavailable.")
            if phase == 3 and self.fault == "changed":
                path.write_bytes(b"changed")
            if phase == 5 and self.fault == "bad retry":
                return reply(MISS)
            return reply(EXPECTED)

        self.session.initialize.side_effect = initialize
        self.session.list_tools.side_effect = listing
        self.session.call_tool.side_effect = tool
        self.session.send_ping.side_effect = lambda: self.events.append("ping")
        try:
            yield stream, None
        finally:
            proc.returncode = None if self.fault == "leak" else (1 if phase == 4 else 0)
            if self.fault == "split cleanup" and phase == 2:
                self.clock.current_time.return_value += 2
            self.events.append("exit")

    def exercise(self, expected=1):
        with (
            patch.dict(os.environ, self.env),
            patch.dict(sys.modules, {"mcp.client.stdio": self.stdio}),
        ):
            self.invoke(expected)

    def test_recovery(self):
        self.exercise(0)
        self.assertEqual(self.sessions, [self.catalog] * 5 + [self.retry])
        self.assertEqual(
            self.events,
            [
                "cancelled",
                "ping",
                "exit",
                "cancelled",
                "ping",
                "exit",
                "EOF",
                "exit",
                "refusal",
                "exit",
                "exit",
                "exit",
            ],
        )
        self.assertFalse(self.catalog.exists())
        self.assertFalse(Path(str(self.catalog) + ".keywords").exists())
        self.assertTrue(self.retry.exists())
        for stage in ("cancel", "timeout", "disconnect", "withdraw", "retry"):
            self.assertIn(stage, self.output)

    def test_explicit_disposable_paths(self):
        self.env["RAGGARD_S2_WITHDRAW"] = "wrong"
        self.exercise()
        self.env["RAGGARD_S2_WITHDRAW"] = str(self.catalog)
        self.env["RAGGARD_S2_RETRY"] = str(self.catalog)
        self.exercise()
        self.assertEqual(self.sessions, [])
        self.assertTrue(self.catalog.exists())

    def test_changed_pair_is_preserved(self):
        self.fault = "changed"
        self.exercise()
        self.assertEqual(self.catalog.read_bytes(), b"changed")

    def test_bad_outcomes_do_not_pass(self):
        for fault in (
            "false disconnect",
            "late success",
            "leak",
            "stale list",
            "stale call",
            "late reconnect",
            "wrong error",
            "restored",
            "bad retry",
        ):
            with self.subTest(fault=fault):
                self.fault = fault
                self.sessions.clear()
                Path(str(self.catalog) + ".keywords").write_bytes(b"index")
                self.exercise()
                self.assertTrue(self.sessions)

    def test_withdrawn_listing_cannot_carry_data(self):
        self.fault = "listing metadata"
        self.exercise()
        self.assertEqual(len(self.sessions), 4)

    def test_only_a_real_plain_success_can_be_held(self):
        gate_type = runpy.run_path(str(SCRIPT))["ReplyGate"]
        for extra, annotation in (
            ({"isError": True}, {}),
            ({"_meta": {"source": TEXT}}, {}),
            ({}, {"annotations": TEXT}),
        ):
            result = {
                "structuredContent": EXPECTED,
                "content": [
                    {"type": "text", "text": json.dumps(EXPECTED), **annotation}
                ],
                **extra,
            }
            reader = Record(
                receive=AsyncMock(return_value=Record(message=Record(result=result)))
            )
            gate = gate_type(reader, EXPECTED)
            gate.action = "cancel"
            gate.release.set()
            with (
                self.subTest(extra=list(extra), annotation=list(annotation)),
                self.assertRaises(ValueError),
            ):
                asyncio.run(gate.read())

    def test_disconnect_cleanup_is_bounded_from_close(self):
        self.fault = "slow EOF"
        self.exercise()
        self.assertEqual(len(self.sessions), 3)

    def test_exit_cannot_reset_disconnect_budget(self):
        self.fault = "split cleanup"
        self.exercise()
        self.assertEqual(len(self.sessions), 3)
