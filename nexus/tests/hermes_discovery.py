"""Test-only gate. The caller must verify OS isolation and the live catalog first."""

import json
import re
import runpy
from collections.abc import Callable
from pathlib import Path
from typing import Any

FIXTURE = runpy.run_path(str(Path(__file__).with_name("stdio_client_integration.py")))


def discover(
    start: Callable[[], object],
    *,
    consent: bool,
    isolated: bool,
    grant: dict[str, Any] | None,
) -> object:
    if consent is not True:
        raise PermissionError("Disposable Hermes profile consent required.")
    if isolated is not True:
        raise PermissionError("Verify host containment before discovery.")
    if not grant or grant.get("commit") != FIXTURE["PIN"]:
        raise PermissionError("Review the current fixture pin.")
    if [row.get("path") for row in grant.get("sources", [])] != FIXTURE["DOCS"]:
        raise PermissionError("Review the 21 selected documents.")
    skipped = grant.get("skipped")
    if (
        not isinstance(skipped, dict)
        or set(skipped) != {"excluded", "ignored", "nonregular", "unsupported"}
        or any(type(n) is not int or n != 0 for n in skipped.values())
    ):
        raise PermissionError("Check the preview for skipped files.")
    return start()


Target = tuple[str, str, str]


def start_turn(
    start: Callable[[], object],
    *,
    approved: Target | None,
    observed: Target,
    tools_verified: bool,
    budget_verified: bool,
    consent: bool,
    isolated: bool,
    grant: dict[str, Any] | None,
) -> object:
    """Compare independently verified runtime, model and loopback API base before launch."""
    if not (
        approved is not None
        and approved == observed
        and len(observed) == 3
        and all(isinstance(item, str) and item.strip() for item in observed)
        and re.fullmatch(r"http://127\.0\.0\.1:[1-9][0-9]{0,4}(/v1)?", observed[2])
        and int(observed[2].split(":")[-1].split("/")[0]) <= 65535
        and tools_verified is True
        and budget_verified is True
    ):
        raise PermissionError("Verify the approved local target, tools and budget.")
    return discover(start, consent=consent, isolated=isolated, grant=grant)


ALIAS = "mcp__raggard__context_query"


def unique(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    data = dict(pairs)
    if len(data) != len(pairs):
        raise ValueError
    return data


def check_turn(
    *,
    args: dict[str, Any],
    expected: dict[str, Any] | str,
    assistant: dict[str, Any],
    tool: dict[str, Any],
    events: list[tuple[Any, ...]],
    completed: bool,
    seen: set[str],
    render: Callable[[str], str],
) -> None:
    """Check one finished turn against independently observed CLI data or a refusal."""
    try:
        (call,) = assistant["tool_calls"]
        key = call["id"]
        if not isinstance(key, str) or not key.strip() or key in seen:
            raise ValueError
        seen.add(key)
        function = call["function"]
        start, finish = events
        raw = finish[3]
        if not (
            completed is True
            and assistant["role"] == "assistant"
            and call["type"] == "function"
            and function["name"] == ALIAS
            and isinstance(function["arguments"], str)
            and json.loads(function["arguments"], object_pairs_hook=unique) == args
            and start == (key, ALIAS, args)
            and finish == (*start, raw)
            and isinstance(raw, str)
            and tool["role"] == "tool"
            and tool["tool_name"] == tool["name"] == ALIAS
            and call["call_id"] == key == tool["tool_call_id"]
            and isinstance(tool["content"], str)
            and tool["content"] == render(raw)
        ):
            raise ValueError
        payload = json.loads(raw, object_pairs_hook=unique)
        if isinstance(expected, str):
            if payload != {"error": expected}:
                raise ValueError
        else:
            if set(payload) != {"result"}:
                raise ValueError
            result = json.loads(payload["result"], object_pairs_hook=unique)
            if json.dumps(result, sort_keys=True, allow_nan=False) != json.dumps(
                expected, sort_keys=True, allow_nan=False
            ):
                raise ValueError
    except (KeyError, TypeError, IndexError, ValueError, RecursionError):
        raise ValueError("Unverified Hermes tool event.") from None
