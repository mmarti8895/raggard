# Resource connector contract

Status: proposed. Applies to FR-01 through FR-03, FR-06, RIH-01 through RIH-07 and companion section 4.

## Identity and capabilities

`source_id` is the single resource identity. The hub extends the core source registry. It does not create a parallel resource namespace. A `ResourceConfig` contains connector type/version, endpoint selectors, allowed operations, classification, access mode, mapping revision, schedule, retention, rate/volume limits and a credential reference. It contains no credential material.

P0 families are allowlisted local files, Git, read-only HTTP/OpenAPI, PostgreSQL, S3-compatible storage and explicitly approved MCP. Required formats are JSON, JSONL, CSV, text, PDF and Markdown. Source code is part of core ingestion. DOCX remains optional. A parser can be replaceable; mandatory PDF behavior cannot be dropped because Docling is optional.

`ConnectorManifest` declares schema and API version, supported auth types, operations, endpoint constraints, live/indexed/incremental/scheduled/webhook capabilities, cursor semantics, deletion/ACL semantics, schema discovery support, plugin digest/signature and classification constraints. An unsupported capability returns `unsupported_operation` before I/O. Node packages cannot install plugins.

## Raggard-owned interface

```python
Connector.validate(config: ResourceConfig, scope: AccessScope) -> ValidationReport
Connector.discover(config: ResourceConfig, scope: AccessScope) -> ResourceSchema
Connector.preview(config: ResourceConfig, scope: AccessScope, limit: int) -> Preview
Connector.read(request: ReadRequest, scope: AccessScope) -> EvidenceBatch
Connector.changes(cursor: Cursor | None, scope: AccessScope) -> ChangeBatch
Connector.health(scope: AccessScope) -> HealthReport
```

Every call carries a cancellation deadline and bounded response size. Preview is a real authorized read and applies model/UI minimization. Validation performs bounded connectivity, TLS, read-only privilege and schema probes. It never tests by writing to the authoritative system. Secret resolution occurs only in the broker or connector worker.

`ChangeBatch` contains records, deletions, ACL changes, current/next opaque cursor, source snapshot/revision, observed time, completion flag and bounded diagnostics. A record carries tenant/source/native ID, revision, event and ingestion times, type, classification, source ACL, mapping version and payload reference. Preserve raw bytes or an authorized locator/hash according to retention policy.

## Publication and recovery

Upsert identity is `(tenant_id, source_id, native_id, source_revision)`. At-least-once delivery is expected. A leased job uses a fencing generation so an expired worker cannot publish. Write content to a staged tenant-specific location, validate it, then publish metadata/snapshot and cursor in one database transaction. Orphaned staged blobs are inaccessible and collected later. No cursor acknowledges an uncommitted batch.

Breaking drift quarantines affected records with their source position and mapping revision. A replayable quarantine record must be durable before any checkpoint can move past it. Otherwise the cursor stays before the failure. Recovery applies a reviewed mapping and replays without duplicates. Additive drift may auto-approve only under explicit policy. Never silently coerce critical fields.

Deletion and ACL revocation commit to the authorization path before asynchronous derived cleanup. Live-only access does not imply indexing permission. Polling reconciliation detects missed events. Webhooks in P1 require signatures, timestamp tolerance, deduplication and replay protection. A retry uses exponential backoff with jitter, capped attempts and a visible dead-letter state. Rate limits and pagination do not reset budgets.

## Lifecycle

Draft becomes validating after an authorized validation request. Successful validation becomes ready. Successful mapping/sample/access review permits active. Active can pause or retire. Failed validation cannot activate. Health is separately healthy/degraded/unavailable/unknown; the PRD's `degraded` indication is not an alternate authorization lifecycle. Reauthentication retains cursors. Retirement denies reads immediately and starts the configured deletion/retention workflow. A legal hold prevents physical purge, not permission revocation.

Pause stops new sync work and safely checkpoints/cancels active sync. It does not revoke authorized reads of previously published data. Reads still require fresh ACL evidence and their configured data freshness. Retirement or explicit ACL revocation denies reads. Connector capabilities declare a bounded ACL freshness policy. If the source cannot establish current permission within that policy, reads, previews, cache hits and provider transfers fail closed. No successful old ACL check is an indefinite grant.

OAuth callbacks bind state, PKCE verifier, exact redirect URI, initiating authenticated principal and intended source. State is single-use and expires. Refresh/rotation uses a new secret version without resetting cursor. Reject tokens for a different issuer/audience/resource. Never forward an incoming client token to an upstream service as a confused deputy.

Plugin installation verifies artifact digest, signature and an operator-approved trust root before execution. Trust-root or artifact revocation denies subsequent plugin dispatch. Plugin rollback does not reinstate a revoked signature. Persist verification receipts with exact artifact and policy revision.

## Adapter-specific controls

| Family | Enforced controls and conformance evidence |
|---|---|
| Files | Root allowlist, descriptor-relative traversal, symlink escape defense, bounded file/archive parsing, no ambient host mounts in parser worker. |
| Git | Approved origin/ref, immutable commit IDs, no execution of hooks or repository scripts, submodule/LFS fetching explicitly allowed or rejected. |
| HTTP/OpenAPI | Approved host/port/operation, read-only semantics beyond HTTP verb, DNS/IP validation on connect and each redirect, size/time/page limits, no arbitrary spec-defined server substitution. |
| PostgreSQL | Dedicated non-owner read-only role, approved views, query parser/allowlist plus database enforcement, statement/row limits, unsafe functions and external file/network extensions denied. |
| S3-compatible | Approved endpoint/bucket/prefix and object versions, least-privilege read credentials, paginated reads, explicit change/deletion reconciliation strategy. |
| MCP | Approved server, negotiated protocol, explicit resource/tool allowlist, schemas and descriptions treated as untrusted metadata, no auto-import of tools, per-call scope and output validation. |

All network adapters reject metadata endpoints and unapproved private networks, including IPv6 and redirect/rebinding variants. An administrator may explicitly allow a local database or object store destination. This is a narrow destination grant, not unrestricted private-network access. No redirects carry credentials to an unapproved origin.
