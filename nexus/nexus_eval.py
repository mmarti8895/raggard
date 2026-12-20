"""Read-only Python adapter for the loopback Nexus evaluation server."""

import json
import os
import re
import sys
from contextlib import closing
from http.client import HTTPConnection, HTTPException
from typing import Any, BinaryIO

_MAX_RESPONSE = 4 * 1024 * 1024
_MAX_REQUEST = 16 * 1024
_REQUEST_FIELDS = {"query", "source_ids", "navigation", "scope", "mode", "retrieval"}


class NexusError(Exception):
    """HTTP status or equivalent validation code. Transport failures use 0."""

    def __init__(self, message: str, status: int = 0):
        self.status = status
        super().__init__(message)


class _MissingToken(NexusError):
    """Local authentication is not configured."""


def query(
    query: str,
    source_ids: list[str] | None = None,
    *,
    port: int = 8767,
    navigation: str | None = None,
    scope: str | None = None,
    mode: str | None = None,
    retrieval: str | None = None,
) -> dict[str, Any]:
    """Select IDs with optional retrieval, or use the separate repository scope."""
    if type(port) is not int or not 1 <= port <= 65535:
        raise NexusError("Choose a port between 1 and 65535.")

    # Even fully escaped, 500 code points and 20 ASCII IDs fit in 16 KiB.
    if type(query) is not str or not 1 <= len(query) <= 500:
        raise NexusError("Invalid question or source selection.", 422)
    # The JavaScript engine counts UTF-16 code units.
    if (
        not query.strip()
        or any(0xD800 <= ord(c) <= 0xDFFF for c in query)
        or len(query.encode("utf-16-le")) > 1000
    ):
        raise NexusError("Invalid question.", 422)
    request: dict[str, Any] = {"query": query}
    if retrieval is not None:
        if (
            retrieval not in ("lexical", "vector", "hybrid")
            or scope is not None
            or mode is not None
            or navigation is not None
        ):
            raise NexusError(
                "Retrieval requires explicit IDs without navigation or mode.", 422
            )
        request["retrieval"] = retrieval
    if mode is not None:
        if scope != "repository" or mode != "hybrid":
            raise NexusError("Hybrid mode requires repository scope.", 422)
        request["mode"] = mode
    if scope is not None:
        if scope != "repository" or source_ids is not None or navigation is not None:
            raise NexusError(
                "Repository scope excludes source IDs and navigation.", 422
            )
        request["scope"] = scope
    elif (
        type(source_ids) is not list
        or not 1 <= len(source_ids) <= 20
        or any(
            type(item) is not str or not re.fullmatch(r"[A-Za-z0-9_-]{1,64}", item)
            for item in source_ids
        )
        or len(set(source_ids)) != len(source_ids)
    ):
        raise NexusError("Invalid question or source selection.", 422)
    else:
        request["source_ids"] = source_ids
    if navigation is not None:
        if type(navigation) is not str or navigation not in (
            "definition",
            "call",
            "reference",
        ):
            raise NexusError("Invalid navigation role.", 422)
        request["navigation"] = navigation
    token = os.environ.get("NEXUS_EVAL_TOKEN", "")
    if not re.fullmatch(r"[A-Za-z0-9_-]{32,128}", token):
        raise _MissingToken("Set a valid NEXUS_EVAL_TOKEN.")
    body = json.dumps(request).encode("utf-8")
    headers = {
        "Host": f"127.0.0.1:{port}",
        "Content-Type": "application/json",
        "Authorization": f"Bearer {token}",
    }
    try:
        with closing(HTTPConnection("127.0.0.1", port, timeout=5)) as client:
            client.request("POST", "/eval/v1/query", body=body, headers=headers)
            with closing(client.getresponse()) as response:
                if response.status != 200:
                    raise NexusError(
                        f"Nexus returned HTTP {response.status}.", response.status
                    )
                data = response.read(_MAX_RESPONSE + 1)
    except (HTTPException, OSError):
        raise NexusError("Could not reach the local Nexus server.") from None

    if len(data) > _MAX_RESPONSE:
        raise NexusError("Nexus response exceeds 4 MiB.")
    try:
        result = json.loads(data.decode("utf-8"), object_pairs_hook=_unique)
    except (ValueError, RecursionError):
        raise NexusError("Nexus returned invalid JSON.") from None
    if not isinstance(result, dict):
        raise NexusError("Expected a Nexus result object.")
    return result


def _unique(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    result = dict(pairs)
    if len(result) != len(pairs):
        raise ValueError
    return result


def main(args: list[str], stdin: BinaryIO) -> int:
    """Read one bounded JSON document. Never print exceptions, argv or request text."""
    try:
        if (
            len(args) != 3
            or args[:2] != ["query", "--port"]
            or not re.fullmatch("[0-9]{1,5}", args[2])
        ):
            raise ValueError
        port = int(args[2])
        if not 1 <= port <= 65535:
            raise ValueError
        raw = stdin.read(_MAX_REQUEST + 1)
        if len(raw) > _MAX_REQUEST:
            raise ValueError
        request = json.loads(raw.decode("utf-8"), object_pairs_hook=_unique)
        if (
            not isinstance(request, dict)
            or "query" not in request
            or set(request) - _REQUEST_FIELDS
            or None in request.values()
        ):
            raise ValueError
        result = query(**request, port=port)
        try:
            output = json.dumps(result, allow_nan=False)
        except (ValueError, RecursionError):
            raise NexusError("Nexus returned invalid JSON.") from None
        print(output)
        return 0
    except (ValueError, RecursionError):
        status = 2
    except _MissingToken:
        status = 3
    except NexusError as error:
        if error.status in (400, 413, 415, 422):
            status = 2
        elif error.status in (401, 403, 404):
            status = 3
        else:
            status = 4
    except OSError:
        status = 4
    print(
        {
            2: "Invalid request. Use query --port PORT with one JSON object on stdin.",
            3: "Access denied or source unavailable.",
            4: "Local query unavailable.",
        }[status],
        file=sys.stderr,
    )
    return status


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:], sys.stdin.buffer))
