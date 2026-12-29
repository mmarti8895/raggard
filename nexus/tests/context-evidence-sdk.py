"""Independent optional MCP SDK smoke test; disposable synthetic local catalog only.

Use the existing repository-pinned MCP client distribution in an isolated
Python 3.12 environment. No real catalog, agent profile or model is opened.
"""

import asyncio
import hashlib
import importlib.metadata
import json
import shutil
import sys
import tempfile
from pathlib import Path
from typing import Any


def checked(reply: Any) -> dict[str, Any]:
    assert not reply.is_error
    (block,) = reply.content
    assert block.type == "text"
    value = json.loads(block.text)
    assert value == reply.structured_content
    assert value["schema_version"] == "nexus-evidence/1"
    return value


def refused(reply: Any) -> None:
    assert reply.is_error
    assert reply.structured_content is None
    (block,) = reply.content
    assert block.type == "text" and block.text == "Source unavailable."


async def smoke() -> None:
    import anyio
    import mcp

    sdk_version = importlib.metadata.version("mcp")
    assert sdk_version == "2.3.0", "Use the repository-pinned SDK in isolation."
    node_path = shutil.which("node")
    assert node_path is not None
    node = str(Path(node_path).resolve(strict=True))
    script = Path(__file__).resolve().parent.parent / "stdio.mjs"
    with tempfile.TemporaryDirectory(prefix="raggard-sdk-evidence-") as directory:
        root = Path(directory)
        catalog = root / "catalog.json"
        report = root / "report.txt"
        note = root / "note.txt"
        original = b"\xc3\x89tude.\r\nOrchid recovered."
        report.write_bytes(original)
        note.write_text("Orchid scheduled for Monday.", encoding="utf-8")
        (root / "hidden.txt").write_text("Orchid hidden secret.", encoding="utf-8")
        grant = json.dumps(
            {
                "principal": "synthetic-sdk-reader",
                "sources": {"incident": "report.txt", "ticket": "note.txt"},
            }
        ).encode("utf-8")
        catalog.write_bytes(grant)
        config = mcp.StdioServerParameters(
            command=node,
            args=[str(script), str(catalog)],
            cwd=str(root),
            env={"RAGGARD_AGENT_EVIDENCE": "1", "RAGGARD_AGENT_SEMANTIC": "0"},
        )
        with anyio.fail_after(25):
            async with (
                mcp.stdio_client(config) as streams,
                mcp.ClientSession(*streams) as session,
            ):
                hello = await session.initialize()
                assert hello.protocol_version == "2025-06-18"
                tools = (await session.list_tools()).tools
                assert [tool.name for tool in tools] == [
                    "context_query",
                    "context_search",
                    "context_read",
                ]
                assert all(
                    tool.annotations and tool.annotations.read_only_hint is True
                    for tool in tools
                )
                # MCP hosts should be able to validate evidence responses from
                # the declared schema, not infer it from examples.
                from jsonschema import Draft202012Validator

                schemas = {tool.name: tool.output_schema for tool in tools[1:]}
                for schema in schemas.values():
                    assert schema is not None
                    Draft202012Validator.check_schema(schema)
                search = checked(
                    await session.call_tool(
                        "context_search", arguments={"query": "Orchid"}
                    )
                )
                search_validator = Draft202012Validator(schemas["context_search"])
                search_validator.validate(search)
                assert not search_validator.is_valid(
                    {**search, "answer": "unexpected disclosure"}
                )
                assert not search_validator.is_valid(
                    {**search, "status": "insufficient_evidence"}
                )
                assert not search_validator.is_valid(
                    {**search, "coverage": {**search["coverage"], "exhaustive": True}}
                )
                assert (
                    search["status"] == "complete"
                    and search["coverage"]["exhaustive"] is False
                )
                assert {row["source_id"] for row in search["matches"]} == {
                    "incident",
                    "ticket",
                }
                assert "Orchid recovered" not in json.dumps(search)
                handle = next(
                    row["id"]
                    for row in search["matches"]
                    if row["source_id"] == "incident"
                )
                evidence = checked(
                    await session.call_tool("context_read", arguments={"id": handle})
                )
                read_validator = Draft202012Validator(schemas["context_read"])
                read_validator.validate(evidence)
                assert not read_validator.is_valid(
                    {**evidence, "source_sha256": "not-a-hash"}
                )
                assert not read_validator.is_valid({**evidence, "start_byte": -1})
                assert evidence["id"] == handle
                assert evidence["source_sha256"] == hashlib.sha256(original).hexdigest()
                assert (
                    evidence["text"]
                    == original[evidence["start_byte"] : evidence["end_byte"]].decode(
                        "utf-8"
                    )
                    == "Orchid recovered."
                )
                assert evidence["line"] == 2
                compact = checked(
                    await session.call_tool(
                        "context_search",
                        arguments={"query": "Orchid", "include_excerpts": True},
                    )
                )
                search_validator.validate(compact)
                assert compact["disclosure"] == "exact_excerpts"
                assert "answer" not in compact and "claims" not in compact
                compact_row = next(
                    row for row in compact["matches"] if row["source_id"] == "incident"
                )
                assert (
                    compact_row["id"] == evidence["id"]
                    and compact_row["text"] == evidence["text"]
                )
                assert not search_validator.is_valid(
                    {
                        key: value
                        for key, value in compact.items()
                        if key != "disclosure"
                    }
                )
                assert not search_validator.is_valid(
                    {**search, "disclosure": "exact_excerpts"}
                )
                empty = checked(
                    await session.call_tool(
                        "context_search",
                        arguments={"query": "MissingSdkFixtureIdentifier"},
                    )
                )
                Draft202012Validator(schemas["context_search"]).validate(empty)
                assert (
                    empty["status"] == "insufficient_evidence"
                    and empty["matches"] == []
                )
                refused(
                    await session.call_tool(
                        "context_search",
                        arguments={"query": "Orchid", "source_ids": ["hidden"]},
                    )
                )
                refused(
                    await session.call_tool("context_read", arguments={"id": "0" * 64})
                )
                report.write_text("Orchid changed.", encoding="utf-8")
                refused(
                    await session.call_tool("context_read", arguments={"id": handle})
                )
                refreshed = checked(
                    await session.call_tool(
                        "context_search", arguments={"query": "Orchid"}
                    )
                )
                ticket_handle = next(
                    row["id"]
                    for row in refreshed["matches"]
                    if row["source_id"] == "ticket"
                )
                catalog.unlink()
                refused(
                    await session.call_tool(
                        "context_query",
                        arguments={"query": "Orchid", "source_ids": ["ticket"]},
                    )
                )
                catalog.write_bytes(grant)
                refused(
                    await session.call_tool(
                        "context_read", arguments={"id": ticket_handle}
                    )
                )
                assert [tool.name for tool in (await session.list_tools()).tools] == [
                    "context_query"
                ]
        print(
            f"MCP SDK {sdk_version} protocol {hello.protocol_version}: discovery, exact UTF-8 read, no-match, denied and stale handles, observed withdrawal PASS"
        )


if __name__ == "__main__":
    if len(sys.argv) != 1:
        raise SystemExit("This smoke test only creates a disposable synthetic catalog.")
    asyncio.run(smoke())
