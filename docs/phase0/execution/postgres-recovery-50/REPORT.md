# Durable handoff from a saved checkpoint

RG-P0-PG-RECOVERY-50, December 20, 2026. Base 6982355. Partial [4.2](../../../../openspec/changes/rg-p0-deps/tasks.md) for CORE-009, CORE-011, CORE-012 and HUB-024 after 1.1 and [Portability-45](../postgres-portability-45/REPORT.md). The lead owns the isolated SQL fixture, receipt assertions and this directory. No production migrations, live decisions, customer data or external services.

## Acceptance plan

Use the two verified adapter exports as inputs to an independent logged PostgreSQL representation. Compare the canonical payloads before and after an interrupted shutdown and WAL recovery. Verify scoping, duplicate import, approval and job atomicity, grant withdrawal, expiry, cancellation, worker replacement, replay and consumed budgets against the [workflow](../../../contracts/workflows.md) and [database contracts](../../../contracts/database.md). Require a separate test for an abandoned transaction. Reject an unreviewed profile or residual owned process.

Review one selected immutable bytes to retain the original evidence digest. Separate the read-only payload from the mutable grant, decision and job. Review two selected a dedicated disposable cluster in the reviewed WSL profile. Keep the three preflights, identity checks and supervisor cleanup. The old adapter matrix remains unchanged. The test clock advances by explicit fixture ticks.

## Observed behavior

The [isolated run](REPRODUCE.md) used the reviewed server and libpq 16.16, psycopg 3.3.9 and 38 pinned wheels. The [receipt](observations.json) records all three preflights and cleanup for both postmasters. The [SQL fixture](../../../../evaluation/dependencies/postgres_controls/recovery.sql) imports existing adapter exports. It does not rerun the earlier adapter matrix.

- Two 305-byte records survived immediate shutdown and logged redo with unchanged hashes, evidence coordinates, pending review writes and balances of 72 and 51. Duplicate imports inserted zero rows. Two mismatched scopes were rejected. Each reader initially saw one row. A withdrawn grant stayed withdrawn through restart.
- A dropped connection rolled back both decision and job. Four invalid decisions produced no transition. Denial created no job. Retrying approval left one decision and one job. An uncommitted change of both jobs to complete rolled back on restart.
- Claim counts and fence values progressed through 1, 0 and 2. Only the replacement worker published. The old fence, changed revision, withdrawn grant, wrong worker, expired approval, exact lease deadline, cancelled work and duplicate completion all produced zero publications.

The initial receipt checks rejected simulated lost state and missing redo. Independent review prompted a lease boundary case, rollback-only denial, revision change and stronger identity checks. A second review reproduced three false passes with altered records, a string redo flag and an extra PID. The [offline verifier](../../../../evaluation/dependencies/postgres_controls/test_recovery.py) now rejects all three, recalculates the payload hashes and balances and checks the launcher pins against both inputs and SQL.

~~~powershell
$env:PYTHONDONTWRITEBYTECODE='1'
$env:COVERAGE_FILE="$env:TEMP/rg50.coverage"
$files=@('evaluation/dependencies/postgres_controls/test_recovery.py','evaluation/dependencies/test_assets49.py')
uvx --offline ruff check @files
uvx --offline ruff format --check @files
uvx --offline --python 3.13 mypy==1.18.2 --cache-dir "$env:TEMP/rg50-mypy" --explicit-package-bases --check-untyped-defs @files
uvx --offline coverage run --branch -m unittest evaluation.dependencies.postgres_controls.test_recovery evaluation.dependencies.postgres_controls.test_portability_profile evaluation.dependencies.postgres_controls.test_portability_cases evaluation.dependencies.postgres_controls.test_wsl_profile evaluation.dependencies.test_assets49 evaluation.dependencies.test_mcp_closure evaluation.dependencies.test_document_portability
uvx --offline coverage report --include='*test_recovery.py,*test_assets49.py' -m --fail-under=100
~~~

41 tests passed. Ruff checks, formatting and mypy passed. Changed Python receipt checks covered all 122 statements and 16 branches across the two files. SQL behavior was observed against the live temporary cluster.

## Migration boundary

Copying a completed export costs one insert per unique key and storage proportional to its original bytes. In-flight migration is still high cost. A replacement needs a consistent export point, a mapping for outstanding work, a cutover and rollback path, authenticated approvals, real budget accounting and concurrent lease arbitration. This controller supplies synthetic decisions, explicit ticks and sequential workers. Restoring the grant uses the same revision. A database process restart on tmpfs establishes no power-loss guarantee. Keep 4.2 open.
