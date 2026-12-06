# Database and persistence contracts

Status: proposed. PostgreSQL is the custom contender's canonical metadata store. Platform adoption may replace mechanisms only if these observable integrity/recovery contracts pass.

## Keys and roles

Every tenant-owned row has `tenant_id`. Primary/unique keys and foreign keys include it. Runtime roles are non-owner, non-superuser and cannot bypass RLS. Apply RLS and explicit tenant predicates together. Set tenant context transaction-locally from authenticated identity, clear it on transaction completion and test pooled connection reuse. Background jobs carry a validated tenant/run scope; migration credentials never enter runtime containers. Enforce RLS on partitions and views as well as base tables. Unauthorized counts and existence must not leak through ranking, joins or errors.

## Tables and ownership

| Owner | Tables and key relations |
|---|---|
| Identity/policy | tenants, principals, source_acl and policy revisions. Source ACL joins include tenant/source/principal or approved role. |
| Resources | sources, connector_types, resource_configs, credential_refs, mapping_versions, sync_checkpoints, ingestion_jobs, tombstones. Configurations and mappings are immutable revisions linked to one source. |
| Evidence/knowledge | source_versions, documents, spans, embeddings, symbols, facts, fact_evidence. All point to canonical tenant/source/version. Facts retain valid_from/to, recorded_at, uncertainty and supersession. |
| Nodes | node_definitions, node_versions, node_publications, resource_bindings. Unique tenant/node/semver with immutable digest; active publication pointer has revision. Bindings reference source IDs rather than cloned sources. |
| Workflow/governance | workflow_versions, workflow_edges, workflow_runs, node_runs, approval_requests, decision_records. Workflow versions pin exact node versions and mapping hashes. Decisions append and reference immutable proposal digest/revision. |
| Execution | runs, tool_events, budget_accounts, budget_reservations, run_step_attempts. Root budget row plus unique dispatch IDs provide atomic reservation and idempotent reconciliation. |
| Memory/audit | scoped_memory, audit_events. Memory key includes tenant/node/principal-or-sharing-policy/namespace/version compatibility. Audit records include actor/action/version/grant/trace/outcome/time. |

Connector type definitions that contain no tenant data can be global operator-managed configuration. Tenant-approved installations/configuration and secrets remain tenant scoped. JSON stores whole immutable manifests and validated payloads. Independently queried, constrained or updated fields use typed columns. Exact SQL migrations are deferred until approval and the backend decision.

## Transactions and indexes

- Resource publication commits snapshot visibility, processing result, checkpoint and audit after all required staged artifacts are durable. Unpublished artifacts are inaccessible.
- Node publication/rollback compares expected revision, updates active pointer and appends audit in one transaction.
- Workflow step completion compares lease fence/revision, saves validated result references and enqueues successors in one transaction.
- Approval appends decision and resume job atomically after current policy checks.
- Budget reservation locks ancestors in stable order, tests caps/cancellation/deadline, records unique dispatch and increments reservations atomically. Reconciliation is idempotent.
- Revocation commits denying state/policy epoch before cleanup jobs. Physical deletion may lag; visibility must not.

Indexes support tenant/source/native_id/revision uniqueness, ACL lookup, source-version evidence resolution, active publication pointers, ready jobs by state/available_at, leased jobs by expiry, run/step/attempt uniqueness, and scoped memory by namespace/retention. A partial ready-job index limits polling cost. Time/validity indexes support temporal queries when P1 enables them. Avoid holding database locks during network I/O.

## Blobs, graphs and secrets

Blob addressing includes tenant and content hash. Deduplication cannot expose cross-tenant existence. Immutable source bytes stay authoritative where retention permits; graphs and indexes are derived and reconstructible. Graph vertices carry tenant-qualified canonical fact/evidence IDs. Graph backend must enforce authorization before traversal/ranking or fail the adoption gate.

Secret ciphertext lives outside ordinary resource configuration. Local secret storage requires an external encryption key, authenticated encryption, key version, rotation and restricted worker access. The implementation chooses a maintained cryptographic library after dependency review. Do not invent cryptography. Optional Vault/KMS adapters must preserve reference semantics. Backup design separates encrypted secret material from key recovery and never stores plaintext secrets.

## Retention and restore

Default audit metadata retention is 30 days, configurable by approved policy. Raw prompts/source contents are excluded from logs by default. A legal hold can retain bytes while access stays revoked. Dedicated audited retention jobs may delete eligible records; ordinary application roles cannot rewrite decision history. P0 supports package/configuration and required metadata JSONL export plus operational restore. FR-16 full normalized/graph JSONL/Parquet portability is P1, but platform adoption requires sufficient exportability before selection.

Backups include metadata, published blobs, version mappings, policy/revocation state and approval/budget checkpoints. Restore into a network-isolated environment. Reconcile current revocation/identity policy before enabling reads, expire stale leases and invalidate active sessions/approvals where freshness cannot be established. RPO 24 hours and RTO 4 hours require timed drills. Document forward migrations and recovery/rollback paths; destructive schema changes require separately approved migration plans.

A backup can predate revocation. Recover newer revocation events from an independently retained policy journal or authoritative source before enabling reads. If that reconciliation is unavailable, remain fail closed. An older backup alone cannot establish current access. Transactional governance changes include durable audit insertion; if that audit write fails, the change rolls back. Data-plane disclosure requires a durable bounded audit admission event before release. Telemetry exporter failure may degrade observability but cannot silently drop required audit records.
