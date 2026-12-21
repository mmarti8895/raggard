"""Test-only gate. The caller must verify OS isolation and the live catalog first."""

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
