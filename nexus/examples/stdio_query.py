"""Read one repository keyword result through an optional local MCP client."""

import asyncio
import json
import os
import re
import sys
from contextlib import redirect_stderr
from pathlib import Path, PureWindowsPath
from typing import Any, TextIO


def valid_inputs(args: list[str]) -> bool:
    if len(args) != 4:
        return False
    node, server, _ = map(Path, args[:3])
    question = args[3].strip()
    return (
        all(
            Path(s).is_absolute()
            and not s.replace("\\", "/").startswith("//")
            and "\0" not in s
            for s in args[:3]
        )
        and node.name.lower() in ("node", "node.exe")
        and server.name == "stdio.mjs"
        and bool(question)
        and not re.search(r"[\ud800-\udfff]", question)
        and len(args[3].encode("utf-16-le")) <= 1000
        and not re.fullmatch(r'"[^"]*"|`[^`]*`', question)
    )


def checked_result(reply: Any) -> str:
    (block,) = reply.content
    data = json.loads(block.text)
    if not (
        block.type == "text"
        and json.dumps(data, sort_keys=True, allow_nan=False)
        == json.dumps(reply.structured_content, sort_keys=True, allow_nan=False)
        and set(data)
        == {
            "schema_version",
            "route",
            "status",
            "answer",
            "claims",
            "evidence",
            "warnings",
        }
        and data["schema_version"] == "nexus-eval/1"
        and data["route"] == "lexical"
        and isinstance(data["evidence"], list)
        and len(data["evidence"]) <= 3
    ):
        raise ValueError
    rows = data["evidence"]
    claims = []
    for index, row in enumerate(rows, 1):
        text = row["text"]
        path = PureWindowsPath(row["git"]["path"])
        if not (
            set(row)
            == {
                "id",
                "source_id",
                "source_sha256",
                "git",
                "text",
                "reason",
                "line",
                "start_byte",
                "end_byte",
            }
            and row["id"] == f"e{index}"
            and re.fullmatch("[A-Za-z0-9_-]{1,64}", row["source_id"])
            and isinstance(row["reason"], str)
            and set(row["git"]) == {"path", "commit"}
            and path.parts
            and not path.anchor
            and ".." not in path.parts
            and re.fullmatch("[0-9a-f]{40}(?:[0-9a-f]{24})?", row["git"]["commit"])
            and re.fullmatch("[0-9a-f]{64}", row["source_sha256"])
            and all(type(row[key]) is int for key in ("line", "start_byte", "end_byte"))
            and row["line"] > 0
            and row["start_byte"] >= 0
            and text
            and row["end_byte"] == row["start_byte"] + len(text.encode("utf-8"))
        ):
            raise ValueError
        claims.append({"text": text, "evidence_ids": [row["id"]]})
    if not (
        data["status"] == ("complete" if rows else "insufficient_evidence")
        and data["answer"] == "\n".join(row["text"] for row in rows)
        and data["claims"] == claims
        and data["warnings"]
        == (
            ["Verbatim keyword matches. Relevance and factual accuracy are unverified."]
            if rows
            else ["No keyword match in the selected sources."]
        )
    ):
        raise ValueError
    return json.dumps(data, allow_nan=False)


async def read(args: list[str], sink: TextIO) -> tuple[int, str]:
    # Only the optional client environment supplies these packages.
    import anyio as clock  # type: ignore[import-not-found]
    import mcp as sdk  # type: ignore[import-not-found]

    with clock.fail_after(20) as scope:
        result = await exchange(sdk, clock, scope, args, sink)
        if clock.current_time() >= scope.deadline:
            raise TimeoutError
        return result


async def exchange(
    sdk: Any, clock: Any, scope: Any, args: list[str], sink: TextIO
) -> tuple[int, str]:
    server = sdk.StdioServerParameters(command=args[0], args=args[1:3], env={})
    async with (
        sdk.stdio_client(server, errlog=sink) as streams,
        sdk.ClientSession(*streams) as session,
    ):
        try:
            hello = await session.initialize()
            if hello.protocol_version != "2025-06-18":
                return 4, "Handshake failed. Check MCP 2025-06-18 support."
            listing = await session.list_tools()
            tools = listing.tools
            if not (
                len(tools) == 1
                and listing.next_cursor is None
                and tools[0].name == "context_query"
                and tools[0].annotations
                and tools[0].annotations.read_only_hint is True
                and tools[0]
                .input_schema.get("properties", {})
                .get("scope", {})
                .get("const")
                == "repository"
            ):
                return 4, "Check the repository tool and matching .keywords index."
            now = clock.current_time()
            if now >= scope.deadline:
                return 4, "Timed out during discovery. Check the local server."
            scope.deadline = now + 10
            reply = await session.call_tool(
                "context_query", arguments={"query": args[3], "scope": "repository"}
            )
            if clock.current_time() >= scope.deadline:
                return 4, "Timed out. Recheck access before retrying."
            if reply.is_error:
                (error,) = reply.content
                if error.text == "Source unavailable.":
                    return 3, "Selection refused. Check the approved grant."
                if error.text == "Include a subject or keyword in your question.":
                    return 2, "Include a search keyword."
                return 4, "Query failed. Check the tool and index."
            try:
                return 0, checked_result(reply)
            except (ValueError, KeyError, TypeError, AttributeError):
                return 4, "Unverified response. Check the client and catalog."
        finally:
            if not scope.cancel_called:
                scope.deadline = clock.current_time() + 5


def main(args: list[str]) -> tuple[int, str]:
    if not valid_inputs(args):
        return (
            2,
            "Usage: stdio_query.py NODE STDIO.MJS CATALOG KEYWORDS (absolute local paths)",
        )
    try:
        with open(os.devnull, "w") as sink, redirect_stderr(sink):
            return asyncio.run(read(args, sink))
    except ImportError:
        return 4, "SDK unavailable. Check the approved client environment."
    except (KeyboardInterrupt, asyncio.CancelledError):
        return 130, "Cancelled. Recheck access before retrying."
    except TimeoutError:
        return 4, "Timed out. Check the local server before retrying."
    except Exception as error:
        print(
            "Connection failed. Check the SDK version and local paths.", file=sys.stderr
        )
        raise SystemExit(4) from error


if __name__ == "__main__":
    code, message = main(sys.argv[1:])
    print(message, file=sys.stderr if code else sys.stdout)
    sys.exit(code)
