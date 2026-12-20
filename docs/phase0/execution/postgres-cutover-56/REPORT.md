# Transfer a paused graph or roll it back

RG-P0-PG-CUTOVER-56, December 20, 2026. Base 277b7e9. Partial [task 4.2](../../../../openspec/changes/rg-p0-deps/tasks.md) for CORE-009, CORE-011, CORE-012 and HUB-024. This experiment joins the [in-memory graph experiment](../workflow-54/REPORT.md) and [durable target](../postgres-handoff-55/REPORT.md) with the actual PostgreSQL saver. The lead owns this directory and the [regression](../../../../evaluation/dependencies/postgres_controls/test_cutover.py).

## What changed

First review identified three additional wheels after comparing the selected graph and checkpoint dependencies. The [procedure](REPRODUCE.md) keeps the original 38-wheel proof intact. It checks 149 files from LangGraph 1.2.25, prebuilt 1.1.3 and SDK 0.4.14 separately in temporary storage. The run checks for collisions, verifies distribution origins and loads the graph from the extra directory and the saver from the original profile. Second review chose one committed transfer and one rolled back transaction with separate SCRAM logins, row policies and a fresh graph instance after restart. The graph transports only the approved synthetic review document. The application does not change.

## Evidence

The [observations](observations.json) came from a new temporary PostgreSQL 16.16 server with checkpoint 4.3.2 and the PostgreSQL adapter 3.1.3. The controller recorded both pauses. After a clean server restart, the recompiled graphs recovered the pending review and the original available balances. Neither owner could see the other checkpoint. Both recovered document hashes matched the [original exports](../postgres-portability-45/observations.json).

- Alpha committed. The application role saw the transferred bytes and no old checkpoint. The controller kept a mapping from the original framework checkpoint ID. Two authenticated decisions returned one receipt ID. A single fenced completion charged three new units. Alpha ended with 24 spent, seven reserved and 69 available. The original digest, one job, one publication and two journal events survived.
- Bravo rolled back. The role saw the original checkpoint ID and no target. The original graph accepted a negative decision and retained 51 available. The reserve step executed once per owner across both lifetimes.
- The launcher confirmed cleanup twice. Independent review verified the three archived digests and the child hash. It identified duplicate test discovery and the risk of accepting boolean receipt IDs. The corrected checks import the migration module and require integer IDs.

A simulated dual reader failed the initial assertion. The offline run passed 33 tests, Ruff lint and formatting, and mypy. The two new Python regressions covered all 113 statements and 14 branches. These figures exclude the SQL and manual live procedure.

~~~powershell
$env:PYTHONDONTWRITEBYTECODE='1'
$env:COVERAGE_FILE="$env:TEMP/rg55.coverage"
$files=@('evaluation/dependencies/postgres_controls/test_handoff.py','evaluation/dependencies/postgres_controls/test_cutover.py')
uvx --offline ruff check @files
uvx --offline ruff format --check @files
uvx --offline --python 3.13 mypy==1.18.2 --cache-dir "$env:TEMP/rg55-mypy" --explicit-package-bases --check-untyped-defs @files
uvx --offline coverage run --branch -m unittest evaluation.dependencies.postgres_controls.test_handoff evaluation.dependencies.postgres_controls.test_cutover evaluation.dependencies.postgres_controls.test_contention evaluation.dependencies.postgres_controls.test_recovery evaluation.dependencies.postgres_controls.test_portability_profile evaluation.dependencies.postgres_controls.test_portability_cases evaluation.dependencies.test_migration_routes
uvx --offline coverage report --include='*test_handoff.py,*test_cutover.py' -m --fail-under=100
~~~

## Migration cost and limits

This is a sequential observation after commit and rollback. Each transfer copies one canonical record and stores a mapping in the same transaction. Older checkpoint rows remain stored. Removing them is outside this fixture. The synthetic graph already carries a portable document. Translating arbitrary graph internals, nested workflows and outstanding external work requires a reviewed mapping for each version. No deployment, public API or full replacement qualification follows. Keep 4.2 open.
