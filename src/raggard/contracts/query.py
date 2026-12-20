"""Private Phase 0 query contract. Grants and deadlines come from the caller's adapter."""

import json
import re
from dataclasses import dataclass, fields, replace
from typing import cast

MAX_BYTES = 16384
MAX_SOURCES = 20
MAX_QUERY = 500
MAX_ID = 64
INVALID_ID = r"[^A-Za-z0-9_-]"


def _minimum(name: str) -> int:
    return 1 if name == "timeout_ms" else 0


@dataclass(frozen=True, slots=True)
class BudgetLimits:
    max_tool_calls: int = 30
    max_model_calls: int = 12
    max_depth: int = 0
    timeout_ms: int = 60000
    max_input_tokens: int = 64000
    max_output_tokens: int = 8000
    max_cost_usd: int = 0

    def __post_init__(self) -> None:
        for field in fields(self):
            value = getattr(self, field.name)
            if type(value) is not int or not _minimum(field.name) <= value <= cast(
                int, field.default
            ):
                raise ValueError("Invalid local budget")


@dataclass(frozen=True, slots=True)
class QueryRequest:
    query: str
    source_ids: tuple[str, ...]
    budget: BudgetLimits
    mode: str = "auto"
    answer_mode: str = "grounded_answer"
    as_of: None = None

    def __post_init__(self) -> None:
        if (
            type(self.query) is not str
            or len(self.query) > MAX_QUERY
            or not self.query.strip()
            or "\0" in self.query
            or type(self.mode) is not str
            or self.mode != "auto"
            or type(self.answer_mode) is not str
            or self.answer_mode != "grounded_answer"
            or self.as_of is not None
        ):
            raise ValueError("Invalid local query")
        self.query.encode("utf8")
        ids = self.source_ids
        if (
            type(ids) is not tuple
            or not 1 <= len(ids) <= MAX_SOURCES
            or any(
                type(i) is not str
                or not 1 <= len(i) <= MAX_ID
                or re.search(INVALID_ID, i)
                for i in ids
            )
            or len(set(ids)) != len(ids)
        ):
            raise ValueError("Explicit unique source IDs required")
        if type(self.budget) is not BudgetLimits:
            raise ValueError("Expected resolved limits")


def _unique(pairs: list[tuple[str, object]]) -> dict[str, object]:
    result = dict(pairs)
    if len(result) != len(pairs):
        raise ValueError("Duplicate field")
    return result


def decode_query(
    raw: bytes, limits: BudgetLimits, *, remaining_ms: int
) -> QueryRequest:
    """Resolve one request against live trusted limits. No implicit grant or new deadline."""
    if type(raw) is not bytes or len(raw) > MAX_BYTES:
        raise ValueError("Invalid request size or encoding")
    if (
        type(remaining_ms) is not int
        or remaining_ms <= 0
        or type(limits) is not BudgetLimits
    ):
        raise ValueError("Invalid budget or expired deadline")
    try:
        data = json.loads(raw.decode("utf8"), object_pairs_hook=_unique)
    except (ValueError, RecursionError):
        raise ValueError("Invalid request JSON") from None
    if (
        type(data) is not dict
        or set(data) - {f.name for f in fields(QueryRequest)}
        or "query" not in data
        or type(data.get("source_ids")) is not list
    ):
        raise ValueError("Invalid query fields")
    data["source_ids"] = tuple(data["source_ids"])
    overrides = data.pop("budget", {})
    current = replace(limits, timeout_ms=min(remaining_ms, limits.timeout_ms))
    if type(overrides) is not dict or set(overrides) - {
        f.name for f in fields(current)
    }:
        raise ValueError("Invalid budget fields")
    reduced = replace(current, **overrides)
    if any(value > getattr(current, key) for key, value in overrides.items()):
        raise ValueError("Budget increase denied")
    return QueryRequest(**data, budget=reduced)


def schema_json() -> str:
    """Static shape only. Wire size, duplicate keys and dynamic limits require decode_query."""
    budget = {
        field.name: {
            "type": "integer",
            "minimum": _minimum(field.name),
            "maximum": field.default,
        }
        for field in fields(BudgetLimits)
    }
    properties = {
        "query": {
            "type": "string",
            "maxLength": MAX_QUERY,
            "pattern": r"\S",
            "not": {"pattern": r"\u0000"},
        },
        "source_ids": {
            "type": "array",
            "minItems": 1,
            "maxItems": MAX_SOURCES,
            "uniqueItems": True,
            "items": {
                "type": "string",
                "minLength": 1,
                "maxLength": MAX_ID,
                "not": {"pattern": INVALID_ID},
            },
        },
        "mode": {"const": "auto"},
        "answer_mode": {"const": "grounded_answer"},
        "as_of": {"type": "null"},
        "budget": {
            "type": "object",
            "additionalProperties": False,
            "properties": budget,
        },
    }
    if {field.name for field in fields(QueryRequest)} != properties.keys():
        raise ValueError("Review QueryRequest schema fields")
    schema = {
        "$schema": "https://json-schema.org/draft/2020-12/schema",
        "type": "object",
        "additionalProperties": False,
        "required": ["query", "source_ids"],
        "properties": properties,
    }
    return json.dumps(schema, indent=2, sort_keys=True) + "\n"
