"""Optional real Hermes host smoke: synthetic local stdio, no model or installer.

Run only with an isolated Linux network namespace and the reviewed, frozen
Hermes release environment described in the local evidence pilot guide. A
new private fixture, HOME and HERMES_HOME are created for each invocation.
"""

from __future__ import annotations

import argparse
import hashlib
import importlib.metadata
import importlib.util
import json
import os
import stat
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Any

HERMES_COMMIT = "d8778557d325ba4ad5c7da02ec9717c7e7b72e66"
HERMES_LOCK = "82157d14896c0cbef8887584ad78fc2972513415ea4abfb7d3c5778e9714e695"
SERVER = "raggard_pilot"
PREFIX = f"mcp__{SERVER}__"


def interfaces() -> set[str]:
    return {
        line.split(":", 1)[0].strip()
        for line in Path("/proc/net/dev").read_text().splitlines()[2:]
    }


def private_directory(path: Path) -> Path:
    if not path.is_absolute() or path.is_symlink():
        raise ValueError("Specify an absolute, private, disposable scratch directory.")
    info = path.stat()
    if (
        not stat.S_ISDIR(info.st_mode)
        or info.st_uid != os.getuid()
        or stat.S_IMODE(info.st_mode) & 0o077
    ):
        raise ValueError("Scratch directory must be owner-only and owned by this user.")
    return path.resolve(strict=True)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--hermes-checkout", type=Path, required=True)
    parser.add_argument("--node", type=Path, required=True)
    parser.add_argument("--scratch-dir", type=Path, required=True)
    args = parser.parse_args()
    if not sys.flags.isolated or sys.flags.optimize or sys.prefix == sys.base_prefix:
        parser.error("Use the reviewed Hermes venv's Python with -I -B, not -O.")
    if (
        sys.platform != "linux"
        or interfaces() != {"lo"}
        or Path("/proc/1/comm").read_text().strip() != "bwrap"
    ):
        parser.error(
            "Use the disposable Linux loopback-only network and bwrap PID namespace."
        )
    if sys.version_info[:2] != (3, 14):
        parser.error(
            "Use the pinned Hermes release's supported Python 3.14 environment."
        )
    if not args.hermes_checkout.is_absolute() or not args.node.is_absolute():
        parser.error("Supply the absolute reviewed Hermes checkout and Node path.")
    scratch = private_directory(args.scratch_dir)
    hermes_root = args.hermes_checkout.resolve(strict=True)
    node = args.node.resolve(strict=True)
    if not node.is_file() or not os.access(node, os.X_OK):
        parser.error("Node must be a trusted executable.")
    script = Path(__file__).resolve().parent.parent / "stdio.mjs"
    if not script.is_file():
        parser.error("Run from a trusted Raggard source checkout.")

    with tempfile.TemporaryDirectory(prefix="raggard-hermes-", dir=scratch) as work:
        base = Path(work)
        paths = {
            key: str(base / name)
            for key, name in {
                "HOME": "home",
                "HERMES_HOME": "hermes-home",
                "XDG_CONFIG_HOME": "config",
                "XDG_CACHE_HOME": "cache",
                "XDG_DATA_HOME": "data",
                "XDG_STATE_HOME": "state",
                "TMPDIR": "tmp",
            }.items()
        }
        for path in paths.values():
            Path(path).mkdir(mode=0o700)
        # Never inherit operator credentials, model/provider variables or config paths.
        os.environ.clear()
        os.environ.update(
            paths,
            PATH=os.pathsep.join(
                [str(Path(sys.executable).parent), str(node.parent), "/usr/bin", "/bin"]
            ),
            LANG="C.UTF-8",
            UV_OFFLINE="1",
            PYTHONDONTWRITEBYTECODE="1",
        )
        fixture = base / "fixture"
        fixture.mkdir(mode=0o700)
        os.chdir(fixture)
        # Verify the already installed host matches the reviewed release source.
        commit = subprocess.check_output(
            ["git", "-C", str(hermes_root), "rev-parse", "HEAD"],
            text=True,
            timeout=10,
        ).strip()
        assert commit == HERMES_COMMIT, "Use the reviewed Hermes release commit."
        assert not subprocess.check_output(
            ["git", "-C", str(hermes_root), "status", "--porcelain"],
            text=True,
            timeout=10,
        ).strip(), "Hermes checkout must be clean."
        assert (
            hashlib.sha256((hermes_root / "uv.lock").read_bytes()).hexdigest()
            == HERMES_LOCK
        )
        spec = importlib.util.find_spec("hermes_cli")
        assert spec is not None and spec.origin is not None
        assert Path(spec.origin).resolve().is_relative_to(hermes_root)
        assert importlib.metadata.version("mcp") == "2.3.0"
        node_version = subprocess.check_output(
            [str(node), "--version"], text=True, timeout=10
        ).strip()
        assert int(node_version.removeprefix("v").split(".")[0]) >= 24
        cli = Path(sys.executable).parent / "hermes"
        assert cli.is_file(), "The official Hermes CLI entrypoint is required."
        print(
            f"Pinned Hermes v1.1.2 {commit[:12]}, Python {sys.version.split()[0]}, Node {node_version}",
            flush=True,
        )
        print("Loopback-only network namespace, clean ephemeral HOME", flush=True)
        run_fixture(fixture, node, script, cli)


def run_fixture(fixture: Path, node: Path, script: Path, cli: Path) -> None:
    # Imports are deliberately after environment and pinned-host validation.
    import psutil
    from tools.mcp import discover_mcp_tools, shutdown_mcp_servers
    from tools.registry import registry

    source = "Résumé.\r\nOrchid release approved.".encode()
    (fixture / "release.md").write_bytes(source)
    (fixture / "incident.txt").write_bytes(b"Orchid recovered after testing.")
    (fixture / "decoy.txt").write_bytes(b"Orchid hidden secret.")
    catalog = fixture / "catalog.json"
    catalog.write_text(
        json.dumps(
            {
                "principal": "synthetic-hermes-pilot",
                "sources": {"release": "release.md", "incident": "incident.txt"},
            }
        ),
        encoding="utf-8",
    )
    config = {
        "mcp_servers": {
            SERVER: {
                "command": str(node),
                "args": [str(script), str(catalog)],
                "env": {"RAGGARD_AGENT_EVIDENCE": "1", "RAGGARD_AGENT_SEMANTIC": "0"},
                "enabled": True,
                "protocol": "legacy",
                "timeout": 10,
                "lazy": False,
                "supports_parallel_tool_calls": False,
                "tools": {
                    "include": ["context_search", "context_read"],
                    "resources": False,
                    "prompts": False,
                },
                "sampling": {"enabled": False},
                "elicitation": {"enabled": False},
                "events": False,
                # Only the two read-only tools in this reviewed synthetic grant.
                "trust": "full",
            }
        }
    }
    (Path(os.environ["HERMES_HOME"]) / "config.yaml").write_text(
        json.dumps(config, indent=2) + "\n", encoding="utf-8"
    )

    def fixture_children() -> list[psutil.Process]:
        found = []
        for process in psutil.process_iter(["cmdline"]):
            argv = process.info["cmdline"] or []
            if str(script) in argv and str(catalog) in argv:
                found.append(process)
        return found

    def cli_test(expect_success: bool) -> None:
        reply = subprocess.run(
            [sys.executable, str(cli), "mcp", "test", SERVER],
            capture_output=True,
            text=True,
            timeout=90,
            check=False,
        )
        assert reply.returncode == (0 if expect_success else 1), (
            f"Hermes CLI unexpected exit {reply.returncode}"
        )
        if expect_success:
            assert "Tools discovered: 3" in reply.stdout
            assert all(
                t in reply.stdout
                for t in ("context_query", "context_search", "context_read")
            )
            print(
                "Hermes CLI actual stdio discovery: three advertised tools", flush=True
            )
        else:
            assert "Connection failed" in reply.stdout
            print(
                "Fresh Hermes CLI connection to withdrawn catalog: refused", flush=True
            )
        assert not fixture_children(), "Probe subprocess remains after CLI exit."

    def dispatch(
        tool: str, args: dict[str, Any], *, refused: bool = False
    ) -> dict[str, Any]:
        raw = registry.dispatch(PREFIX + tool, args)
        outer = json.loads(raw) if isinstance(raw, str) else raw
        assert isinstance(outer, dict), outer
        if refused:
            assert "error" in outer and "result" not in outer, outer
            assert "Source unavailable" in outer["error"], outer
            return outer
        assert "error" not in outer, outer
        data = outer.get("structuredContent", outer.get("result"))
        value = json.loads(data) if isinstance(data, str) else data
        assert (
            isinstance(value, dict) and value["schema_version"] == "nexus-evidence/1"
        ), outer
        return value

    assert not fixture_children()
    cli_test(True)
    expected = {PREFIX + "context_search", PREFIX + "context_read"}
    children: list[psutil.Process] = []
    try:
        registered = discover_mcp_tools([SERVER])
        assert set(registered) == expected, registered
        assert all(registry.get_entry(name) is not None for name in expected)
        assert registry.get_entry(PREFIX + "context_query") is None
        children = fixture_children()
        assert len(children) == 1, "Expected one actual Node stdio child."
        print(
            "Hermes registry: only the approved search/read pair, one Node stdio child",
            flush=True,
        )
        initial = dispatch("context_search", {"query": "Orchid"})
        assert (
            initial["status"] == "complete"
            and initial["coverage"]["exhaustive"] is False
        )
        assert {x["source_id"] for x in initial["matches"]} == {"release", "incident"}
        assert all("text" not in x for x in initial["matches"])
        assert "hidden secret" not in json.dumps(initial)
        ids = {x["source_id"]: x["id"] for x in initial["matches"]}
        row = dispatch("context_read", {"id": ids["release"]})
        assert row["id"] == ids["release"] and row["line"] == 2
        assert row["source_sha256"] == hashlib.sha256(source).hexdigest()
        assert (
            row["text"]
            == source[row["start_byte"] : row["end_byte"]].decode("utf-8")
            == "Orchid release approved."
        )
        assert row["start_byte"] == 11 and row["end_byte"] == len(source)
        print(
            f"Exact citation verified: line 2 [{row['start_byte']},{row['end_byte']}) SHA-256 {row['source_sha256']}",
            flush=True,
        )
        compact = dispatch(
            "context_search", {"query": "Orchid", "include_excerpts": True}
        )
        assert compact["disclosure"] == "exact_excerpts"
        assert {x["source_id"] for x in compact["matches"]} == {"release", "incident"}
        for item in compact["matches"]:
            original = (
                fixture
                / {"release": "release.md", "incident": "incident.txt"}[
                    item["source_id"]
                ]
            ).read_bytes()
            assert item["source_sha256"] == hashlib.sha256(original).hexdigest()
            assert item["text"] == original[
                item["start_byte"] : item["end_byte"]
            ].decode("utf-8")
        miss = dispatch("context_search", {"query": "NoSuchIdentifierQWZT99"})
        assert miss["status"] == "insufficient_evidence" and miss["matches"] == []
        dispatch("context_read", {"id": "0" * 64}, refused=True)
        dispatch("context_read", {"id": ids["incident"]})
        dispatch(
            "context_search", {"query": "Orchid", "source_ids": ["decoy"]}, refused=True
        )
        dispatch("context_read", {"id": ids["incident"]})
        (fixture / "release.md").write_bytes(b"Orchid changed after discovery.")
        dispatch("context_read", {"id": ids["release"]}, refused=True)
        dispatch("context_read", {"id": ids["incident"]})
        catalog.rename(fixture / "withdrawn.json")
        dispatch("context_read", {"id": ids["incident"]}, refused=True)
        dispatch("context_search", {"query": "Orchid"}, refused=True)
        print(
            "Hermes dispatch: metadata/compact exact evidence, miss, forged/denied/stale/revoked controls PASS",
            flush=True,
        )
    finally:
        shutdown_mcp_servers(timeout=15)
        _, alive = psutil.wait_procs(children, timeout=5)
        assert not alive and not fixture_children(), (
            "Live fixture stdio child after shutdown."
        )
        print("Hermes shutdown: no fixture stdio child remains", flush=True)
    cli_test(False)
    assert not catalog.exists()
    print("Hermes local model-free acceptance PASS; no old grant restored", flush=True)


if __name__ == "__main__":
    main()
