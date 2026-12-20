# ADR 0010. Prefer HNSW for asynchronous pgvector evaluation

RG-P0-PG-HNSW-31, December 18, 2026. The owner selected this preference within RG-P0-DEPS task 3.3 for CORE-009, CORE-011, CORE-012 and HUB-024. It extends [ADR 0009](0009-postgresql-only.md). Architecture adoption remains proposed.

The [evaluation profile](../../evaluation/dependencies/postgres-index.json) selects direct `async_hnsw` with cosine distance and pgvector's vector type. The [WSL run](../phase0/execution/postgres-wsl-29/REPORT.md) exercised setup, writes and nearest search with PostgreSQL 16.16, pgvector 0.8.7 and langgraph-checkpoint-postgres 3.1.3. Direct async flat failed during setup. The successful synchronous bootstrap followed by async operations has unverified upstream support. Preserve both as distinct [observations](../phase0/execution/postgres-dispositions-30/REPORT.md). Do not automatically switch modes on failure.

HNSW is approximate. Keep synchronous flat available as an exact comparison. The three-vector fixture establishes functional behavior only. Measure hybrid recall@20 against the PRD's 85% target on labeled cases before claiming retrieval quality. No production default, migration, package change or performance claim follows from this decision.

## Verification

The [offline checks](../../evaluation/dependencies/postgres_controls/test_dispositions.py) verify the selection against the lock, fixture digest, all five cases and the WSL receipts. The new check failed before the profile existed. Eight local tests passed with 100% statement and branch coverage of test_dispositions.py. The staged WSL index suite passed 62 tests with `/usr/bin/python3.12 -I -B -S evaluation/dependencies/postgres_controls/test_index.py` under the existing WSL profile. Independent review requested the fixture digest check, now included. No new server run was needed because the fixture and selected dependencies are unchanged.

Task 3.3 remains open for authorization, authentication, transport and checkpoint recovery. Direct async flat remains excluded from qualified paths. Reconsider it only with reviewed evidence of a successful direct setup.
