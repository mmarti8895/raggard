# ADR 0006. Canonical sources and durable transitions

Status: proposed. Sources: FR-02/03/08/12/16, RIH-04/05, SCN-04 and WF-02/03.

Use one source identity and checkpoint across all node bindings. Tenant-composite keys, RLS and non-owner runtime roles protect relational ownership. Original source versions and evidence remain canonical; embeddings and graph facts are replaceable views with canonical lineage.

Use PostgreSQL leased jobs with fencing, bounded retries and dead letters. Publication commits durable snapshot visibility and cursor together. Quarantine stores replayable positions before acknowledging affected records. Node rollback changes an active pointer. Workflow completion and human decision commit successors/resume jobs atomically. External I/O never occurs inside those transactions.

Backups preserve policy/revocation and approval/budget state alongside metadata/blobs. Restore remains isolated until current access policy is reconciled. Restore cannot replay stale grants or approve an expired proposal. Retention can preserve held bytes while reads stay revoked.

Reject separate source registries, default event-sourcing infrastructure and external queue services without evidence of need. Verification requires crash injection at each commit boundary, duplicate delivery, stale lease publication, cross-tenant foreign keys and timed RPO/RTO drills.
