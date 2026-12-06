# Workflow and approval contract

Status: proposed. Covers WF-01 through WF-04, companion section 6 and core shared budget requirements.

## Definition and validation

`WorkflowVersion` contains workflow ID, semantic version, digest, exact node versions, named input/output schemas, typed edges, deterministic conditions, reducing budget ceilings and approval barriers. Edges declare source field paths, destination ports, required flags and classification constraints. Validate acyclic topology, required inputs, mapping types, bindings, permissions and budgets before dispatch.

P0 conditions are a bounded expression tree over validated scalar fields. Supported operators are equality, ordered comparison, boolean conjunction/disjunction and membership in literal lists. No function calls, arbitrary evaluation, external I/O or unbounded iteration. P1 bounded loops and scheduling require separate safety tests and remain disabled in P0.

Each ready node receives its own context, scratch namespace and child budget under the same root ledger. Only explicitly mapped structured fields and reauthorized evidence cross edges. No implicit transcript, hidden reasoning, private scratch or memory inheritance. The entire upstream result remains untrusted data even after schema validation. Missing required fields halt dependent branches. Independent branches may finish, with partial status and missing inputs explicit.

## Durable execution

An accepted run pins workflow/node versions and mapping hashes. Step attempts have unique IDs, state revisions, lease owner, expiry and fencing token. Completion commits validated result references, usage reconciliation state, next ready jobs and audit in one transaction. A replaced worker cannot publish with an old fence. External calls occur outside transactions.

Retries are bounded safe reads. A new provider attempt requires a new reservation. If a provider result is ambiguous after timeout, retain its reservation and record ambiguity. Never advertise exactly-once remote execution. Replay uses durable outcomes when available. Cancellation closes admission, marks descendant jobs, signals workers and rejects late publication. It never silently resets budget.

## Human approval

An `ApprovalRequest` includes run/step, proposal digest, input/evidence/configuration digests, policy and decision revisions, affected scope, required approver role, requester, accountable owner, conditions, compensating controls and expiry. The model can produce a proposal only. The deterministic human decision endpoint records approve, deny or request_info with actor, timestamp and reason. Sensitive exception and policy workflows reject self-approval.

The decision transaction compares the expected revision and proposal digest, rechecks approver rights and appends a decision record. Approve atomically enqueues resume for the approved dependent path. Deny terminates that dependent path and records the denied outcome. Request_info keeps it blocked and requests a new proposal/review; it grants no authority. A conflicting second decision returns conflict. An identical idempotent retry returns the original receipt. Resume rechecks principal/approver authority, current node/resource state, evidence freshness, proposal revision, expiry and provider policy. Changed evidence requires a fresh proposal and approval. Expired exceptions cannot renew or authorize later actions.

Approval waits retain no worker. Proposed clock semantics preserve the core 60-second active execution allowance and separately configure durable workflow/approval calendar expiry. Waiting consumes no active execution time, but consumed tokens/calls/cost never reset. This interpretation requires architecture approval. Without an approved expiry policy, a workflow that exceeds its configured root deadline fails closed.

Approval records do not authorize autonomous remediation, containment or source mutation. The MVP produces recommendations and decision records only.

## Five initial templates

| Template | Input and output contract | Required negative behavior |
|---|---|---|
| Threat analysis | Event, telemetry, assets, approved intelligence/playbooks. Return observations, hypotheses, severity proposal, evidence, confidence meaning and missing data. | Missing/stale telemetry stays explicit. No active exploitation or containment. |
| Event adjudication | Event/analysis, deterministic rubric and authorized historical decisions. Return true_positive, benign_positive, false_positive or inconclusive proposal plus rationale and reviewer state. | Missing evidence yields inconclusive. High impact escalates to a human. |
| Recommendations | Findings, controls, constraints and approved remediation catalog. Return prioritized proposals with impact, effort, prerequisites, evidence and operational uncertainty. | No execution or invented catalog action. |
| Exceptions | Request, policy revision, risk, scope, owner, compensating controls and expiry. Return approve/deny/request_info recommendation and separate human decision state. | The model cannot approve or change policy. Expiry/revocation denies reuse. |
| Reporting | Authorized finalized and provisional results, aggregation scope and template. Return deterministic metrics, narrative, citations, coverage and as-of timestamp. | Default final decisions only; pending counts separately labeled; no fabricated totals or restricted data. |

All template result schemas contain schema_version, node/version, status, evidence_ids, warnings, missing_data, trace_id and confidence meaning. Confidence is not a calibrated probability without measured calibration. Adjudication proposal, reviewer decision and eventual outcome are distinct records.
