# Two competing operations on one paused checkpoint

RG-P0-PG-SWITCH-57, December 20, 2026. Base 80ab4f7. Partial [4.2](../../../../openspec/changes/rg-p0-deps/tasks.md) for CORE-009, CORE-011, CORE-012 and HUB-024. The lead owns this directory and [offline checks](../../../../evaluation/dependencies/postgres_controls/test_switch.py). The [previous test](../postgres-cutover-56/REPORT.md) transferred a paused document with no competing writer. This test checks whether a second controller can act on an outdated pause.

## Observed behavior

First review chose one row per owner to serialize the two cooperating controllers. Each takes the row lock before reading the latest checkpoint and comparing it with the checkpoint observed before the wait. Second review required evidence of the actual blocking connection. The [procedure](REPRODUCE.md) reused the verified synthetic graph setup and changed the second database workload. Independent preflight verified the launcher pin and composed child hash.

| Operation holding the lock | Waiting operation | Result after release |
| --- | --- | --- |
| Transfer alpha | Resume graph | The old checkpoint was hidden. The target contained the original document hash and the mapping referenced the observed checkpoint. |
| Resume bravo with a negative decision | Transfer old checkpoint | The checkpoint ID changed. Transfer stopped. The original graph retained the denial and 51 available units. |

PostgreSQL reported both waiting backends blocked by the expected holder before release. Each owner saw one representation and each original reserve step ran once. Both database lifetimes ended cleanly. The [observations](observations.json) include the original 38-wheel proof, the separate three graph hashes and the launcher identity.

The initial regression rejected a simulated transfer after the original graph had already finished. Independent review identified integer 1 passing for a boolean. Both the integer substitution and the stale transfer now fail. The combined run passed 36 tests, Ruff checks, formatting and mypy. The three added Python regression files covered all 154 statements and 16 branches. Database results come from the live isolated runs.

~~~powershell
$env:PYTHONDONTWRITEBYTECODE='1'
$env:COVERAGE_FILE="$env:TEMP/rg55.coverage"
$files=@('evaluation/dependencies/postgres_controls/test_handoff.py','evaluation/dependencies/postgres_controls/test_cutover.py','evaluation/dependencies/postgres_controls/test_switch.py')
uvx --offline ruff check @files
uvx --offline ruff format --check @files
uvx --offline --python 3.13 mypy==1.18.2 --cache-dir "$env:TEMP/rg55-mypy" --explicit-package-bases --check-untyped-defs @files
uvx --offline coverage run --branch -m unittest evaluation.dependencies.postgres_controls.test_handoff evaluation.dependencies.postgres_controls.test_cutover evaluation.dependencies.postgres_controls.test_switch evaluation.dependencies.postgres_controls.test_contention evaluation.dependencies.postgres_controls.test_recovery evaluation.dependencies.postgres_controls.test_portability_profile evaluation.dependencies.postgres_controls.test_portability_cases evaluation.dependencies.test_migration_routes
uvx --offline coverage report --include='*test_handoff.py,*test_cutover.py,*test_switch.py' -m --fail-under=100
~~~

## Cost and boundary

This controller holds a per-owner lock across a local graph operation and performs another checkpoint read after waiting. It would need a separate strategy for long-running external calls. The graph writes through a separate connection. The test does not establish atomic recovery across a controller crash, clients that ignore the lock, concurrent modifications to the same checkpoint ID, arbitrary graph state or production suitability. Keep 4.2 open.
