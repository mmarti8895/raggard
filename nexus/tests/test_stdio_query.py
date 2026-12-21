"""Offline process boundary checks. No SDK or live catalog required."""

import asyncio
import io
import json
import runpy
import sys
import unittest
from contextlib import nullcontext, redirect_stderr, redirect_stdout
from pathlib import Path
from types import SimpleNamespace as Record
from unittest.mock import AsyncMock, Mock, patch

EXAMPLE = Path(__file__).resolve().parents[1] / "examples" / "stdio_query.py"
ROOT = EXAMPLE.parent / "private example"
ARGS = [str(ROOT / name) for name in ("node", "stdio.mjs", "agent catalog.json")] + [
    "café"
]
MISS = {
    "schema_version": "nexus-eval/1",
    "route": "lexical",
    "status": "insufficient_evidence",
    "answer": "",
    "claims": [],
    "evidence": [],
    "warnings": ["No keyword match in the selected sources."],
}
GIT = {"commit": "b" * 40, "path": "docs/file.md"}
ROW = {
    "id": "e1",
    "source_id": "doc",
    "source_sha256": "a" * 64,
    "line": 2,
    "start_byte": 11,
    "end_byte": 16,
    "text": "café",
    "reason": "Matched café",
    "git": GIT,
}
HIT = dict(
    MISS,
    status="complete",
    answer="café",
    evidence=[ROW],
    claims=[{"text": "café", "evidence_ids": ["e1"]}],
    warnings=[
        "Verbatim keyword matches. Relevance and factual accuracy are unverified."
    ],
)


def reply(value):
    return Record(
        content=[Record(type="text", text=json.dumps(value))],
        structured_content=value,
        is_error=False,
    )


class StdioQueryTests(unittest.TestCase):
    def setUp(self):
        self.tool = Record(
            name="context_query",
            annotations=Record(read_only_hint=True),
            input_schema={"properties": {"scope": {"const": "repository"}}},
        )
        self.session = AsyncMock()
        self.session.initialize.return_value = Record(protocol_version="2025-06-18")
        self.session.list_tools.return_value = Record(
            tools=[self.tool], next_cursor=None
        )
        self.session.call_tool.return_value = reply(HIT)
        self.transport = AsyncMock()
        self.transport.__aenter__.return_value = ("in", "out")
        self.client = AsyncMock()
        self.client.__aenter__.return_value = self.session
        self.sdk = Mock()
        self.sdk.stdio_client.return_value = self.transport
        self.sdk.ClientSession.return_value = self.client
        self.clock = Mock()
        self.clock.current_time.return_value = 100
        self.scope = Record(deadline=120, cancel_called=False)
        self.clock.fail_after.return_value = nullcontext(self.scope)

    def invoke(self, expected, *args, message="", sdk=True):
        stdout, stderr = io.StringIO(), io.StringIO()
        modules = {"mcp": self.sdk if sdk else None, "anyio": self.clock}
        with (
            patch.dict(sys.modules, modules),
            patch.object(sys, "argv", [str(EXAMPLE), *(args or ARGS)]),
            redirect_stdout(stdout),
            redirect_stderr(stderr),
            self.assertRaises(SystemExit) as stopped,
        ):
            runpy.run_path(str(EXAMPLE), run_name="__main__")
        self.assertEqual(stopped.exception.code, expected, stderr.getvalue())
        if expected:
            self.assertEqual(stdout.getvalue(), "")
            self.assertEqual(len(stderr.getvalue().splitlines()), 1)
            self.assertNotIn("private", stderr.getvalue())
            self.assertRegex(stderr.getvalue(), message)
        else:
            self.assertEqual(stderr.getvalue(), "")
            self.assertEqual(len(stdout.getvalue().splitlines()), 1)
            return json.loads(stdout.getvalue())

    def test_closed_world_arguments(self):
        for args in (
            [ARGS[0]],
            ["node", *ARGS[1:]],
            [ARGS[0], "https://private", *ARGS[2:]],
            [*ARGS[:2], r"\\private\share\catalog", "ok"],
            [*ARGS[:2], "relative.json", "ok"],
            [*ARGS[:3], " "],
            [*ARGS[:3], '"exact"'],
            [*ARGS[:3], "😀" * 251],
            [str(ROOT / "shell"), *ARGS[1:]],
            [ARGS[0], str(ROOT / "other.mjs"), *ARGS[2:]],
        ):
            with self.subTest(args=args):
                self.invoke(2, *args, message="Usage")
        self.sdk.stdio_client.assert_not_called()

    def test_optional_sdk(self):
        self.invoke(4, sdk=False, message="SDK")

    def test_import_without_client(self):
        with patch.dict(sys.modules, {"mcp": None, "anyio": None}):
            self.assertTrue(callable(runpy.run_path(str(EXAMPLE))["main"]))

    def test_late_answer_is_discarded(self):
        async def late(*args, **kwargs):
            self.clock.current_time.return_value = 111
            return reply(HIT)

        self.session.call_tool.side_effect = late
        self.invoke(4, message="ime")
        self.transport.__aexit__.assert_awaited_once()

    def test_one_scoped_read_and_release(self):
        async def answer(*args, **kwargs):
            self.assertEqual(self.scope.deadline, 110)
            return reply(HIT)

        self.session.call_tool.side_effect = answer
        self.assertEqual(self.invoke(0), HIT)
        self.sdk.StdioServerParameters.assert_called_once_with(
            command=ARGS[0], args=ARGS[1:3], env={}
        )
        self.sdk.ClientSession.assert_called_once_with("in", "out")
        self.session.call_tool.assert_awaited_once_with(
            "context_query", arguments={"query": "café", "scope": "repository"}
        )
        self.clock.fail_after.assert_called_once_with(20)
        self.assertEqual(self.scope.deadline, 105)
        self.transport.__aexit__.assert_awaited_once()
        self.client.__aexit__.assert_awaited_once()

    def test_lexical_miss(self):
        self.session.call_tool.return_value = reply(MISS)
        self.assertEqual(self.invoke(0), MISS)

    def test_tool_errors_do_not_echo_payloads(self):
        for text, code, message in [
            ("Source unavailable.", 3, "grant"),
            ("Include a subject or keyword in your question.", 2, "keyword"),
            ("private", 4, "tool"),
        ]:
            with self.subTest(text=text):
                self.session.call_tool.return_value = Record(
                    is_error=True, content=[Record(type="text", text=text)]
                )
                self.invoke(code, message=message)

    def test_expired_discovery_never_sends_query(self):
        self.clock.current_time.return_value = 121
        self.invoke(4, message="ime")
        self.session.call_tool.assert_not_awaited()

    def test_wrong_protocol(self):
        self.session.initialize.return_value = Record(protocol_version="unknown")
        self.invoke(4, message="2025-06-18")
        self.session.list_tools.assert_not_awaited()
        self.session.call_tool.assert_not_awaited()

    def test_unsupported_tool_list(self):
        for tools in (
            [],
            [self.tool, self.tool],
            [Record(name="other")],
            [Record(name="context_query", annotations=None)],
            [
                Record(
                    name="context_query",
                    annotations=Record(read_only_hint=True),
                    input_schema={},
                )
            ],
        ):
            self.session.list_tools.return_value = Record(tools=tools, next_cursor=None)
            self.invoke(4, message="repository")
        self.session.call_tool.assert_not_awaited()

    def test_no_unverified_output(self):
        mismatch = reply(MISS)
        mismatch.structured_content = HIT
        wrong_type = reply(dict(HIT, evidence=[dict(ROW, line=1)]))
        wrong_type.structured_content = dict(HIT, evidence=[dict(ROW, line=True)])
        empty = reply(HIT)
        empty.content = []
        for bad in (
            empty,
            mismatch,
            wrong_type,
            reply({}),
            reply(dict(HIT, answer="private")),
            reply(dict(HIT, evidence=[])),
            reply(dict(HIT, claims=[])),
            reply(dict(HIT, route="hybrid")),
            reply(dict(MISS, answer="private")),
            reply(dict(HIT, evidence=[dict(ROW, end_byte=15)])),
            reply(dict(HIT, warnings=[])),
            reply(dict(HIT, unexpected="private")),
            reply(dict(HIT, evidence=[dict(ROW, line=True)])),
            reply(dict(HIT, evidence=[dict(ROW, source_id=["private"])])),
            reply(dict(HIT, evidence=[dict(ROW, source_id="/private/file")])),
            reply(
                dict(
                    HIT,
                    evidence=[dict(ROW, git=dict(GIT, path="/private/file"))],
                )
            ),
            reply(dict(HIT, evidence=[dict(ROW, git={})])),
        ):
            with self.subTest(response=bad):
                self.session.call_tool.return_value = bad
                self.invoke(4, message="response")

    def test_interruption(self):
        for error, code, message in [
            (asyncio.CancelledError(), 130, "ancel"),
            (TimeoutError(), 4, "ime"),
            (EOFError("private"), 4, "onnect"),
        ]:
            self.session.call_tool.side_effect = error
            self.invoke(code, message=message)
        self.assertEqual(self.transport.__aexit__.await_count, 3)
        self.assertEqual(self.session.call_tool.await_count, 3)

    def test_failed_cleanup_suppresses_success(self):
        self.transport.__aexit__.side_effect = OSError("private")
        self.invoke(4, message="onnect")

    def test_cleanup_keeps_expired_deadline(self):
        async def timeout(*args, **kwargs):
            self.scope.cancel_called = True
            raise TimeoutError

        self.session.call_tool.side_effect = timeout
        self.invoke(4, message="ime")
        self.assertEqual(self.scope.deadline, 110)

    def test_late_cleanup_suppresses_success(self):
        async def slow_exit(*args):
            self.clock.current_time.return_value = 106

        self.transport.__aexit__.side_effect = slow_exit
        self.invoke(4, message="ime")
