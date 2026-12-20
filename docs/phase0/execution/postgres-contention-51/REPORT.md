# Overlapping approvals and worker handoff

RG-P0-PG-CONTENTION-51, December 20, 2026. Partial [4.2](../../../../openspec/changes/rg-p0-deps/tasks.md) for CORE-009, CORE-011, CORE-012 and HUB-024. The lead owns this directory and [receipt checks](../../../../evaluation/dependencies/postgres_controls/test_contention.py). The inputs are the [workflow contract](../../../contracts/workflows.md), [Recovery-50](../postgres-recovery-50/REPORT.md) and its pinned synthetic exports.

## Failure and correction

Plan review one selected two independent connections to the isolated temporary server. Review two required direct observation of each blocking edge with pg_blocking_pids before releasing the first transaction. An independent reviewer checked the composed child and launcher hashes and identified the possible decision visibility gap. The [procedure](REPRODUCE.md) has bounded lock, statement and process deadlines. No sleeps determine who wins.

The [first live run](initial.json) failed the identical retry assertion. Both requests approved the same proposal. Only the first received success even though a single job was correctly queued. The behavior is consistent with [PostgreSQL 16 Read Committed](https://www.postgresql.org/docs/16/transaction-iso.html#XACT-READ-COMMITTED). A conflicting insert can be skipped while the statement's earlier snapshot still cannot see the winning row.

The test controller now starts a transaction and locks the owner's access row in a separate statement before calling decide. The waiting session takes a fresh statement snapshot after acquiring the lock. The underlying Recovery-50 SQL remains pinned. Calling decide directly without this transaction still has the observed limitation. Reproduce the first variant by removing the transaction and its SELECT in approval and dedenting the return. The offline test reconstructs both child hashes.

## Verified results

The [corrected run](observations.json) recorded all seven blocking edges and one clean shutdown. Both runs used the same profile and SQL. Only the identical decision result changed among the measured outcomes.

| Overlap | First and second results |
| --- | --- |
| Same approval | Both received success. Two owners had two total decisions and two jobs. |
| Conflicting denial | Approval succeeded. Denial returned conflict. |
| Competing claims | First claimant received fence 1. Second received no lease. |
| Replacement and delayed publication | Replacement received fence 2. Old claimant published zero rows. |
| Grant withdrawal during publication | One grant was withdrawn. Waiting publisher wrote zero rows. |
| Cancellation during publication | One job was cancelled. Waiting publisher wrote zero rows. |
| Duplicate completion after restoring the original grant | Only fence 2 published the original alpha digest, once. Bravo remained cancelled. |

The added cost is one row lock and one additional statement per approval. This serializes requests for a synthetic owner. A real cutover still needs a selected replacement, authenticated approval records, mapping per workflow, usage reconciliation, audit and rollback. Each case verified one ordering at Read Committed with a controller clock. This establishes neither general serializability nor production authorization. Keep 4.2 open.

~~~powershell
$env:PYTHONDONTWRITEBYTECODE='1'
$env:COVERAGE_FILE="$env:TEMP/rg50.coverage"
$files=@('evaluation/dependencies/postgres_controls/test_recovery.py','evaluation/dependencies/postgres_controls/test_contention.py','evaluation/dependencies/test_assets49.py','evaluation/dependencies/test_assets49a.py','evaluation/dependencies/test_assets49b.py')
uvx --offline ruff check @files
uvx --offline ruff format --check @files
uvx --offline --python 3.13 mypy==1.18.2 --cache-dir "$env:TEMP/rg50-mypy" --explicit-package-bases --check-untyped-defs @files
uvx --offline coverage run --branch -m unittest evaluation.dependencies.postgres_controls.test_recovery evaluation.dependencies.postgres_controls.test_contention evaluation.dependencies.postgres_controls.test_portability_profile evaluation.dependencies.postgres_controls.test_portability_cases evaluation.dependencies.postgres_controls.test_wsl_profile evaluation.dependencies.test_assets49 evaluation.dependencies.test_assets49a evaluation.dependencies.test_assets49b evaluation.dependencies.test_mcp_closure evaluation.dependencies.test_document_portability
uvx --offline coverage report --include='*test_recovery.py,*test_contention.py,*test_assets49*.py' -m --fail-under=100
~~~

52 offline regressions passed. The five changed Python files covered 251 statements and 24 branches without a miss. Ruff formatting and lint and mypy passed. These numbers describe the offline checks. The live database evidence comes from the two receipts.
