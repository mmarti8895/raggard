"""Bounded wire records and separate internal execution metadata for v1."""

from collections.abc import Iterator, Mapping
from dataclasses import dataclass
from datetime import datetime
from typing import Annotated, Literal, Self

from pydantic import (
    AfterValidator,
    BaseModel,
    BeforeValidator,
    ConfigDict,
    Field,
    ValidateAs,
    WrapSerializer,
    model_validator,
)
from typing_extensions import TypedDict


class Record(BaseModel):
    model_config = ConfigDict(
        frozen=True, strict=True, extra="forbid", allow_inf_nan=False
    )


# Some schema engines let $ match before a trailing newline.
SINGLE_LINE = {"not": {"pattern": r"[\r\n]"}}
NodeId = Annotated[
    str,
    Field(
        json_schema_extra=SINGLE_LINE,
        pattern=r"^[A-Za-z0-9_-]+(\.[A-Za-z0-9_-]+)*$",
        max_length=128,
    ),
]
Identifier = Annotated[
    str,
    Field(json_schema_extra=SINGLE_LINE, pattern=r"^[A-Za-z0-9_-]+$", max_length=64),
]
Label = Annotated[str, Field(pattern=r"\S", max_length=256)]
Text = Annotated[str, Field(pattern=r"\S", max_length=4096)]
Digest = Annotated[
    str,
    Field(
        json_schema_extra=SINGLE_LINE, pattern=r"^sha256:[0-9a-f]{64}$", max_length=71
    ),
]
Version = Annotated[
    str,
    Field(
        json_schema_extra=SINGLE_LINE,
        pattern=r"^[0-9]+\.[0-9]+\.[0-9]+$",
        max_length=32,
    ),
]
Count = Annotated[int, Field(ge=0, le=2**31 - 1)]
Ids = Annotated[tuple[Identifier, ...], Field(max_length=100)]
Labels = Annotated[tuple[Label, ...], Field(max_length=100)]


def calendar(value: str) -> str:
    datetime.fromisoformat(value)
    return value


Timestamp = Annotated[
    str,
    Field(
        json_schema_extra=SINGLE_LINE,
        pattern=r"^[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}(\.[0-9]{1,6})?(Z|\+00:00)$",
        max_length=32,
    ),
    AfterValidator(calendar),
]


def distinct(ids: tuple[str, ...]) -> tuple[str, ...]:
    if len(set(ids)) != len(ids):
        raise ValueError("Duplicate source")
    return ids


Sources = Annotated[
    tuple[Identifier, ...],
    Field(min_length=1, max_length=20, json_schema_extra={"uniqueItems": True}),
    AfterValidator(distinct),
]
Deadline = Annotated[int, Field(ge=1, le=60000)]
Free = Annotated[int, Field(ge=0, le=0)]


class Reductions(TypedDict, total=False):
    max_tool_calls: Count
    max_model_calls: Count
    max_depth: Count
    timeout_ms: Deadline
    max_input_tokens: Count
    max_output_tokens: Count
    max_cost_usd: Free
    cpu_ms: Count
    memory_bytes: Count
    output_bytes: Count


@dataclass(frozen=True, slots=True, eq=False)
class _ScalarMap(Mapping[str, str | int]):
    pairs: tuple[tuple[str, str | int], ...]

    def __getitem__(self, key: str) -> str | int:
        return dict(self.pairs)[key]

    def __iter__(self) -> Iterator[str]:
        return (key for key, _ in self.pairs)

    def __len__(self) -> int:
        return len(self.pairs)


def snapshot(values: Mapping[str, str | int]) -> _ScalarMap:
    return _ScalarMap(tuple(values.items()))


READ_ONLY = AfterValidator(snapshot)
AS_DICT = WrapSerializer(lambda values, handler: handler(dict(values.pairs)))
BudgetOverrides = Annotated[
    Mapping[str, int],
    ValidateAs(Reductions, snapshot),
    BeforeValidator(lambda value: dict(value) if isinstance(value, Mapping) else value),
    AS_DICT,
]


class BudgetLimits(Record):
    max_tool_calls: Count = 30
    max_model_calls: Count = 12
    max_depth: Free = 0
    timeout_ms: Deadline = 60000
    max_input_tokens: Count = 64000
    max_output_tokens: Count = 8000
    max_cost_usd: Free = 0
    cpu_ms: Count = 60000
    memory_bytes: Count = 268435456
    output_bytes: Count = 4194304

    def reduce(self, overrides: Mapping[str, int]) -> Self:
        proposed = type(self).model_validate(self.model_dump() | dict(overrides))
        if any(getattr(proposed, key) > getattr(self, key) for key in overrides):
            raise ValueError("Budget increase denied")
        return proposed


def no_null(value: str) -> str:
    if "\0" in value:
        raise ValueError("Invalid question")
    return value


class QueryRequest(Record):
    query: Annotated[
        str,
        Field(
            max_length=500,
            pattern=r"\S",
            json_schema_extra={"not": {"pattern": r"\u0000"}},
        ),
        AfterValidator(no_null),
    ]
    source_ids: Sources
    mode: Literal["auto", "lexical", "vector", "hybrid"] = "auto"
    answer_mode: Literal["grounded_answer", "evidence_only"] = "grounded_answer"
    as_of: Timestamp | None = None
    budget: BudgetOverrides = Field(default_factory=dict, validate_default=True)


class NodePin(Record):
    node_id: NodeId
    version: Version
    digest: Digest
    binding_revision: Identifier


class AccessScope(Record):
    identity_ref: Identifier
    policy_revision: Identifier
    resource_grants: Ids
    node: NodePin | None = None
    workflow_grants: Ids
    operations: Labels
    classifications: Labels
    residency: Labels
    expires_at: Timestamp


class RunSnapshot(Record):
    tenant_id: Identifier
    run_id: Identifier
    parent_id: Identifier | None = None
    node: NodePin | None = None
    policy_revision: Identifier
    config_revision: Identifier
    provider: Label
    model: Label
    input_hash: Digest
    snapshot_ids: Ids
    started_at: Timestamp
    replay_limits: Labels


class Usage(Record):
    tool_calls: Count
    model_calls: Count
    input_tokens: Count
    output_tokens: Count
    cost_microusd: Free = 0


class BudgetReservation(Record):
    reservation_id: Identifier
    root_run_id: Identifier
    child_run_id: Identifier
    dispatch_id: Identifier
    reserved: Usage
    actual: Usage | None
    state: Literal["reserved", "uncertain", "reconciled", "released"]
    fencing_token: Count
    lease_until: Timestamp


class Locator(Record):
    path: Label
    start_line: Annotated[int, Field(ge=1, le=2**31 - 1)]
    end_line: Annotated[int, Field(ge=1, le=2**31 - 1)]

    @model_validator(mode="after")
    def ordered(self) -> Self:
        if self.start_line > self.end_line:
            raise ValueError("Invalid locator")
        return self


class Evidence(Record):
    id: Identifier
    source_id: Identifier
    version: Label
    locator: Locator
    content_sha256: Digest
    retrieved_at: Timestamp
    method: Label
    excerpt: Text | None = None


class BoundEvidence(Record):
    citation: Evidence
    tenant_id: Identifier
    native_id: Label
    extraction_version: Label
    acl_revision: Identifier
    policy_revision: Identifier
    classification: Label
    expires_at: Timestamp
    valid_from: Timestamp | None = None
    valid_until: Timestamp | None = None
    recorded_at: Timestamp | None = None


class CalculationEvidence(Record):
    normalized_query: Text
    parameter_hash: Digest
    snapshot_ids: Sources
    engine: Label
    version: Label
    result_hash: Digest
    input_evidence_ids: Ids
    row_limit: Annotated[int, Field(ge=1, le=10000)]


class Claim(Record):
    text: Text
    evidence_ids: Ids
    status: Literal["supported", "unsupported", "conflicting"]
    uncertainty: Label | None = None


class ResultEnvelope(Record):
    schema_version: Literal["1.0.0"]
    run_id: Identifier
    trace_id: Identifier
    status: Literal[
        "complete",
        "partial",
        "insufficient_evidence",
        "denied",
        "budget_exhausted",
        "unavailable",
    ]
    route: Label
    reason: Label
    answer: Annotated[str, Field(max_length=16384)] | None = None
    claims: Annotated[tuple[Claim, ...], Field(max_length=100)]
    evidence: Annotated[tuple[Evidence, ...], Field(max_length=100)]
    warnings: Labels
    usage: Usage

    @model_validator(mode="after")
    def references(self) -> Self:
        ids = {e.id for e in self.evidence}
        if len(ids) != len(self.evidence):
            raise ValueError("Duplicate evidence")
        if self.status == "denied" and (self.answer or self.claims or ids):
            raise ValueError("Denied result contains data")
        for claim in self.claims:
            if (
                claim.status == "supported" and not claim.evidence_ids
            ) or not ids.issuperset(claim.evidence_ids):
                raise ValueError("Missing evidence")
        return self


class Error(Record):
    code: Identifier
    message: Label
    trace_id: Identifier
    retryable: bool
    missing_fields: Ids = ()
