"""Contract checks for the local Nexus Python adapter."""

import io
import json
import os
import runpy
import sys
import unittest
from contextlib import redirect_stderr, redirect_stdout
from http.client import BadStatusLine
from pathlib import Path
from unittest.mock import patch

from nexus_eval import NexusError, main, query

TOKEN = "synthetic-nexus-token_" * 2
MAX_RESPONSE = 4 * 1024 * 1024


class QueryTests(unittest.TestCase):
    def setUp(self) -> None:
        env = patch.dict(os.environ, {"NEXUS_EVAL_TOKEN": TOKEN})
        env.start()
        self.addCleanup(env.stop)
        transport = patch("nexus_eval.HTTPConnection", autospec=True)
        self.connection = transport.start()
        self.addCleanup(transport.stop)
        self.client = self.connection.return_value
        self.response = self.client.getresponse.return_value
        self.response.status = 200

    def invoke(self, raw: bytes, status: int, *args: str) -> str:
        stdout, stderr = io.StringIO(), io.StringIO()
        with redirect_stdout(stdout), redirect_stderr(stderr):
            self.assertEqual(
                main(list(args or ("query", "--port", "8877")), io.BytesIO(raw)), status
            )
        self.assertNotIn(TOKEN, stderr.getvalue())
        self.assertNotIn("private", stderr.getvalue())
        self.assertEqual(bool(stderr.getvalue()), status != 0)
        self.assertEqual(bool(stdout.getvalue()), status == 0)
        return stdout.getvalue()

    def test_cli_mixed(self) -> None:
        expected = {"answer": "Café", "evidence": [{"id": "1"}]}
        self.response.read.return_value = json.dumps(expected).encode()
        for method in ("lexical", "vector", "hybrid"):
            request = {
                "query": "Café",
                "source_ids": ["repo", "docs"],
                "retrieval": method,
            }
            out = self.invoke(
                json.dumps(request, ensure_ascii=False).encode().ljust(16384), 0
            )
            self.assertEqual(json.loads(out), expected)
            self.assertEqual(
                json.loads(self.client.request.call_args.kwargs["body"]), request
            )
            self.assertEqual(self.connection.call_args.args, ("127.0.0.1", 8877))

    def test_cli_invalid(self) -> None:
        base = {"query": "q", "source_ids": ["a"]}
        for args in (
            ("query",),
            ("query", "--port", "65536"),
            ("query", "--port", "0"),
            ("query", "--port", "private"),
            ("other", "--port", "80"),
        ):
            self.invoke(json.dumps(base).encode(), 2, *args)
        for extra in (
            {"port": 80},
            {"bearer": TOKEN},
            {"token": TOKEN},
            {"scope": None},
            {"source_ids": ["a", "a"]},
            {"query": " "},
            {"query": "\ud800"},
            {"query": "🌍" * 251},
            {"retrieval": "unknown"},
            {"retrieval": "vector", "navigation": "call"},
            {"retrieval": "vector", "mode": "hybrid"},
            {"retrieval": True},
        ):
            self.invoke(json.dumps(base | extra).encode(), 2)
        for raw in (
            b"\xff",
            b"[]",
            b"{}",
            b"[" * 1400 + b"]" * 1400,
            b"{",
            b'{"query":"private","query":"b","source_ids":["a"]}',
            b'{"query":"a","scope":"repository","retrieval":"vector"}',
            json.dumps(base).encode().ljust(16385),
        ):
            self.invoke(raw, 2)
        self.connection.assert_not_called()

    def test_cli_errors(self) -> None:
        request = b'{"query":"private","source_ids":["a"]}'
        for code, status in ((401, 3), (403, 3), (404, 3), (422, 2), (503, 4)):
            self.response.status = code
            self.invoke(request, status)
        self.client.getresponse.side_effect = TimeoutError(TOKEN)
        self.invoke(request, 4)
        del os.environ["NEXUS_EVAL_TOKEN"]
        self.invoke(request, 3)

    def test_bounded_read(self) -> None:
        stream = io.BytesIO(b" " * 65536)
        with redirect_stderr(io.StringIO()):
            self.assertEqual(main(["query", "--port", "8767"], stream), 2)
        self.assertEqual(stream.tell(), 16385)
        self.connection.assert_not_called()

    def test_io_failure_and_invalid_server_data(self) -> None:
        with (
            patch.object(io, "BytesIO", autospec=True) as stream,
            redirect_stderr(io.StringIO()) as errors,
        ):
            stream.return_value.read.side_effect = OSError(TOKEN)
            self.assertEqual(main(["query", "--port", "8767"], stream.return_value), 4)
            self.assertNotIn(TOKEN, errors.getvalue())
        for invalid in (b'{"private":NaN}', b'{"private":1,"private":2}'):
            self.response.read.return_value = invalid
            self.invoke(b'{"query":"q","source_ids":["a"]}', 4)
        del os.environ["NEXUS_EVAL_TOKEN"]
        self.invoke(b'{"query":"q"}', 2)

    def test_entrypoint(self) -> None:
        with (
            patch.object(sys, "argv", ["nexus_eval.py"]),
            patch.object(sys, "stdin", io.TextIOWrapper(io.BytesIO())),
            redirect_stderr(io.StringIO()),
            self.assertRaises(SystemExit) as exit_code,
        ):
            runpy.run_path(
                str(Path(__file__).resolve().parents[1] / "nexus_eval.py"),
                run_name="__main__",
            )
        self.assertEqual(exit_code.exception.code, 2)

    def test_exact_request_and_result(self) -> None:
        result = {"status": "complete", "answer": "Café", "evidence": [{"line": 2}]}
        self.response.read.return_value = json.dumps(result).encode()
        self.assertEqual(query("Café?", ["guide"]), result)
        self.connection.assert_called_once_with("127.0.0.1", 8767, timeout=5)
        self.response.close.assert_called_once_with()
        self.client.request.assert_called_once()
        args, kwargs = self.client.request.call_args
        self.assertEqual(args, ("POST", "/eval/v1/query"))
        self.assertEqual(
            json.loads(kwargs["body"]), {"query": "Café?", "source_ids": ["guide"]}
        )
        self.assertEqual(
            kwargs["headers"],
            {
                "Host": "127.0.0.1:8767",
                "Content-Type": "application/json",
                "Authorization": f"Bearer {TOKEN}",
            },
        )
        self.response.read.assert_called_once_with(MAX_RESPONSE + 1)
        self.client.close.assert_called_once_with()

    def test_repository_scope_sends_only_the_question_and_selector(self) -> None:
        self.response.read.return_value = b'{"status":"complete"}'
        self.assertEqual(query("orchid", scope="repository")["status"], "complete")
        self.assertEqual(
            json.loads(self.client.request.call_args.kwargs["body"]),
            {"query": "orchid", "scope": "repository"},
        )

    def test_hybrid_is_explicit_and_repository_only(self) -> None:
        self.response.read.return_value = b'{"route":"hybrid"}'
        for mode, scope in [("hybrid", None), ("unknown", "repository")]:
            with self.assertRaises(NexusError) as error:
                query("vehicle", scope=scope, mode=mode)
            self.assertEqual(error.exception.status, 422)
        self.connection.assert_not_called()
        result = query("vehicle", scope="repository", mode="hybrid")
        self.assertEqual(result["route"], "hybrid")
        self.assertEqual(
            json.loads(self.client.request.call_args.kwargs["body"]),
            {"query": "vehicle", "scope": "repository", "mode": "hybrid"},
        )

    def test_invalid_scope_cannot_broaden_a_selection(self) -> None:
        cases: list[tuple[str | None, list[str] | None, str | None]] = [
            (None, None, None),
            ("all", None, None),
            ("repository", [], None),
            ("repository", ["guide"], None),
            ("repository", None, "call"),
        ]
        for scope, ids, navigation in cases:
            with self.assertRaises(NexusError) as error:
                query("orchid", ids, scope=scope, navigation=navigation)
            self.assertEqual(error.exception.status, 422)
        self.connection.assert_not_called()

    def test_navigation_is_optional_and_passes_supported_roles(self) -> None:
        self.response.read.return_value = b'{"route":"code_navigation"}'
        for role in ("definition", "call", "reference"):
            result = query("findItem", ["code"], navigation=role)
            self.assertEqual(result["route"], "code_navigation")
            body = json.loads(self.client.request.call_args.kwargs["body"])
            self.assertEqual(
                body, {"query": "findItem", "source_ids": ["code"], "navigation": role}
            )

    def test_invalid_navigation_makes_no_request(self) -> None:
        with self.assertRaises(NexusError) as error:
            query("findItem", ["code"], navigation="unknown")
        self.assertEqual(error.exception.status, 422)
        self.connection.assert_not_called()

    def test_limit_is_inclusive_and_port_is_configurable(self) -> None:
        self.response.read.return_value = b"{}" + b" " * (MAX_RESPONSE - 2)
        self.assertEqual(query("Question?", ["file"], port=12345), {})
        self.connection.assert_called_once_with("127.0.0.1", 12345, timeout=5)

    def test_default_http_port_retains_explicit_host(self) -> None:
        self.response.read.return_value = b"{}"
        query("Question?", ["file"], port=80)
        headers = self.client.request.call_args.kwargs["headers"]
        self.assertEqual(headers["Host"], "127.0.0.1:80")

    def test_invalid_sizes_never_encode_or_connect(self) -> None:
        with patch("nexus_eval.json.dumps") as encode:
            for question, ids in [
                ("x" * 501, ["file"]),
                ("x", ["file"] * 21),
                ("x", []),
                ("x", ["x" * 65]),
                ("x", ["\U0001f30d" * 64] * 20),
            ]:
                with self.assertRaises(NexusError) as error:
                    query(question, ids)
                self.assertEqual(error.exception.status, 422)
            encode.assert_not_called()
        self.connection.assert_not_called()

    def test_missing_and_invalid_tokens_make_no_request(self) -> None:
        for token in ("", "x" * 31, "x" * 129, TOKEN + "\n", TOKEN + " "):
            os.environ["NEXUS_EVAL_TOKEN"] = token
            with self.assertRaises(NexusError) as error:
                query("Question?", ["file"])
            self.assertEqual(error.exception.status, 0)
            self.assertNotIn(TOKEN, str(error.exception))
        del os.environ["NEXUS_EVAL_TOKEN"]
        with self.assertRaises(NexusError):
            query("Question?", ["file"])
        self.connection.assert_not_called()

    def test_invalid_ports_make_no_request(self) -> None:
        for port in (True, 0, -1, 65536):
            with self.assertRaises(NexusError):
                query("Question?", ["file"], port=port)
        self.connection.assert_not_called()

    def test_http_failures_hide_body_and_never_redirect(self) -> None:
        self.response.read.return_value = json.dumps({"error": TOKEN}).encode()
        for status in (301, 401, 404, 422, 503):
            self.response.status = status
            self.client.reset_mock()
            with self.assertRaises(NexusError) as error:
                query("Question?", ["file"])
            self.assertEqual(error.exception.status, status)
            self.assertNotIn(TOKEN, str(error.exception))
            self.response.close.assert_called_once_with()
            self.client.request.assert_called_once()
            self.client.close.assert_called_once_with()

    def test_connection_failures_close_without_exposing_details(self) -> None:
        for failure in (TimeoutError(TOKEN), BadStatusLine(TOKEN)):
            self.client.reset_mock()
            self.client.getresponse.side_effect = failure
            with self.assertRaises(NexusError) as error:
                query("Question?", ["file"])
            self.assertEqual(error.exception.status, 0)
            self.assertNotIn(TOKEN, str(error.exception))
            self.client.close.assert_called_once_with()

    def test_invalid_responses(self) -> None:
        for body in (b"{}" + b" " * MAX_RESPONSE, b"[]", b"invalid", b"\xff"):
            self.client.reset_mock()
            self.response.read.return_value = body
            with self.assertRaises(NexusError) as error:
                query("Question?", ["file"])
            self.assertEqual(error.exception.status, 0)
            self.client.close.assert_called_once_with()
