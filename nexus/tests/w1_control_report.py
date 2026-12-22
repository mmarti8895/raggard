"""Validate the untrusted guest control statuses before accepting WFP counts."""

import json
import runpy
from collections.abc import Callable
from pathlib import Path

validate_inventory: Callable[[bytes], dict[str, int | str]] = runpy.run_path(
    str(Path(__file__).with_name("wfp_report.py"))
)["validate"]

_COUNT = 12
_PRIVILEGES = 2


def validate(raw: bytes) -> dict[str, int | str | list[int]]:
    error = ValueError("Invalid W1 report")
    if len(raw) > 2048:
        raise error
    try:
        pairs = json.loads(raw.decode("ascii"), object_pairs_hook=tuple)
        if type(pairs) is not tuple or len(dict(pairs)) != len(pairs):
            raise error
        fields = dict(pairs)
        checks = fields.pop("checks", None)
        inventory = validate_inventory(json.dumps(fields).encode("ascii"))
    except (ValueError, RecursionError):
        raise error from None

    if type(checks) is not list or len(checks) != _COUNT:
        raise error
    if any(type(code) is not int for code in checks):
        raise error

    if inventory["stage"] == "identity":
        valid = checks == [0] * _COUNT
    elif inventory["stage"] == "controls":
        valid = checks != [1] * _COUNT and all(
            1 <= code <= (6 if index == _PRIVILEGES else 3)
            for index, code in enumerate(checks)
        )
    else:
        valid = (
            checks == [1] * _COUNT and inventory["primary"] == inventory["quota"] == 1
        )
    if not valid:
        raise error
    return {**inventory, "checks": checks}
