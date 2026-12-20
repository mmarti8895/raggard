# A durable approval and budget handoff

RG-P0-PG-HANDOFF-55, December 20, 2026. Base 3f01772. Partial [4.2](../../../../openspec/changes/rg-p0-deps/tasks.md) for CORE-009, CORE-011, CORE-012 and HUB-024. The lead owns this directory, [SQL fixture](../../../../evaluation/dependencies/postgres_controls/handoff.sql) and [offline checks](../../../../evaluation/dependencies/postgres_controls/test_handoff.py). Prerequisites are the verified [exports](../postgres-portability-45/observations.json), isolated [Recovery-50](../postgres-recovery-50/REPORT.md) and the [Contention-51 lock ordering](../postgres-contention-51/REPORT.md).

## What the transfer must preserve

Use synthetic pending reviews and a new reservation to check [replay](../../../contracts/interfaces.md), [budget](../../../contracts/domain.md), [decision processing](../../../contracts/workflows.md) and [transactional audit](../../../contracts/database.md). First review separated decision identity from controller-supplied parameters. The server identifies the reviewer by session and rechecks authority before each replay. Second review found no dispatch identifiers for either imported reservation. Retain both seven-unit balances. A new five-unit reservation has its own ID. No provider call, paid usage or application migration occurs.

## Observations

The [procedure](REPRODUCE.md) used a temporary PostgreSQL 16.16 cluster on a private Unix socket. The reviewed host and lab files matched before and after the run. Three preflights passed. The [receipt](observations.json) binds both SQL inputs, child program and verified 38-wheel profile. The temporary controller checked server identity before shutdown and confirmed cleanup.

- The SCRAM reviewer was a non-superuser without direct decision insert or payload read access. A new connection received the same decision ID. Changed intent, a different key, a stale digest, reassignment and withdrawal yielded no receipt. Restoring the original grant returned the original ID. The database contained one decision, one receipt, one job and one decision audit event.
- Alpha started with 72 available. A request for 73 failed. A reservation for five succeeded once and left 67. Withdrawal prevented publication. Independent preflight review recommended testing a mismatched dispatch. Both that error and an enforced journal constraint failure left the job running with 67 available, no usage, no publication and no completion event.
- The accepted completion charged three, releasing two unused units. A new connection could not complete it twice. The stored publication referenced the original alpha digest. Alpha retained 24 spent, seven reserved and 69 available. Bravo retained 42 spent, seven reserved and 51 available. There was one audit record per event.

The first offline assertion rejected a simulated completed job with three charged units and one publication after audit failure. Independent review also identified boolean success values passing as receipt IDs. The corrected regression rejects that substitution. All 29 integrated regressions passed with 56 statements and eight branches covered in the new Python checks. Ruff, formatting and mypy passed. SQL results come from the live run.

~~~powershell
$env:PYTHONDONTWRITEBYTECODE='1'
$env:COVERAGE_FILE="$env:TEMP/rg55.coverage"
$file='evaluation/dependencies/postgres_controls/test_handoff.py'
uvx --offline ruff check $file
uvx --offline ruff format --check $file
uvx --offline --python 3.13 mypy==1.18.2 --cache-dir "$env:TEMP/rg55-mypy" --explicit-package-bases --check-untyped-defs $file
uvx --offline coverage run --branch -m unittest evaluation.dependencies.postgres_controls.test_handoff evaluation.dependencies.postgres_controls.test_contention evaluation.dependencies.postgres_controls.test_recovery evaluation.dependencies.postgres_controls.test_portability_profile evaluation.dependencies.postgres_controls.test_portability_cases evaluation.dependencies.test_migration_routes
uvx --offline coverage report --include='*test_handoff.py' -m --fail-under=100
~~~

## Limits

One trusted controller owns the isolated cluster. The reviewer is a synthetic database login. The controller supplies fixture ticks and holds the only writer access outside the decision function. There is one pending decision and at most one new dispatch per owner. The test uses a fixed root cap, an unchanged grant revision on restoration and no overrun or descendant accounting. A migration must map real approval identities, policy history, outstanding dispatch IDs and audit retention. This adds a row lock, receipt storage and transactional journal writes. Keep 4.2 open pending replacement and cutover evidence for the actual parents.
