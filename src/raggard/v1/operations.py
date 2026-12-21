"""Phase 0 transport vocabulary. Registration alone never enables execution."""

from collections.abc import Mapping
from dataclasses import dataclass
from typing import Annotated, Literal, Self

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    RootModel,
    TypeAdapter,
    model_validator,
)

from .records import (
    AS_DICT,
    READ_ONLY,
    SINGLE_LINE,
    BudgetOverrides,
    CalculationEvidence,
    Count,
    Digest,
    Evidence,
    Identifier,
    Label,
    Labels,
    NodeId,
    NodePin,
    QueryRequest,
    Record,
    ResultEnvelope,
    Sources,
    Text,
    Version,
)

MAP_KEYS = {
    "additionalProperties": False,
    "propertyNames": TypeAdapter(Identifier).json_schema(),
}
Fields = Annotated[
    Mapping[Identifier, Text | Count | bool],
    Field(max_length=64, json_schema_extra=MAP_KEYS),
    READ_ONLY,
    AS_DICT,
]


class Empty(Record):
    pass


class Search(Record):
    query: Text
    source_ids: Sources
    mode: Literal["lexical", "vector", "hybrid"] = "lexical"
    limit: Annotated[int, Field(ge=1, le=100)] = 10


class Sql(Record):
    source_id: Identifier
    view: Identifier
    statement_id: Identifier
    parameters: Fields
    limit: Annotated[int, Field(ge=1, le=10000)]


class Symbols(Record):
    source_id: Identifier
    commit: Annotated[
        str,
        Field(
            json_schema_extra=SINGLE_LINE,
            pattern=r"^([a-f0-9]{40}|[a-f0-9]{64})$",
            max_length=64,
        ),
    ]
    identifier: Label


class NodeInvocation(Record):
    version: Version
    input: Fields
    budget: BudgetOverrides = Field(default_factory=dict, validate_default=True)


class WorkflowInvocation(NodeInvocation):
    workflow_id: Identifier


class Page(Record):
    limit: Annotated[int, Field(ge=1, le=100)] = 25
    cursor: Label | None = None


class ResourceConfig(Record):
    connector: Identifier
    version: Version
    endpoint_ref: Identifier
    operations: Labels
    classification: Label
    access: Literal["read"]
    mapping_revision: Identifier
    schedule: Label
    retention_days: Count
    rate_limit: Count
    volume_limit: Count
    credential_ref: Identifier


class CredentialRevision(Record):
    credential_ref: Identifier


class ResourceUpdate(RootModel[ResourceConfig | CredentialRevision]):
    model_config = ConfigDict(frozen=True)


class Evaluation(Record):
    split: Literal["tune"]


class Artifact(Record):
    artifact_id: Identifier
    version: Version
    digest: Digest


class Publication(Artifact):
    review_receipt: Identifier
    test_receipt: Identifier


class Bindings(Record):
    aliases: Annotated[
        Mapping[Identifier, Identifier],
        Field(
            min_length=1,
            max_length=32,
            json_schema_extra=MAP_KEYS,
        ),
        READ_ONLY,
        AS_DICT,
    ]


class Decision(Record):
    digest: Digest
    decision: Literal["approve", "deny"]
    reason: Text


class Sample(Record):
    mapping_revision: Identifier
    limit: Annotated[int, Field(ge=1, le=100)]


class Sync(Record):
    mode: Literal["incremental", "backfill", "replay"]
    limit: Annotated[int, Field(ge=1, le=10000)]


class Entry(Record):
    id: Identifier
    revision: Identifier
    name: Label
    description: Text | None = None


class Catalog(Record):
    items: Annotated[tuple[Entry, ...], Field(max_length=100)]
    cursor: Label | None = None


class NodeEntry(Entry):
    id: NodeId


class NodeCatalog(Record):
    items: Annotated[tuple[NodeEntry, ...], Field(max_length=100)]
    cursor: Label | None = None


class NodeResult(ResultEnvelope):
    node: NodePin
    policy_revision: Identifier
    result: Fields | None

    @model_validator(mode="after")
    def check_result(self) -> Self:
        if (self.status == "denied" and self.result is not None) or (
            self.status == "complete" and self.result is None
        ):
            raise ValueError("Result incompatible with status")
        return self


class Receipt(Record):
    id: Identifier
    revision: Identifier
    state: Literal[
        "queued",
        "running",
        "awaiting_approval",
        "completed",
        "failed",
        "cancelled",
        "expired",
    ]


class EvidenceBatch(Record):
    evidence: Annotated[tuple[Evidence, ...], Field(max_length=100)]


class Rows(Record):
    calculation: CalculationEvidence
    rows: Annotated[tuple[Fields, ...], Field(max_length=10000)]

    @model_validator(mode="after")
    def bounded_rows(self) -> Self:
        if len(self.rows) > self.calculation.row_limit:
            raise ValueError("Calculation row limit exceeded")
        return self


class Preview(Record):
    mapping_revision: Identifier
    rows: Annotated[tuple[Fields, ...], Field(max_length=100)]


class Health(Record):
    ready: bool


class Proposal(Record):
    id: Identifier
    digest: Digest
    revision: Identifier
    summary: Text


@dataclass(frozen=True)
class Operation:
    method: str
    path: str
    body: type[BaseModel] = Empty
    response: type[Record] = Receipt
    update: bool = False
    tool: bool = False

    @property
    def keyed(self) -> bool:
        return self.method != "GET"


OPERATIONS = {
    "query": Operation("POST", "/v1/query", QueryRequest, ResultEnvelope, tool=True),
    "search": Operation("POST", "/v1/search", Search, EvidenceBatch, tool=True),
    "sql": Operation("POST", "/v1/sql", Sql, Rows, tool=True),
    "symbols": Operation("POST", "/v1/symbols", Symbols, EvidenceBatch, tool=True),
    "read": Operation("GET", "/v1/evidence/{id}", response=Evidence, tool=True),
    "run_status": Operation("GET", "/v1/runs/{id}", tool=True),
    "run_cancel": Operation("POST", "/v1/runs/{id}/cancel", update=True),
    "resource_list": Operation("GET", "/v1/sources", Page, Catalog),
    "resource_describe": Operation("GET", "/v1/sources/{id}", response=Entry),
    "resource_add": Operation("POST", "/v1/sources", ResourceConfig),
    "resource_update": Operation(
        "PATCH", "/v1/sources/{id}", ResourceUpdate, update=True
    ),
    "resource_connectors": Operation("GET", "/v1/connectors", Page, Catalog),
    "resource_test": Operation("POST", "/v1/sources/{id}/validate"),
    "resource_discover": Operation("POST", "/v1/sources/{id}/discover"),
    "resource_preview": Operation("POST", "/v1/sources/{id}/preview", Sample, Preview),
    "resource_mappings": Operation("GET", "/v1/sources/{id}/mappings", Page, Catalog),
    "resource_map": Operation("POST", "/v1/sources/{id}/mappings", Artifact),
    "resource_publish": Operation(
        "POST", "/v1/sources/{id}/publish", Publication, update=True
    ),
    "resource_health": Operation("GET", "/v1/sources/{id}/health", response=Health),
    "resource_sync": Operation("POST", "/v1/sources/{id}/sync", Sync),
    **{
        "resource_" + action: Operation(
            "POST", "/v1/sources/{id}/" + action, update=True
        )
        for action in ("pause", "resume", "retire")
    },
    "job_status": Operation("GET", "/v1/jobs/{id}"),
    "job_events": Operation("GET", "/v1/jobs/{id}/events"),
    "node_list": Operation("GET", "/v1/nodes", Page, NodeCatalog, tool=True),
    "node_describe": Operation("GET", "/v1/nodes/{id}", response=NodeEntry, tool=True),
    "node_versions": Operation("GET", "/v1/nodes/{id}/versions", Page, Catalog),
    "node_create": Operation("POST", "/v1/nodes/{id}/versions", Artifact),
    "node_validate": Operation("POST", "/v1/nodes/{id}/validate", Artifact),
    "node_test": Operation("POST", "/v1/nodes/{id}/test", Artifact),
    "node_publish": Operation(
        "POST", "/v1/nodes/{id}/publish", Publication, update=True
    ),
    "node_bindings": Operation("GET", "/v1/nodes/{id}/bindings", response=Bindings),
    "node_bind": Operation("PUT", "/v1/nodes/{id}/bindings", Bindings, update=True),
    "node_rollback": Operation(
        "POST", "/v1/nodes/{id}/rollback", Publication, update=True
    ),
    "node_run": Operation(
        "POST", "/v1/nodes/{id}/runs", NodeInvocation, NodeResult, tool=True
    ),
    "workflow_list": Operation("GET", "/v1/workflows", Page, Catalog),
    "workflow_describe": Operation("GET", "/v1/workflows/{id}", response=Entry),
    "workflow_create": Operation("POST", "/v1/workflows", Artifact),
    "workflow_publish": Operation("POST", "/v1/workflows/{id}/versions", Publication),
    "workflow_run": Operation(
        "POST", "/v1/workflow-runs", WorkflowInvocation, tool=True
    ),
    "workflow_status": Operation("GET", "/v1/workflow-runs/{id}"),
    "workflow_cancel": Operation("POST", "/v1/workflow-runs/{id}/cancel", update=True),
    "approval_show": Operation("GET", "/v1/approvals/{id}", response=Proposal),
    "approval_decide": Operation(
        "POST", "/v1/approvals/{id}/decision", Decision, update=True
    ),
    "doctor_live": Operation("GET", "/healthz", response=Health),
    "doctor_ready": Operation("GET", "/readyz", response=Health),
}
