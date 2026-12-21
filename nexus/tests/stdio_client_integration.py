"""Opt-in S1 and S2 checks for the disposable, standalone 21-file Git fixture."""

import asyncio
import json
import os
import runpy
import stat
import subprocess
import sys
from contextlib import redirect_stderr
from hashlib import sha256
from importlib import import_module
from importlib.metadata import version
from pathlib import Path
from typing import Any, TextIO
from unittest.mock import patch

HIT = {"query": "orchid", "scope": "repository"}
NEXUS = Path(__file__).resolve().parents[1]
EXAMPLE = runpy.run_path(str(NEXUS / "examples" / "stdio_query.py"))
PIN = "b072a0976c97f8f3de2cd540290a2022ac79a0f1"
DOCS = [f"docs/guide-{i:02}.md" for i in range(21)]


def require(ok: bool) -> None:
    if not ok:
        raise ValueError


def bounded(path: Path, limit: int) -> bytes:
    info = path.lstat()
    require(stat.S_ISREG(info.st_mode))
    require(info.st_nlink == 1)
    require(info.st_size <= limit)
    with path.open("rb") as file:
        data = file.read(limit + 1)
    require(len(data) == info.st_size)
    return data


def original(
    node: str, catalog: Path, sink: TextIO
) -> tuple[list[str], dict[str, Any]]:
    require(catalog.name == "agent catalog.json")
    repo = catalog.parent / "checkout"
    grant = json.loads(bounded(catalog, 128 * 1024))
    ids = list(grant["sources"])
    index = Path(str(catalog) + ".keywords")
    require(
        grant
        == {
            "principal": "local-reader",
            "keywordIndex": sha256(bounded(index, 16 * 1024 * 1024)).hexdigest(),
            "sources": {
                key: {"repository": str(repo), "commit": PIN, "path": doc}
                for key, doc in zip(ids, DOCS, strict=True)
            },
        }
    )
    env = {k: os.environ[k] for k in ("PATH", "SystemRoot") if k in os.environ}
    env.update(
        GIT_CONFIG_GLOBAL="/dev/null",
        GIT_CONFIG_NOSYSTEM="1",
        GIT_TERMINAL_PROMPT="0",
        GIT_ALLOW_PROTOCOL="",
    )
    blob = subprocess.check_output(
        [
            "git",
            "--no-lazy-fetch",
            "--no-replace-objects",
            "--no-optional-locks",
            "-C",
            str(repo),
            "cat-file",
            "blob",
            PIN + ":" + DOCS[-1],
        ],
        stderr=sink,
        env=env,
        timeout=5,
    )
    require(blob == "Résumé.\r\nOrchid blooms.".encode())
    cli = json.loads(
        subprocess.check_output(
            [
                node,
                str(NEXUS / "cli.mjs"),
                "query",
                "orchid",
                "--catalog",
                str(catalog),
                "--repository",
                "--json",
            ],
            stderr=sink,
            env=env,
            timeout=10,
        )
    )
    (row,) = cli["evidence"]
    require(row["git"] == {"commit": PIN, "path": DOCS[-1]})
    require(row["source_id"] == ids[-1])
    require(row["source_sha256"] == sha256(blob).hexdigest())
    require(
        (row["line"], row["start_byte"], row["end_byte"], row["text"])
        == (2, 11, 25, blob[11:25].decode())
    )
    return ids, cli


async def discover(session: Any, ids: list[str]) -> str:
    hello = await session.initialize()
    require(hello.protocol_version == "2025-06-18")
    require(hello.capabilities.tools is not None)
    listing = await session.list_tools()
    (tool,) = listing.tools
    require(listing.next_cursor is None)
    require(tool.name == "context_query")
    require(tool.annotations.read_only_hint is True)
    require(tool.annotations.open_world_hint is False)
    schema = tool.input_schema
    props = schema["properties"]
    require(schema["type"] == "object")
    require(schema["required"] == ["query"])
    require(props["query"]["type"] == "string")
    require(props["source_ids"]["type"] == "array")
    require(schema["additionalProperties"] is False)
    require(schema["oneOf"] == [{"required": ["source_ids"]}, {"required": ["scope"]}])
    require(props["scope"]["const"] == "repository")
    require(props["retrieval"]["enum"] == ["lexical"])
    require(props["source_ids"]["items"]["enum"] == ids)

    return str(hello.protocol_version)


def no_extra(item: Any) -> None:
    require(getattr(item, "meta", None) is None)
    require(not getattr(item, "model_extra", None))


async def call(session: Any, scope: Any, clock: Any, /, **arguments: Any) -> Any:
    now = clock.current_time()
    require(now < scope.deadline)
    scope.deadline = now + 10
    result = await session.call_tool("context_query", arguments=arguments)
    require(clock.current_time() < scope.deadline)
    (block,) = result.content
    for item in (result, block):
        no_extra(item)
    require(getattr(block, "annotations", None) is None)
    return result


async def repository(
    session: Any, scope: Any, clock: Any, question: str
) -> dict[str, Any]:
    reply = await call(session, scope, clock, query=question, scope="repository")
    require(reply.is_error is False)
    return json.loads(EXAMPLE["checked_result"](reply))


def denial(reply: Any, message: str) -> None:
    require(reply.is_error is True)
    require(reply.structured_content is None)
    (block,) = reply.content
    require(block.type == "text")
    require(block.text == message)


async def check(
    session: Any, ids: list[str], cli: dict[str, Any], scope: Any, clock: Any
) -> str:
    protocol = await discover(session, ids)
    require(await repository(session, scope, clock, "orchid") == cli)
    for question in ("NoSuchIdentifierQWZT99", "zinnia"):
        require(
            (await repository(session, scope, clock, question))["status"]
            == "insufficient_evidence"
        )
    denial(
        await call(session, scope, clock, query="orchid", source_ids=["hidden"]),
        "Source unavailable.",
    )
    denial(
        await call(
            session,
            scope,
            clock,
            query="orchid",
            scope="repository",
            source_ids=[ids[-1]],
        ),
        "Use scope repository with a keyword query and optional hybrid mode.",
    )
    require(await repository(session, scope, clock, "orchid") == cli)
    return protocol


def limit_cleanup(scope: Any, clock: Any) -> None:
    if not scope.cancel_called:
        scope.deadline = clock.current_time() + 5


async def query(paths: list[str], sink: TextIO) -> str:
    sdk = import_module("mcp")
    clock = import_module("anyio")
    ids, cli = original(paths[0], Path(paths[2]), sink)
    server = sdk.StdioServerParameters(command=paths[0], args=paths[1:], env={})
    with clock.fail_after(20) as scope:
        async with (
            sdk.stdio_client(server, errlog=sink) as streams,
            sdk.ClientSession(*streams) as session,
        ):
            try:
                protocol = await check(session, ids, cli, scope, clock)
            finally:
                limit_cleanup(scope, clock)
        require(clock.current_time() < scope.deadline)
        require(not scope.cancel_called)
        return protocol


def closed(error: Any) -> None:
    require(error.code == -32000)
    require(error.message == "Connection closed")
    require(error.data is None)


class ReplyGate:
    """Hold the first tool reply between the SDK transport and its dispatcher."""

    def __init__(self, reader: Any, cli: dict[str, Any]):
        self.receive = reader.receive
        self.cli = cli
        self.held = asyncio.Event()
        self.release = asyncio.Event()
        self.action = ""

    async def read(self) -> Any:
        frame = await self.receive()
        if self.action and not self.held.is_set():
            result = frame.message.result
            require(set(result) == {"structuredContent", "content"})
            require(result["structuredContent"] == self.cli)
            (block,) = result["content"]
            require(set(block) == {"type", "text"})
            require(block["type"] == "text")
            require(json.loads(block["text"]) == self.cli)
            self.held.set()
            await self.release.wait()
            if self.action == "disconnect":
                return await self.receive()
        return frame


async def interrupt(
    session: Any,
    gate: ReplyGate,
    process: Any,
    sdk: Any,
    action: str,
    scope: Any,
    clock: Any,
) -> None:
    gate.action = action
    pending = asyncio.create_task(session.call_tool("context_query", arguments=HIT))
    try:
        await gate.held.wait()
        require(not pending.done())
        require(process.returncode is None)
        if action == "disconnect":
            scope.deadline = min(scope.deadline, clock.current_time() + 5)
            await process.stdin.aclose()
            gate.release.set()
            try:
                await pending
            except sdk.MCPError as error:
                closed(error)
                require(await process.wait() == 0)
                return
            raise ValueError
        if action == "cancel":
            pending.cancel()
            await asyncio.gather(pending, return_exceptions=True)
        else:
            outcome: object
            (outcome,) = await asyncio.gather(
                asyncio.wait_for(pending, timeout=0), return_exceptions=True
            )
            require(isinstance(outcome, asyncio.TimeoutError))
        require(pending.cancelled())
        gate.release.set()
        await session.send_ping()
    finally:
        gate.release.set()
        pending.cancel()
        await asyncio.gather(pending, return_exceptions=True)


def fingerprint(catalog: Path) -> tuple[Any, ...]:
    pair = (catalog, Path(str(catalog) + ".keywords"))
    return tuple(
        (p.stat().st_dev, p.stat().st_ino, sha256(bounded(p, limit)).digest())
        for p, limit in zip(pair, (128 * 1024, 16 * 1024 * 1024), strict=True)
    )


def absent(catalog: Path) -> None:
    require(not os.path.lexists(catalog))
    require(not os.path.lexists(str(catalog) + ".keywords"))


async def recover(paths: list[str], sink: TextIO) -> str:
    node, server, filename = paths
    catalog = Path(filename)
    require(os.environ.get("RAGGARD_S2_WITHDRAW") == filename)
    retry = Path(os.environ["RAGGARD_S2_RETRY"])
    require(EXAMPLE["valid_inputs"]([node, server, str(retry), "orchid"]))
    require(catalog.resolve(strict=True) == catalog)
    require(retry.resolve(strict=True) == retry)
    require(not retry.samefile(catalog))
    mark = fingerprint(catalog)
    ids, cli = original(node, catalog, sink)
    require(original(node, retry, sink) == (ids, cli))
    retry_mark = fingerprint(retry)
    sdk = import_module("mcp")
    clock = import_module("anyio")
    stdio = import_module("mcp.client.stdio")
    spawn = stdio._create_platform_compatible_process
    children: list[Any] = []

    async def capture(**kwargs: Any) -> Any:
        child = await spawn(**kwargs)
        children.append(child)
        return child

    async def exercise(
        action: str, session: Any, gate: ReplyGate, process: Any, scope: Any
    ) -> None:
        if action == "reconnect":
            try:
                await session.initialize()
            except sdk.MCPError as error:
                closed(error)
                return
            raise ValueError
        await discover(session, ids)
        require(clock.current_time() < scope.deadline)
        scope.deadline = clock.current_time() + 10
        if action in ("cancel", "timeout", "disconnect"):
            await interrupt(session, gate, process, sdk, action, scope, clock)
            require(clock.current_time() < scope.deadline)
            return
        require(await repository(session, scope, clock, "orchid") == cli)
        if action == "withdraw":
            require(fingerprint(catalog) == mark)
            catalog.unlink()
            Path(filename + ".keywords").unlink()
            listing = await session.list_tools()
            no_extra(listing)
            require(listing.tools == [])
            require(listing.next_cursor is None)
            denial(await call(session, scope, clock, **HIT), "Source unavailable.")

    async def attempt(action: str, target: Path) -> None:
        params = sdk.StdioServerParameters(
            command=node, args=[server, str(target)], env={}
        )
        children.clear()
        with (
            clock.fail_after(20) as scope,
            patch.object(stdio, "_create_platform_compatible_process", capture),
        ):
            async with sdk.stdio_client(params, errlog=sink) as (reader, writer):
                (process,) = children
                gate = ReplyGate(reader, cli)
                with patch.object(reader, "receive", gate.read):
                    async with sdk.ClientSession(reader, writer) as session:
                        try:
                            await exercise(action, session, gate, process, scope)
                            require(clock.current_time() < scope.deadline)
                        finally:
                            if action == "disconnect":
                                scope.deadline = min(
                                    scope.deadline, clock.current_time() + 5
                                )
                            else:
                                limit_cleanup(scope, clock)
            require(clock.current_time() < scope.deadline)
            require(not scope.cancel_called)
            require(process.returncode is not None)
            require((process.returncode != 0) == (action == "reconnect"))

    for action in ("cancel", "timeout", "disconnect", "withdraw"):
        require(fingerprint(catalog) == mark)
        await attempt(action, catalog)
    absent(catalog)
    await attempt("reconnect", catalog)
    absent(catalog)
    require(fingerprint(retry) == retry_mark)
    require(original(node, retry, sink) == (ids, cli))
    await attempt("retry", retry)
    absent(catalog)
    require(fingerprint(retry) == retry_mark)
    return "cancel timeout disconnect withdrawal refusal reconnect denied fresh retry | six exits PASS"


def main(args: list[str]) -> int:
    try:
        with open(os.devnull, "w") as sink, redirect_stderr(sink):
            require(args[:2] in (["--case", "query"], ["--case", "recovery"]))
            paths = args[2:]
            require(EXAMPLE["valid_inputs"]([*paths, "orchid"]))
            client = version("mcp")
            if args[1] == "recovery":
                outcome = asyncio.run(recover(paths, sink))
                protocol = "2025-06-18"
            else:
                protocol = asyncio.run(query(paths, sink))
                outcome = "hit, two misses, two refusals, repeat hit PASS"
    except Exception as error:
        print(
            "SDK check failed. Check the approved fixture, SDK and tool responses.",
            file=sys.stderr,
        )
        raise SystemExit(1) from error
    print(f"MCP {client} protocol {protocol} context_query | {outcome}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
