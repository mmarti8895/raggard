"""Bridge the disposable lab's scoped SQL snapshot to the private evidence handoff."""

import json
from collections.abc import Callable
from datetime import UTC, datetime
from hashlib import sha256
from typing import NamedTuple

from raggard.contracts.evidence import Binding, Citation, CurrentSource, Locator
from raggard.contracts.handoff import Scope, release_batch
from raggard.contracts.query import BudgetLimits, QueryRequest


class _Passage(NamedTuple):
    line: int
    start: int
    end: int
    text: bytes
    grant: tuple[int, int, datetime, str, str]


def _snapshot(
    principal: str, ids: list[str], records: list[tuple], now: datetime
) -> dict[str, CurrentSource]:
    groups: dict[str, list[_Passage]] = {name: [] for name in ids}
    for name, revision, epoch, expires, locator, text in records:
        if not text or "\n" in text:
            raise ValueError("Expected one passage per line")
        path, digest, line, start, end = json.loads(locator)
        grant = revision, epoch, expires, path, digest
        groups[name].append(_Passage(line, start, end, text.encode(), grant))

    sources = {}
    for name, rows in groups.items():
        if not rows:
            raise ValueError("Missing selected source")
        rows.sort(key=lambda row: row.line)
        grant = rows[0].grant
        revision, epoch, expires, path, digest = grant
        content = b"\n".join(row.text for row in rows)
        if now >= expires or sha256(content).hexdigest() != digest:
            raise ValueError("Stale source")
        binding = Binding(
            "dev",
            principal,
            "notes",
            name,
            str(revision),
            str(epoch),
            "defaults",
            "local",
        )
        offset = 0
        for number, (line, start, end, excerpt, current) in enumerate(rows, 1):
            if current != grant or (line, start, end) != (
                number,
                offset,
                offset + len(excerpt),
            ):
                raise ValueError("Inconsistent revision")
            key = f"{name}:{line}"
            sources[key] = CurrentSource(
                binding, key, Locator(path, line, start, end), content, expires
            )
            offset = end + 1
    return sources


def release(
    principal: str,
    query: str,
    ids: list[str],
    hits: list[dict],
    records: list[tuple],
    *,
    clock: Callable[[], datetime] = lambda: datetime.now(UTC),
) -> list[str] | None:
    """Require one complete, current source per selected ID, even for zero hits."""
    scope = Scope("dev", principal, "notes", "defaults")
    try:
        request = QueryRequest(query, tuple(ids), BudgetLimits())
        now = clock()
        sources = _snapshot(principal, ids, records, now)
        citations = []
        for hit in hits:
            key = f"{hit['source_id']}:{hit['line']}"
            locator = Locator(
                hit["path"], hit["line"], hit["start_byte"], hit["end_byte"]
            )
            citations.append(
                Citation(
                    key,
                    sources[key].binding,
                    locator,
                    "sha256:" + hit["source_sha256"],
                    "sha256:" + sha256(hit["text"].encode()).hexdigest(),
                    now,
                )
            )
        result = release_batch(
            scope, request, tuple(citations), lambda _: sources, clock
        )
        return None if result is None else list(result)
    except (KeyError, TypeError, ValueError):
        return None
