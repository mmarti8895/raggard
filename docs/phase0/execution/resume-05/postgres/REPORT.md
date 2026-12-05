# PostgreSQL driver and pool observations

RG-P0-DEPS-PG-05 contributes bounded evidence to CORE-009, CORE-011, CORE-012 and HUB-024. The unchanged candidates remain unapproved. The final implementation produced 13 expected case observations in run-04. Thirteen oracle tests pass under optimized Python. Independent review is pending with the lead.

| Control | Observed result |
|---|---|
| Repeated valid prepared SELECT | Server statement counts were 0, 1, 1 at iterations 0, 10, 20. All returned 42. |
| Empty statements with threshold 0 | Server statement counts grew from 0 to 10 to 20. This reproduces a driver defect. |
| Failing statements with threshold 0 | The same growth occurred across 20 DivisionByZero errors. Every subsequent recovery SELECT succeeded. |
| Empty and failing statements with preparation disabled | Both stayed at zero prepared statements. This is a passing bounded mitigation, not a production decision. |
| Queued checkout and executing query cancellation | Both propagated cancellation, reused the same backend, returned 42, closed, and left no newly pending tasks. |
| Marker without reset | The next checkout on the same backend still read synthetic-tenant-a. This is the deliberate failing isolation oracle. |
| Marker with reset | Normal return, rollback and query cancellation each yielded an empty marker on the same backend. Writing synthetic-tenant-b still succeeded. |
| Stalled connection without pool close | A real libpq startup packet reached the private peer. The pool worker had cancelling=1 and done=false after the main error. The child remained alive until the 3-second supervisor deadline. |
| Stalled connection with explicit close | The original synthetic error propagated and the child exited 0. The close timeout warning is retained. This proves bounded explicit cleanup in this case, not an upstream cancellation fix. |

The selected psycopg 3.3.9 and psycopg-pool 3.3.3 therefore reproduce the retained issue 1530 and issue 1502 behaviors. Sources are the retained issue records under docs/phase0/dependency-results/dependencies/maintenance. No newer release was installed or assumed to resolve them.

The runtime checked PostgreSQL server version 160015, a null server network address, libpq 160015, the Python psycopg implementation, and the exact driver/pool distribution versions. The actual loaded libpq path matches the retained library. The inspected driver/pool source files match their retained wheels byte for byte. Archive, binary, library, source and wheel hashes are retained in run-04/evidence.json.

The initial oracle checks failed seven assertions across nine tests. They accepted missing measurements, missing cancellation barriers and replacement connections as successful reset evidence. After correction, nine tests passed. Two added stalled-connect oracle tests then failed before handshake and cancellation guards were added. Eleven passed afterward. The completeness test failed when an empty suite counted as success. The final 13 tests pass, including bounded output capture. Each red/green command, output, exit and source hash is retained beside this report.

Run-01 failed during initdb because the initial 8 MiB file limit was smaller than a PostgreSQL WAL segment. initdb automatically removed that failed data directory. This setup failure qualified no behavior. The corrected command uses a finite 256 MiB file limit and --no-clean to retain future failed initialization data. Run-02 initialized, then the sandbox denied the private Unix socket bind. That failed cluster is retained. Normal approval review permitted the scoped run-03 and run-04 commands outside that restriction. Both produced all 13 expected observations and stopped their owned servers.

The final stop command exited 0. Its PID file and PostgreSQL socket are absent. Synthetic data remains under /tmp/raggard-resume-05/pg-lab. The archive includes only reports and bounded command output, not database files. Startup and teardown evidence is in each run directory.

Model the Domain shaped the three observation records and separate setup/behavior outcomes. Test Behavior, Not Implementation selected server catalog counts and same-backend marker reads as oracles. Prove It Works required real libpq/pool cases and observed server shutdown. Sequence Work into Verifiable Units separated red/green classifiers, live controls and final evidence recording.

Remaining work includes native/advisory/license closure, index qualification, driver replacement proof, broader pool reset and shutdown paths, real RLS and domain acceptance. No namespace, model, pgvector, benchmark or production gate is claimed complete.

Attention. Independent review has not yet run on this worker's final files. The lead owns that review and integration. The recorded upstream defects remain findings even though their expected-observation cases pass.
