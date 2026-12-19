"""Read-only Python adapter for the loopback Nexus evaluation server."""

import json
import os
import re
from contextlib import closing
from http.client import HTTPConnection, HTTPException
from typing import Any

_MAX_RESPONSE = 4 * 1024 * 1024


class NexusError(Exception):
    """HTTP status or equivalent validation code. Transport failures use 0."""

    def __init__(self, message: str, status: int = 0):
        self.status = status
        super().__init__(message)


def query(
    query: str,
    source_ids: list[str] | None = None,
    *,
    port: int = 8767,
    navigation: str | None = None,
    scope: str | None = None,
    mode: str | None = None,
) -> dict[str, Any]:
    """Select IDs or use repository scope for keywords and optional hybrid ranking."""
    token = os.environ.get("NEXUS_EVAL_TOKEN", "")
    if not re.fullmatch(r"[A-Za-z0-9_-]{32,128}", token):
        raise NexusError("Set a valid NEXUS_EVAL_TOKEN.")
    if type(port) is not int or not 1 <= port <= 65535:
        raise NexusError("Choose a port between 1 and 65535.")

    # Even fully escaped, 500 code points and 20 ASCII IDs fit in 16 KiB.
    if type(query) is not str or not 1 <= len(query) <= 500:
        raise NexusError("Invalid question or source selection.", 422)
    request: dict[str, Any] = {"query": query}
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
        result = json.loads(data.decode("utf-8"))
    except (ValueError, RecursionError):
        raise NexusError("Nexus returned invalid JSON.") from None
    if not isinstance(result, dict):
        raise NexusError("Expected a Nexus result object.")
    return result
