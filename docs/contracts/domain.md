# Domain and execution contract

Status: proposed. Requirement sources are core PRD sections 4, 6 through 10 and companion sections 5 through 9.

## Caller usage

The following signatures describe Raggard-owned interfaces, not upstream APIs.

```python
result = await engine.query(QueryRequest(query="Where is redaction?", source_ids=(repo_id,)), identity)
result = await engine.invoke(NodeInvocation(node_id="security.threat-analysis", version="1.2.0", input=event), identity)
run = await engine.start_workflow(WorkflowInvocation(workflow_id=workflow_id, version="1.0.0", input=event), identity)
```

The gateway derives `identity` from authentication. JSON callers cannot set it. Each entry point resolves policy and configuration internally. Callers do not orchestrate authorization, budgets, retrieval and evidence validation themselves.

Generic query `source_ids` is a required nonempty explicit selection. Omission and an empty list are validation errors, never an all-sources fallback. This proposed v1 clarification requires architecture approval with the other contracts.

## Core records

| Record | Required fields and meaning |
|---|---|
| AuthenticatedIdentity | tenant_id, principal_id, authentication method, session ID, credential expiry. Created only by a trusted transport adapter. |
| AccessScope | identity reference, policy revision, selected resource grants, node version and binding revision when selected, workflow grants, permitted operations, classification/residency restrictions, expiry. A restriction record, never a bearer permission. |
| QueryRequest | query, source_ids, mode, answer_mode, optional as_of, reducing budget overrides. Reject caller principal, tenant, policy, credential and privileged instruction fields. |
| RunSnapshot | tenant/run IDs, parent ID, node/version/hash or explicit generic mode, binding/policy/config revisions, provider/model configuration, input hash, known snapshot IDs, timestamps and replay limitations. Immutable configuration, current authorization remains separate. |
| BudgetLimits | max_tool_calls, max_model_calls, max_depth, timeout_ms, max_input_tokens, max_output_tokens, max_cost_usd, CPU/memory/output ceilings. Effective minimum of operator, tenant, node, workflow and caller limits. |
| BudgetReservation | reservation_id, root_run_id, child_run_id, dispatch_id, reserved amounts, actual amounts, state, lease/fencing token. Monetary values use fixed decimal units. |
| Evidence | id, tenant/source/native ID, source revision/version, locator, content_sha256, extraction method/version, retrieved_at, ACL/policy revision, classification, freshness, optional valid interval and recorded_at. Authorization metadata is internal and not exposed as grants. |
| Claim | text or typed field path, evidence_ids, supported/unsupported/conflicting status, uncertainty and optional probabilistic support assessment. |
| CalculationEvidence | normalized query, parameter hash or authorized parameters, snapshot IDs, engine/version, result hash, input evidence IDs, row limits. No secrets in query logs. |
| ResultEnvelope | schema_version, run_id, core status, route/reason, answer or typed result, claims, evidence, warnings, usage and trace_id. Node results add version/hash and binding/policy revisions. |
| Error | stable code, safe message, trace_id, retryable flag and optional authorized missing fields. Never reveal hidden node/source existence. |

Identifiers are opaque, tenant-scoped strings. Timestamps are UTC RFC3339. Hashes name their algorithm. Schema validation rejects duplicate keys, excessive nesting, oversized strings and unapproved references. Pagination uses opaque scope-bound cursors and bounded page sizes.

Core result statuses remain `complete`, `partial`, `insufficient_evidence`, `denied`, `budget_exhausted`, `unavailable`. Companion detail uses `reason_code`, including `stale`, `invalid_output` and `missing_required_input`. Durable run lifecycle is a separate field with `queued`, `running`, `awaiting_approval`, `completed`, `failed`, `cancelled`, `expired`. This preserves core status compatibility while distinguishing approval wait and operational state. Invalid typed results never become downstream data.

## Deep operation boundaries

```python
Engine.query(request: QueryRequest, identity: AuthenticatedIdentity) -> ResultEnvelope
Engine.invoke(request: NodeInvocation, identity: AuthenticatedIdentity) -> ResultEnvelope
Engine.start_workflow(request: WorkflowInvocation, identity: AuthenticatedIdentity) -> RunHandle
Broker.dispatch(operation: ToolOperation, run: RunHandle) -> EvidenceBatch
EvidenceService.resolve(ids: tuple[EvidenceId, ...], run: RunHandle) -> EvidenceBatch
Retriever.search(request: SearchRequest, scope: AccessScope) -> EvidenceBatch
Reasoner.run(request: ReasoningRequest, broker: ScopedBroker, budget: BudgetHandle) -> ReasoningResult
MemoryStore.history(request: HistoryRequest, scope: AccessScope) -> EvidenceBatch
```

`RunHandle`, `ScopedBroker` and `BudgetHandle` are process-local references or authenticated worker handles. Models cannot construct them. Workers receive attenuated short-lived dispatch capability tied to a run, operation and resource. A handle never bypasses live policy checks. Provider credentials stay in the gateway or dedicated credential worker.

## Dispatch and revocation

Effective authority is the intersection of principal rights, tenant policy, current resource ACL, node grants, workflow grants and runtime restrictions. Generic mode has no specialized node grants and uses only explicit authorized source selection. Missing or stale authorization fails closed.

1. Resolve the immutable run snapshot. Validate the typed operation against its allowlist.
2. Recheck current authorization, lifecycle, ACL freshness, classification and provider policy.
3. Atomically reserve the root and applicable child budgets with a unique dispatch ID.
4. Dispatch through the approved adapter. The backend independently checks scope.
5. Validate output size, schema and provenance. Recheck authorization before result publication, handoff, display or cache read.
6. Reconcile usage once. Return an explicit partial or failure on cancellation, exhaustion or evidence loss.

Revocation linearizes when its policy revision commits. Any authorization check after that commit rejects the revoked grant. Work already dispatched may finish, but its result is reauthorized before release. Data already sent to a client/provider cannot be recalled. Streaming checks each emitted batch. No absolute recall or billing guarantee is made.

## Shared budgets

Defaults are 30 tool calls, 12 model calls including descendants, depth 2, 60 seconds, 64k input tokens, 8k output tokens and USD 0.50 estimated paid cost. Request overrides only reduce these values. Provider timeouts, retries, repair attempts and child calls consume the same ledger.

Budget reservation and dispatch deduplication share a database transaction. Lock root ledger before child ledger in a fixed order. Reject a reservation if either remaining allowance is insufficient. Cap provider output tokens before sending. Unknown paid pricing disables capped paid execution unless an operator records a conservative rate. Timeout with unknown usage retains the reservation pending reconciliation. Cancellation prevents new dispatch and propagates to active calls. Provider usage can exceed estimates in flight, so record overruns rather than promise an absolute invoice cap.

An approval wait releases its worker, not its ledger. Subject to explicit approval of ADR 0004, active execution time pauses while waiting and separate approval/run expiries limit wall-calendar lifetime. Until that interpretation is approved, enforce the literal configured root deadline and deny resume after expiry. Resume always retains consumed tokens/calls/cost, revalidates policy and freshness, and allocates no fresh root budget.

## Evidence sufficiency

Check evidence existence, tenant/source authorization, immutable version, hash and locator deterministically. Check claim support separately through deterministic derivation or labeled human evaluation and optional model assessment. A valid locator does not prove entailment. Graph edges point to canonical fact/evidence IDs. Prefer original evidence. Do not synthesize confident answers when required evidence is stale, missing or conflicting.
