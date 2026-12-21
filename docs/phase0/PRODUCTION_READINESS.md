# Phase 0 release decision register

**BLOCKED — EXTERNAL PREREQUISITES REMAIN** · 21 December 2026 · baseline `8020d3a`. Neither Phase 0 acceptance nor production implementation or deployment is approved. Do not distribute these candidates. Local evaluation remains the supported scope.

OpenSpec is the unit of counting. The four active spec-driven changes have 20/35 verified tasks. The [archived changes](../../openspec/changes/archive) with names containing `rg-p0-` contribute 9/9. That gives **29/44 (65.9%)**. The separate local CLI is excluded. No parent checkbox was earned by this follow-up. [ADR 0014](../adr/0014-phase-zero-tracks.md) and [ADR 0015](../adr/0015-phase-zero-qualification.md) preserve the dependency graph.

Use the [verification matrix](VERIFICATION_MATRIX.md) for each ID's implementation commits, environment, exact replay, expected and observed results, digest and review. Read [security remediation](SECURITY_REMEDIATION.md) before any rerun. The [original register](execution/parallel-tracks.md) and [backlog](../../tasks/backlog.yaml) retain the requirement IDs and owner assignments. Historical evidence remains valid only within its stated inputs. Unrun acceptance checks have no result, build or digest.

## Executable order and open decisions

A means an engineering defect, B local configuration, C missing verification, D supplier or external dependency, E hardware, F owner decision, G mandatory human review and H restricted security or authorization scope. A downstream gate inherits the upstream blockers shown. Do not repeat a blocked step without a changed input.

### [RG-P0-DEPS](../../openspec/changes/rg-p0-deps/tasks.md) · dependency evaluator · 13/23

CORE-009, CORE-011, CORE-012 and HUB-024. All ten items below remain unchecked.

| ID and prerequisites | Verified boundary | What is required next |
|---|---|---|
| 2.4 · 1.1, 2.1 | [Native-40](execution/native-40/REPORT.md) resolves archive differences, not origin. Historical server and Pop binaries stay excluded. | D/G. Obtain supplier build evidence for the missing three pairs and zstandard, or qualify pinned builders and separately verified rebuilds. Require signed vendor fixes or reviewed applicability, binary linkage, final Compose inventory, corresponding-source delivery and independent notices review. |
| 2.5 · 2.1, 7.6 | [Build-only schema check](execution/image-inventory/runtime.md) keeps the held Python image out of one private variant. [All original layers](execution/image-inventory/members.md) and [model evidence](execution/assets-49a/REPORT.md) remain inputs only. | B/D/F. Use the two-service variant as the starting point. Obtain authenticated Node and database builds and model supplier attribution, identify final application, model, tokenizer and runtime digests, complete SBOM, licenses and disposition. Require a reviewed Docker host and exact service images for startup, health, shutdown and cleanup. A namespace check covers only the schema command. |
| 3.1 · 1.1 | [Static application exclusion](execution/cache-exclusion/REPORT.md). The safety review confirms caller gaps. | H. Keep DSPy, DiskCache and recursion disabled. Obtain an independently permitted scope for remaining callers with exact inputs, boundaries, command and criteria. Preserve the [host rejection](execution/containment-scope-06/REPORT.md). |
| 3.2 · 3.1 | [Guest preflight](execution/distribution/worker.md) only. Current WSL identity lacks delegated KVM. | E/H. Provide reviewed hypervisor closure, delegated host controls, pinned broker, controller, guest and worker. Verify allowed and denied cases, cancellation, aggregate limits, isolation and cleanup on failure. The database test environment cannot qualify a worker. |
| 3.4 · 1.1 | [Local MCP checks](execution/mcp-sessions/stream.md) recheck after progress. Preserve [Singer isolation](execution/singer-resolution-08/REPORT.md), [DSPy provenance limits](execution/dspy-metadata-09/REPORT.md) and [optional Graphiti exclusion](execution/compatibility-04/REPORT.md). | D/F/H. Require reviewed issuer and ingress, a selected importer contract and exact selected package evidence. Verify disconnect, final transport handoff, audit durability, schema compatibility and selected checkpoint versions. No hosted identity or optional activation. |
| 4.2 · 1.1, 7.3 | [PostgreSQL recovery](execution/recovery-multi/JOINS.md) covers two fixed reads. | C/D/F. Require selected and qualified replacement parents and exact migration inputs below. Replay each missing contract with its changed closure and compare authorized content, accounting, evidence and cost. |
| 5.1 · 2.5 and policy | [Draft label set](execution/labels/README.md) remains unfrozen. No hosted call. | D/F/G/H. Confirm actual billing status and resolve revoked OAuth before sign-in or prompts. Keep paid usage at $0. Freeze model and corpus identities only after qualification, fresh private families, two independent human reviewers and adjudication. |
| 5.2 · approved protocol | [Development only](execution/labels/protocol.md). Ubuntu 24.04.5 WSL, 24 available processors and 16,332,960 KiB RAM. | E/F. Supply Linux with 8 vCPUs, 32 GiB RAM, SSD and an approved access route. Prefer retaining thresholds. A revised protocol needs independent review and explicit approval. |
| 6.1 · preceding checks | Individual reviews linked in the matrix. | D/G/H inherited. Submit the complete selected set for independent security, maintenance, license, compatibility and replacement review. Resolve findings and rerun affected tests. |
| 6.2 · 6.1 | Partial accounting and evidence only. | F/G inherited. Record exact accepted set, approver and time after review. Reconcile backlog, traceability and OpenSpec and rerun planning validation. |

### Replacement scope for 4.2

Use the [60-wheel migration routes](execution/migration-53/REPORT.md) and [risk assessment](execution/maintenance-02/migration/assessment.json). A candidate version is not a qualified replacement. Costs are conditional design estimates. Preserve unchanged receipts, including [document portability](execution/document-portability-47/REPORT.md).

| Selected parent | Missing comparative replay | Migration risk |
|---|---|---|
| FastAPI 0.165.1 | Same HTTP requests, size limits, multipart, disconnect, replay, browser controls and idempotency on approved replacement | Medium |
| MCP 2.3.0 | Same SDK, HTTP and MCP cases including cancellation, replay, visibility and resource scope through approved ingress | Medium |
| Pydantic 2.14.4 | Compare strict fields, duplicate keys, depth, aliases, reference policy, canonical schemas and round trips | Medium, high for persisted semantics |
| Psycopg 3.3.9 | Second qualified real driver, parameter types, preparation, rollback, cancellation, pool reuse and tenant reset | Medium |
| LangGraph 1.2.25 | Matched live DAGs, pending tasks, approval lifecycle and evidence accounting across actual engines | High for live work |
| langgraph-checkpoint-postgres 3.1.3 | Independently qualified source and destination versions, scoped reload and interrupt replay beyond the fixed join | High for live state |

### Other active changes

| Change, owner and open ID | Prerequisite, evidence and next action |
|---|---|
| [Foundation](../../openspec/changes/rg-p0-foundation/tasks.md) 5/6 · architect · 1.3 | C/F/H. Local 2.1–2.3 and [wheel checks](VERIFICATION_MATRIX.md#clean-build-replay) passed. Require independent acceptance of exact inputs, explicit authorization for submission to a review branch, and green hosted CI on that revision. Keep [real transport dependencies](../../openspec/changes/rg-p0-foundation/qualification.md#limits) and RG-GATE-IMPLEMENT separate. |
| [Platform](../../openspec/changes/rg-p0-platform/tasks.md) 1/3 · dependency evaluator · 1.2 | D/E/F/G/H via RG-P0-DEPS. Preserve the [local baseline](platform-results/README.md). Compare RAGFlow, TrustGraph and lightweight retrieval on the same approved host, labels, sources, permissions, questions, budgets and model inputs with raw observations. |
| Platform 1.3 | After 1.2, require independent scoring and reviewed subsystem ADRs under the 80-point rule and every mandatory gate. No winner. |
| [Runtime](../../openspec/changes/rg-p0-runtime/tasks.md) 1/3 · context engine engineer · 1.2 | D/H via RG-P0-DEPS. Run both selected engines under the same PostgreSQL workload after clearance. The fixed handoff cannot establish durable equivalence or timed recovery targets. |
| Runtime 1.3 | After qualification, 1.2, provider and worker clearance, verify fallback, broker and budget enforcement and record a reviewed decision. Keep [preliminary observations](runtime-results/REPORT.md) separate. |

## Next phase

After dependency acceptance, run platform and runtime comparisons in parallel where their respective prerequisites permit. Resolve the ADRs before seeking the implementation gate. Once approved, start with a single authorized question, source and verifiable citation plus a denied principal across SDK, CLI, HTTP and MCP. A deployment decision is separate. No release, push, PR, merge or archive occurred.
