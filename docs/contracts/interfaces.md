# REST, MCP, SDK and CLI contracts

Status: proposed. Covers FR-09, SCN-07 and both PRD interface sections. OpenAPI and concrete JSON Schema generation belong to the foundation task after approval. This reference fixes endpoint meanings, roles and transport parity before implementation.

## Shared transport rules

Authenticate at the transport. Never accept tenant/principal from a request body. Bind local stdio to an explicitly configured local principal and source allowlist. Remote HTTP and MCP require authenticated sessions, TLS where remote, issuer/audience/resource validation and token expiry. Do not assume possession of a valid token for another resource authorizes Raggard.

Versioned JSON requests use schema validation, bounded lengths/depth, UTF-8 and RFC3339 UTC. Reject unknown security-sensitive fields. Queries use `query`, `source_ids`, `mode`, `answer_mode`, optional `as_of` and reducing `budget`. Nodes use `node_id`, `version`, typed `input` and reducing `budget`. Workflow requests use `workflow_id`, exact `version`, typed `input` and reducing `budget`.

All mutations require an idempotency key: HTTP carries `Idempotency-Key`; MCP tool arguments carry required `idempotency_key` for mutations and execution acceptance, including stdio transport. SDK calls expose `idempotency_key` as an explicit keyword and generate it once if omitted. HTTP updates require `If-Match` with current revision; MCP/SDK updates carry `expected_revision`. Conflicting header/argument values are rejected. Creation uses a unique natural/version key plus idempotency. Key scope is tenant, principal, operation and resource. Persist request hash and authorized result receipt. Same key/same body returns the same receipt; changed body returns conflict (HTTP 409 or typed MCP error). Reauthorize any repeated receipt before display. Retention of idempotency records is at least the operation retry window and is configured explicitly.

Query, node and workflow acceptance create durable/possibly paid attempts and require an idempotency key even when their tools are read-only. Repeating a key returns the authorized existing run/receipt and never allocates a fresh root budget. If no completed result exists, return its current state rather than silently redispatch. Pure evidence/catalog/status GETs do not create a paid attempt. Search/SQL/symbol requests that create an execution ledger use the same keyed acceptance rule. SDK/CLI generate a key once per logical invocation and retain it across transport retries.

HTTP 400 means malformed input, 401 absent/invalid identity, 403 an authorized-to-know operation is denied, 404 nonexistent or hidden resource, 409 conflict, 412 stale revision, 422 schema/policy validation, 429 quota, 503 unavailable dependency. Do not distinguish hidden from nonexistent IDs. Application result status remains the domain enum. Polling and SSE never emit raw secrets, private prompts or unauthorized evidence. Readiness fails when required auth/policy/store is unavailable; liveness reveals no topology or secrets.

Browser sessions use secure HttpOnly cookies where applicable, CSRF protection for cookie-authenticated mutations, explicit CORS/origin allowlists and session expiry. Render source text, Markdown previews, model output and node descriptions as untrusted content without executable HTML. A browser token never grants administrative rights absent the same server role check. Content security policy and download handling are tested with synthetic hostile payloads.

## REST operations

All listed data routes are under `/v1`. `Reader` means an authenticated principal with operation-specific scope, not unrestricted read access.

| Method and route | Request and response | Authorized actor |
|---|---|---|
| POST /query | QueryRequest -> ResultEnvelope or accepted run receipt for asynchronous preference | Reader |
| POST /search | Query, source IDs, retrieval mode, bounded limit -> ranked authorized EvidenceBatch | Reader |
| POST /sql | Source/view selector, validated query/parameters, limits -> CalculationEvidence and bounded rows | Reader with SQL grant |
| POST /symbols | Source/commit/identifier selector -> commit-pinned evidence | Reader with code grant |
| POST /history | Source/fact selector and as_of -> temporal evidence, P1 feature-gated | Reader with history grant |
| GET /evidence/{id} | Evidence view with current permission and freshness | Reader |
| GET /runs/{id}; POST /runs/{id}/cancel | Run status or cancellation receipt | Run owner/operator with scope |
| GET /sources; GET /sources/{id} | Authorized source catalog/config without secrets | Reader or resource admin as appropriate |
| POST /sources; PATCH /sources/{id} | Approved connector/config/credential_ref -> source ID and revision | Resource admin |
| GET /connectors | Approved connector manifests and capabilities | Resource admin |
| POST /sources/{id}/validate | Bounded validation request -> job receipt | Resource admin |
| POST /sources/{id}/discover | Bounded schema discovery -> schema or job receipt | Resource admin |
| POST /sources/{id}/preview | Bounded sample and mapping revision -> redacted Preview | Resource admin with source read grant |
| GET /sources/{id}/mappings; POST /sources/{id}/mappings | Mapping version catalog or validated mapping -> revision | Resource admin |
| POST /sources/{id}/publish | Reviewed config/mapping/sample revisions -> active source receipt | Resource admin |
| GET /sources/{id}/health | Sanitized HealthReport | Authorized operator/admin |
| POST /sources/{id}/sync | Bounded backfill/replay options -> job receipt | Resource admin |
| POST /sources/{id}/pause; /resume; /retire | Expected revision -> lifecycle receipt | Resource admin |
| GET /jobs/{id}; GET /jobs/{id}/events | Status or sanitized SSE progress | Authorized job owner/operator |
| GET /nodes; GET /nodes/{id} | Authorized minimal catalog/description | Reader with node grant |
| GET /nodes/{id}/versions; POST /nodes/{id}/versions | Version catalog or bounded declarative package -> draft revision/hash | Reader or node author respectively |
| POST /nodes/{id}/validate; /test | Exact draft/version/hash and fixture request -> report/job | Node author/tester with all source grants |
| POST /nodes/{id}/publish | Reviewed hash/test receipt/expected pointer revision -> publication | Reviewer/publisher |
| GET /nodes/{id}/bindings; PUT /nodes/{id}/bindings | Alias map/revision or reviewed resource grants -> binding revision | Authorized reader or resource admin respectively |
| POST /nodes/{id}/rollback | Published target version/expected pointer revision -> publication | Reviewer/publisher |
| POST /nodes/{id}/runs | NodeInvocation -> ResultEnvelope or run receipt | Analyst/operator with node and source scope |
| GET /workflows; GET /workflows/{id} | Authorized workflow catalog/version | Reader |
| POST /workflows; POST /workflows/{id}/versions | Validated DAG with exact pins -> immutable version receipt | Authorized workflow author/publisher |
| POST /workflow-runs | WorkflowInvocation -> run receipt | Analyst/operator with workflow/node/source scope |
| GET /workflow-runs/{id}; POST /workflow-runs/{id}/cancel | Status or cancellation receipt | Authorized run owner/operator |
| GET /approvals/{id}; POST /approvals/{id}/decision | Sanitized proposal or human decision with digest/revision/reason -> receipt | Authorized approver with separation-of-duty checks |
| GET /healthz; GET /readyz | Minimal health state. These two routes are unversioned. | Deployment health identity/profile |

The additional SQL/symbol/history and run routes make the PRDs' capability parity concrete. They introduce no new product operation. Resource reauthentication uses a config credential-reference revision; it cannot reset the cursor. Bindings never duplicate source registrations.

## MCP parity

| Tool | Same domain operation |
|---|---|
| context_query | Engine.query |
| context_search | Authorized hybrid/exact search |
| context_read | EvidenceService.resolve |
| context_sql | Approved read-only SQL |
| context_symbols | Commit-pinned code navigation |
| context_history | Temporal history, feature-gated P1 |
| context_node_list | Authorized minimal catalog |
| context_node_describe | Authorized selected definition/schema |
| context_node_run | Engine.invoke |
| context_workflow_run | Engine.start_workflow |
| context_run_status | Authorized run status/results |

MCP resources expose authorized evidence only. Negotiate the protocol version and advertise only supported capabilities. Use read-only stdio and authenticated Streamable HTTP profiles. Administrative mutation and human approvals are absent from default model tools. MCP descriptions/results are untrusted data. The SDK must enforce audience/resource checking explicitly where upstream requires configuration. Package version alone is insufficient evidence.

## Python SDK and CLI

The Python `raggard` SDK wraps these operations with domain-owned request/result types and authenticated client configuration. Async query, search, read, SQL, symbols, history, node invocation and workflow execution have equivalent errors and cancellation behavior. Local embedding uses the same identity/policy facade and cannot bypass the broker.

CLI roots are `raggard query`, `ingest`, `eval`, `doctor`, `resource`, `node`, `workflow` and human `approval`. Resource subcommands cover add/test/discover/preview/map/publish/sync/health/pause/resume/retire/reauth. Node subcommands cover list/describe/validate/test/publish/bind/rollback/run. Workflow subcommands cover validate/publish/run/status/cancel. Credentials come from configured references or protected input, not command-line secret arguments. JSON output preserves domain schema. Exit 0 indicates completed requested operation, 2 invalid input, 3 denied, 4 unavailable, 5 partial/budget exhaustion and 6 conflict. Accepted asynchronous requests return 0 with a run/job receipt, not a false completed result.

## Parity tests

For every overlapping operation, send equivalent synthetic requests through HTTP, MCP, SDK and CLI. Normalize only transport envelopes and volatile timestamps. Compare status, authorized evidence, configuration pins and usage semantics. Test invalid arguments, current revocation, missing source and cancellation. UI end-to-end tests cover setup, authoring and human approval. Administration being absent from MCP is an intentional security boundary, not a parity defect.
