> December 18, 2026. [WSL2 profile](WSL.md) and [live results](../../../docs/phase0/execution/postgres-wsl-29/REPORT.md) cover the five-case index matrix, namespace and driver checks. The original Linux profile below remains separate. Both retain [Budget20](../../../docs/phase0/execution/postgres-budget-20/REPORT.md).

# Run PostgreSQL driver and pool controls

The [checkpoint recovery fixture](../../../docs/phase0/execution/postgres-checkpoint-39/REPORT.md) verifies owner-scoped reads after reconnect and rollback. Run its offline checks with `python -B -m unittest evaluation.dependencies.postgres_controls.test_checkpoint_cases`.

The [scoped role fixture](../../../docs/phase0/execution/postgres-roles-38/REPORT.md) adds five checkouts in a disposable WSL copy. Run its offline regression with `python -B -m unittest evaluation.dependencies.postgres_controls.test_role_cases`. The fixture assumes trusted role selection.

**CVE-2026-6460** affects the retained Ubuntu 16.15 server. Use only the pinned PGDG 16.16 candidate for live evaluation. The qualifier rejects historical live runs and checks the server digest before both initialization and startup. Historical preflight and the dedicated provenance harness remain available. Use a clean LF checkout on the pinned Linux host. Earlier live results predate these guards.

Run the offline admission and source-pin tests from the repository root with `python -B -m unittest evaluation.dependencies.postgres_controls.test_server_policy`. See the [signed package evidence](../../../docs/phase0/execution/postgres-cve-22/REPORT.md).

The [approved clean-loader revision](../../../docs/phase0/execution/postgres-profile-05/design.md) verifies candidate inputs before native loading. Boundary tests cover clean preflight, exact libpq loading, SONAME reuse, and rejected runtime-soname fixtures. The subsequent [startup correction and execution evidence](../../../docs/phase0/execution/postgres-startup-06/REPORT.md) records independent review, all13 expected live classifications and both signal cleanup passes. Broader dependency acceptance remains pending.

The explicit `pgdg16-alias` profile evaluates the retained PostgreSQL and libpq 16.16 candidate. Read the [alias contract](PGDG16-ALIAS-CONTRACT.md) for its pinned inputs and scope. Run these commands from the repository root. They require the existing native tree, package archives, wheels, and Python environment. Missing inputs fail closed and do not trigger installation.

Run the observation oracle and candidate boundary tests with the trusted host interpreter. Candidate tests compile a bounded synthetic marker library in temporary copied inputs and load the verified candidate libpq in an isolated probe. They do not start PostgreSQL.

```sh
env -i PATH=/usr/bin:/bin LANG=C.UTF-8 /usr/bin/python3.12 -I -B -S evaluation/dependencies/postgres_controls/test_qualify.py ObservationOracles
env -i PATH=/usr/bin:/bin LANG=C.UTF-8 /usr/bin/python3.12 -I -B -S evaluation/dependencies/postgres_controls/test_candidate.py
```

Run candidate preflight before live qualification. It verifies artifacts without importing candidate packages or starting PostgreSQL.

```sh
env -i PATH=/usr/bin:/bin LANG=C.UTF-8 \
  /usr/bin/python3.12 -I -B -S \
  evaluation/dependencies/postgres_controls/qualify.py \
  --profile pgdg16-alias \
  --native-root "$PWD/.local/postgresql-16.16/root" \
  --native-manifest eval/manifests/postgresql-pgdg16-alias.json \
  --wheel-directory /tmp/raggard-pg-profile-03/wheels \
  --python-environment /tmp/raggard-pg-profile-03/venv \
  --preflight-only
```

The supported candidate entry starts the snapshot-pinned `/usr/bin/python3.12 -I -B -S` from a trusted clean launcher. Use the complete `env -i` commands shown here. Do not pass candidate loader controls into the launcher or interpreter. Python cannot undo native execution that precedes its own entry. Never launch this profile through the environment's `bin/python` link. Parent, supervised child, and interruption commands validate the same host identity and flags. The environment link is inspected as an artifact. Environment startup overrides are rejected before package activation. After full verification, activation loads the exact absolute libpq path with default local visibility and retains the handle. It adds verified packages through `sys.path` without importing `site` or executing `.pth` files. Unmodified psycopg discovery temporarily receives the verified library directory, and the clean environment is restored even if import fails. There is no internal stage flag or environment-token bypass. Every Python child starts clean and repeats verification. Native programs and fallback cleanup receive candidate-aware environments only after verification. The host interpreter, standard library, launcher, loader, and host native dependency closure remain trusted. Concurrent mutation by the same operating-system user is outside this snapshot guarantee.

Choose a new evidence directory under /tmp/raggard-resume-05/pg-lab. The command refuses an existing directory. It initializes a synthetic cluster, binds a private Unix socket, runs 13 cases, and stops its own server. It preserves data and raw evidence. No TCP listener or provider call is used.

```sh
env -i PATH=/usr/bin:/bin LANG=C.UTF-8 \
  timeout --kill-after=20s 90s \
  /usr/bin/python3.12 -I -B -S \
  evaluation/dependencies/postgres_controls/qualify.py \
  --profile pgdg16-alias \
  --native-root "$PWD/.local/postgresql-16.16/root" \
  --native-manifest eval/manifests/postgresql-pgdg16-alias.json \
  --wheel-directory /tmp/raggard-pg-profile-03/wheels \
  --python-environment /tmp/raggard-pg-profile-03/venv \
  --evidence-dir /tmp/raggard-resume-05/pg-lab/candidate-reproduction-01
```

An unavailable private socket is a setup failure. If sandbox restrictions deny binding or connecting, use the normal approval mechanism for this exact local command. Do not replace the socket with TCP. Startup and shutdown must use the same process context.

Exit 0 means the named experiments matched their expected observations. It includes genuine dependency defects and does not approve the dependencies. Exit 1 means an unexpected behavioral observation. Exit 2 means setup or evidence was incomplete. The report records expected and observed results separately. Missing cases cannot produce success.

Before importing psycopg or starting a PostgreSQL executable, the evaluator verifies the selected manifest and candidate lock. It checks exact native members, installed package bytes, wheel hashes, and environment metadata. The approved linker-name alias is the only permitted extra native member. Historical and candidate manifests have separate pinned identities. Neither profile falls back to the other.

The prepared-statement cases inspect the public server catalog at 0, 10 and 20 iterations. Every observation query disables preparation. A repeated parameterized SELECT proves that the catalog can observe preparation. Empty and failing statements reproduce growth at threshold 0. The threshold-None controls observe no prepared statements. The failed SQL cases also verify successful connection reuse after each error.

The pool cases cancel a queued checkout and an active pg_sleep query. Pool queue statistics and pg_stat_activity provide barriers before cancellation. Both cases require cancellation propagation, successful reuse on the same backend, explicit close and no newly pending tasks. Marker controls show leakage without a reset callback, then reset success after return, rollback and cancellation on the same backend PID. Setting the next synthetic tenant marker must still work.

The stalled-connect child uses a private Unix listener that accepts a real libpq startup packet and leaves the handshake pending. It raises a synthetic main-coroutine error. The unclosed-pool control requires a live cancelled worker snapshot and a supervised timeout before classifying swallowed cancellation. A timeout or failure alone is insufficient. The explicit-close control must propagate the original synthetic error and exit normally. These controls reproduce the retained report for psycopg issue 1502 without changing dependency code. The candidate managed child has a five-second total supervisor deadline; the unclosed control and both historical modes retain three seconds. Per-case timeout_seconds records the actual selection. A timed-out managed result cannot pass, even with exit0 and complete events.

The command records CPU, memory, process, file, connection, statement and wall limits. Each captured stdout and stderr stream is limited to 65,536 bytes. The process limit is the observed current user's thread count plus 64 and is not a production containment profile. Native file limits permit PostgreSQL WAL segments. SIGTERM and SIGINT enter owned teardown, retain interruption evidence and return 143 or 130. The outer timeout allows 20 seconds after SIGTERM, exceeding the stop supervisor's 15-second bound. The outer timeout is a final guard, not an expected successful outcome. SIGKILL cannot run cleanup. If the evaluator is forcibly killed, inspect its evidence and stop only its recorded owned cluster from the same execution context.

Run the live interruption regression in the same authorized private-socket execution context. It sends SIGTERM after a completed prepared case and requires the evaluator to stop its server. Its bounded fallback stops the verified owned cluster if the regression fails.

```sh
env -i PATH=/usr/bin:/bin LANG=C.UTF-8 \
  /usr/bin/python3.12 -I -B -S \
  evaluation/dependencies/postgres_controls/test_interruption.py \
  --profile pgdg16-alias --signal SIGTERM \
  --python-executable /usr/bin/python3.12 \
  --native-root "$PWD/.local/postgresql-16.16/root" \
  --native-manifest eval/manifests/postgresql-pgdg16-alias.json \
  --wheel-directory /tmp/raggard-pg-profile-03/wheels \
  --python-environment /tmp/raggard-pg-profile-03/venv \
  --evidence-dir /tmp/raggard-resume-05/pg-lab/candidate-interruption-term-01
```

Repeat with `--signal SIGINT` and a fresh evidence directory for the second interruption regression.

This suite does not test RLS, real authentication, cross-tenant authorization, encrypted transport, pgvector, checkpoint recovery or performance. It does not rerun namespace tests. Native license and advisory closure, replacement acceptance and the production implementation gate remain separate.

## Historical provenance regression

The exact 16.15 archives, extracted tree and original driver/pool wheels were restored in [Restore09](../../../docs/phase0/execution/postgres-restore-09/REPORT.md). The former full historical virtual environment was not restored. The supported provenance entry uses the pinned host interpreter and verified three-wheel Python snapshot. Credentials18 adds synthetic passwords to the qualifier and updates its source pin; the historical manifest, lock and six test methods remain unchanged.

```sh
env -i PATH=/usr/bin:/bin LANG=C.UTF-8 \
  /usr/bin/python3.12 -I -B -S \
  evaluation/dependencies/postgres_controls/historical_tests.py \
  --output /tmp/raggard-pg-history-10/live-02
```

Run from the repository root with a new output directory. Every child verifies frozen host/source hashes and both fixture bindings before activation. Five negative cases precede the positive sentinel case. The positive case executes verified historical libpq library code and checks version, exact mapping and SONAME reuse. An independent audit guard denies PostgreSQL executable launches. This command does not start a server or qualify the historical vulnerability disposition.

The entry requires the restored historical archives/tree/two wheels, the exact current three-wheel Python environment, and the exact 16.16 candidate artifacts used by the unchanged Python snapshot verifier. It never activates the 16.16 native profile. Missing or changed prerequisites stop the run. Do not use the old virtual-environment entry with a library search path set before Python startup.

Synthetic boundary checks are available without loading dependencies.

```sh
env -i PATH=/usr/bin:/bin LANG=C.UTF-8 /usr/bin/python3.12 -I -B -S \
  evaluation/dependencies/postgres_controls/test_restore_history.py
env -i PATH=/usr/bin:/bin LANG=C.UTF-8 /usr/bin/python3.12 -I -B -S \
  evaluation/dependencies/postgres_controls/test_historical_tests.py
```

`restore_history.py --help` describes the separate data-only restoration CLI. It verifies exact archive bytes, stages the complete inventory, preserves a partial destination and promotes verified data. Use fresh staging and preservation paths. [Restore09](../../../docs/phase0/execution/postgres-restore-09/REPORT.md) retains the actual command and results.

Host interpreter, loader, libraries and verification/discovery tools remain trusted. Audit guards are defense in depth, not an OS sandbox. Concurrent same-user mutation is excluded. Candidate qualification and historical provenance tests do not clear the 16.15 CVE or authorize dependency adoption. Namespace qualification requires its separate locked environment and owned-socket adaptation.

## Namespace qualification

The separate namespace entry verifies the [38-wheel profile](../../../eval/manifests/postgresql-namespace-candidate.json), all 1,992 installed snapshot members, original wheel payloads and native candidate before activation. Generated entrypoints and bootstrap files remain inert. Each Python child repeats verification through the pinned host interpreter. Credentials18 updates the qualifier source binding; all 128 namespace test bodies remain unchanged.

Use a fresh direct child of `/tmp/raggard-resume-02` whose name starts with `pgdg16-namespace-`. Preflight does not create the run directory or load selected dependencies.

```sh
env -i PATH=/usr/bin:/bin LANG=C.UTF-8 /usr/bin/python3.12 -I -B -S \
  evaluation/dependencies/postgres_controls/namespace.py \
  --run /tmp/raggard-resume-02/pgdg16-namespace-reproduction-01 --preflight-only
env -i PATH=/usr/bin:/bin LANG=C.UTF-8 /usr/bin/python3.12 -I -B -S \
  evaluation/dependencies/postgres_controls/namespace.py \
  --run /tmp/raggard-resume-02/pgdg16-namespace-reproduction-01
```

The run binds the exact private socket, data directory and postmaster identity before executing the matrix. It requires 128 successful cases, no skips and 128 matching retained schemas. Cleanup errors, surviving matrix process groups and forced termination prevent acceptance. Resource, output and wall limits are recorded in `evidence.json`. Private-socket sandbox denial requires the normal approval mechanism; it never enables TCP.

Run synthetic boundary tests and the live interruption observer separately:

```sh
env -i PATH=/usr/bin:/bin LANG=C.UTF-8 /usr/bin/python3.12 -I -B -S \
  evaluation/dependencies/postgres_controls/test_namespace.py
env -i PATH=/usr/bin:/bin LANG=C.UTF-8 /usr/bin/python3.12 -I -B -S \
  evaluation/dependencies/postgres_controls/test_namespace_interruption.py \
  --run /tmp/raggard-resume-02/pgdg16-namespace-reproduction-term-01 \
  --evidence /tmp/raggard-namespace-reproduction-term-01 --signal SIGTERM
```

Repeat the observer with SIGINT and fresh run/evidence directories. It requires an observed live server and matrix child before signaling, then checks their removal with no fallback or forced kill. The [Namespace12 evidence](../../../docs/phase0/execution/postgres-namespace-12/REPORT.md) records actual outcomes. These are local development measurements; index, RLS, authorization, encryption, checkpoint recovery, replacement and dependency acceptance remain separate.

## Denied capability probe and approved initialization

[Bind16](../../../docs/phase0/execution/postgres-bind-16/REPORT.md) records the selected urllib3 import-time IPv6 probe. The guard denies its bind. The owner subsequently approved [Probe17](../../../docs/phase0/execution/postgres-probe-17/approval.json), which initializes the exact verified module once and explicitly classifies that single blocked probe. Every actual bind remains denied, raw events persist, and unexpected attempts remain fatal.

[Probe17 results](../../../docs/phase0/execution/postgres-probe-17/REPORT.md) include57 passing tests, independently reviewed source/pins, three positive index cases, the documented async-flat finding and both post-extension-load signal cleanup checks. Functional index and whole-dependency acceptance remain withheld. Diagnostics do not establish whole-process network isolation.

Credentials18's earlier managed-case failure is preserved. The owner-approved Budget20 amendment now has a fresh passing normal run and both signal checks. Existing source snapshots and run receipts retain their original identities; Probe17's observations remain bound to its frozen source.
