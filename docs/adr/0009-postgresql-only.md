# ADR 0009. PostgreSQL-only storage evaluation

Owner direction recorded 2026-12-18 for RG-P0-DEPS (CORE-009, CORE-011, CORE-012, HUB-024). Scope is candidate selection. Formal dependency adoption and production approval remain pending.

[Architecture](../../ARCHITECTURE.md) and [ADR 0006](0006-persistence-and-recovery.md) already place durable state in PostgreSQL. Use PostgreSQL for Raggard persistence, checkpoint evaluation and vector retrieval evaluation with pgvector. Do not add a SQLite fallback for local development. The existing PGDG 16.16 and pgvector profiles still need their own qualification.

The SQLite checkpoint adapter added a second backend, aiosqlite and sqlite-vec. The latter has [unresolved distribution rights](../phase0/execution/sqlite-provenance-26/REPORT.md). Drop that path from selection and distribution. No product data migration is involved in this evaluation change. Historical tests, locks and evidence stay available for audit. Reintroduction requires a new explicit decision and reopening license, provenance, delivery and compatibility review.

DSPy 3.5.0 requires DiskCache even with response caching disabled. Keep the PRD's DSPy comparison isolated from the [active profile](../../evaluation/dependencies/postgres.in). Its cache and recursion gates remain closed. Do not omit a required transitive dependency from a DSPy installation or treat this selection as a containment waiver. Standard library availability and third-party internal behavior are separate from application storage policy.

This supersedes the sqlite-vec distribution objective in OpenSpec 2.3 by verified exclusion. It grants no license clearance. [Evidence](../phase0/execution/postgres-only-27/REPORT.md) records the exact selection and remaining checks.
