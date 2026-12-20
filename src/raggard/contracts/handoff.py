"""Local three-excerpt handoff from a single current authorization snapshot."""

from collections.abc import Callable, Mapping
from dataclasses import dataclass
from datetime import datetime

from .evidence import Citation, CurrentSource, disclose
from .query import QueryRequest


@dataclass(frozen=True, slots=True)
class Scope:
    tenant_id: str
    principal_id: str
    context_version: str
    policy_revision: str


def release_batch(
    scope: Scope,
    request: QueryRequest,
    citations: tuple[Citation, ...],
    resolve: Callable[[tuple[str, ...]], Mapping[str, CurrentSource]],
    clock: Callable[[], datetime],
) -> tuple[str, ...] | None:
    """The adapter owns a consistent read of all grants for this handoff."""
    if len(citations) > 3 or len({c.id for c in citations}) != len(citations):
        return None
    for citation in citations:
        b = citation.binding
        if (
            b.source_id not in request.source_ids
            or Scope(b.tenant_id, b.principal_id, b.context_version, b.policy_revision)
            != scope
        ):
            return None
    if not citations:
        return ()
    sources = dict(resolve(tuple(c.id for c in citations)))
    now = clock()
    excerpts = []
    for citation in citations:
        text = disclose(citation, sources.get, lambda: now)
        if text is None:
            return None
        excerpts.append(text)
    return tuple(excerpts)
