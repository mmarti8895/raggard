"""Offline accounting for two outstanding reads in the synthetic handoff."""

from dataclasses import dataclass
from hashlib import sha256

from evaluation.dependencies.postgres_controls.portability_cases import (
    _encode,
    import_record,
    read_record,
)

# The original records have seven reserved units without dispatch IDs.
BASELINES = {
    (
        "rg_alpha",
        "handoff",
        "010",
    ): "5c249ea4b4a07ea4cb7f834e58974b73479f096e276ad87a1226bd4b44126655",
    (
        "rg_bravo",
        "handoff",
        "010",
    ): "169f168c7157c6f0a38b1ab700ed18df372e3ac4ea79017a2a0e975cedcfd59a",
}


Scope = tuple[str, str, str]


@dataclass(frozen=True)
class Receipt:
    digest: str
    dispatch: str
    fence: int
    used: int


@dataclass(frozen=True)
class Balance:
    spent: int
    reserved: int
    available: int
    unresolved: tuple[str, ...]


def import_and_reconcile(
    records: dict[Scope, bytes],
    key: Scope,
    raw: bytes,
    grants: dict[Scope, str],
    receipts: tuple[Receipt, ...],
) -> Balance:
    """Publish a checkpoint only after its reads and receipts reconcile."""
    balance = reconcile({key: raw}, key, grants, receipts)
    import_record(records, key, raw, grants)
    return balance


def reconcile(
    records: dict[Scope, bytes],
    key: Scope,
    grants: dict[Scope, str],
    receipts: tuple[Receipt, ...],
) -> Balance:
    record = read_record(records, key, grants)
    if _encode(record) != records[key]:
        raise ValueError("Expected canonical checkpoint bytes")
    writes = record.get("writes") if isinstance(record, dict) else None
    if not isinstance(writes, list) or len(writes) != 3:
        raise ValueError("Expected one review and two pending reads")
    review, first, second = writes
    baseline = {**record, "writes": [review]}
    if sha256(_encode(baseline)).hexdigest() != BASELINES.get(key):
        raise ValueError("Unsupported checkpoint")

    budget = record["state"]["budget"]
    spent = budget["spent"]
    reserved = budget["reserved"]
    attempts: dict[str, tuple[int, int]] = {}
    for write in (first, second):
        if not isinstance(write, list) or len(write) != 3:
            raise ValueError("Malformed pending write")
        dispatch, channel, request = write
        if (
            channel != "read"
            or not isinstance(dispatch, str)
            or not dispatch
            or b"\0" in dispatch.encode("utf-8")
            or dispatch in attempts
        ):
            raise ValueError("Ambiguous pending write")
        if not isinstance(request, dict) or request.keys() != {"fence", "units"}:
            raise ValueError("Unknown reservation")
        fence, units = request["fence"], request["units"]
        if type(fence) is not int or not 0 < fence <= 2**31 - 1:
            raise ValueError("Invalid dispatch fence")
        if type(units) is not int or units <= 0:
            raise ValueError("Invalid reservation")
        attempts[dispatch] = fence, units
        reserved += units
    if spent + reserved > budget["limit"]:
        raise ValueError("Overcommitted checkpoint")

    settled: dict[str, int] = {}
    for receipt in receipts:
        if (
            receipt.digest != grants[key]
            or not isinstance(receipt.dispatch, str)
            or receipt.dispatch not in attempts
        ):
            raise ValueError("Unmatched receipt")
        fence, units = attempts[receipt.dispatch]
        if type(receipt.fence) is not int or receipt.fence != fence:
            raise ValueError("Stale fence")
        if type(receipt.used) is not int or not 0 <= receipt.used <= units:
            raise ValueError("Invalid usage")
        if settled.setdefault(receipt.dispatch, receipt.used) != receipt.used:
            raise ValueError("Conflicting usage")

    spent += sum(settled.values())
    reserved -= sum(attempts[attempt][1] for attempt in settled)
    unresolved = tuple(sorted(attempts.keys() - settled.keys()))
    return Balance(spent, reserved, budget["limit"] - spent - reserved, unresolved)
