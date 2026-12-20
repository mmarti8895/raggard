"""Private v1 local text evidence. The resolver belongs to the authenticated scope."""

from collections.abc import Callable
from dataclasses import astuple, dataclass
from datetime import datetime, timedelta
from hashlib import sha256


@dataclass(frozen=True)
class Binding:
    tenant_id: str
    principal_id: str
    context_version: str
    source_id: str
    source_version: str
    acl_revision: str
    policy_revision: str
    classification: str


@dataclass(frozen=True)
class Locator:
    path: str
    line: int
    start_byte: int
    end_byte: int


@dataclass(frozen=True)
class Citation:
    id: str
    binding: Binding
    locator: Locator
    content_sha256: str
    excerpt_sha256: str
    retrieved_at: datetime


@dataclass(frozen=True)
class CurrentSource:
    binding: Binding
    citation_id: str
    locator: Locator
    content: bytes
    expires_at: datetime


def disclose(
    citation: Citation,
    resolve: Callable[[str], CurrentSource | None],
    clock: Callable[[], datetime],
) -> str | None:
    """Resolve the citation ID under current policy. Never follow a citation path."""
    if not all(
        type(v) is str and v.strip()
        for v in (citation.id, citation.locator.path, *astuple(citation.binding))
    ):
        return None
    source = resolve(citation.id)
    if source is None or source.binding != citation.binding:
        return None
    loc = citation.locator
    data = source.content
    if (
        source.citation_id != citation.id
        or source.locator != loc
        or type(loc.line) is not int
        or type(loc.start_byte) is not int
        or type(loc.end_byte) is not int
        or not 0 <= loc.start_byte < loc.end_byte <= len(data)
        or data.count(b"\n", 0, loc.start_byte) + 1 != loc.line
        or "sha256:" + sha256(data).hexdigest() != citation.content_sha256
    ):
        return None
    try:
        excerpt = data[loc.start_byte : loc.end_byte].decode("utf-8")
    except UnicodeDecodeError:
        return None
    if "sha256:" + sha256(excerpt.encode()).hexdigest() != citation.excerpt_sha256:
        return None
    now = clock()
    if any(
        t.utcoffset() != timedelta(0)
        for t in (citation.retrieved_at, now, source.expires_at)
    ):
        return None
    if not citation.retrieved_at <= now < source.expires_at:
        return None
    return excerpt
