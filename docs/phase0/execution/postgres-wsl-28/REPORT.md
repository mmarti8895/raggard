# PostgreSQL regression and host preflight

RG-P0-PG-WSL-28 • 2026-12-18 • OpenSpec 3.3 • CORE-009, CORE-011, CORE-012, HUB-024, FR-04 and FR-08

The [AsyncFlat21 handoff](../postgres-asyncflat-21/RESUME.md) requested the final synthetic suite, exact preflight and only then the live matrix and signal observers. The lead owns this evidence and tracking updates. No application code, fixtures, security policy, package versions or pins changed.

## Local regression results

The [receipt](runs.json) records the Git base, source hashes, exact commands, environment, exit codes and output. All 116 offline tests passed on Ubuntu 24.04 WSL2. The index suite's printed five-case summaries and mock preflight output are synthetic.

| Suite | Passed |
| --- | ---: |
| Index, including the final prewrite and closed-state checks | 62 |
| Index profile | 23 |
| Observation oracles | 13 |
| Server admission | 7 |
| Budget and credential controls | 11 |

An independent Codex verifier confirmed all 24 [CVE-22 bindings](../postgres-cve-22/source-receipt.json), eight referenced manifest snapshots and the host mismatch. Compared with the [earlier freeze](../postgres-asyncflat-21/source-receipt.json), the fixture and its test are unchanged. The index entry and interruption observer have updated source pins. The 62 tests pass on current source locally. Pinned-host verification is still required.

To reproduce, use the receipt revision's raw Git bytes (LF) in a private Linux directory. Supply evaluation/dependencies/postgres_controls, both test_postgres_index.py and test_postgres_namespace.py from evaluation/dependencies, eval/manifests, the historical candidate.lock, postgres-profile-03/python-environment-snapshot.json and postgres-local-01/installed-files.json at repository paths. Run each argv from that root with only the recorded environment, using the new absolute root for the driver preflight. Keep profile constants unchanged.

An initial umask of 0077 masked the synthetic usr directory's requested 0755 mode, causing seven profile setup errors. WSL's default 0022 inside a private 0700 test root restored the expected fixture modes. Direct execution of test_server_policy.py collected no tests. Explicit unittest discovery initially lacked installed-files.json in the temporary copy. Restoring that Git blob and invoking the module collected and passed seven tests. The initial temporary root disappeared between WSL sessions. The final run used one fresh temporary directory for all eight commands and confirmed its cleanup.

## Native execution blocked

Both preflights rejected /usr/bin/python3.12 before native activation. The index entry exited 1 and the driver entry exited 2. The [approved interpreter snapshot](../postgres-profile-03/python-environment-snapshot.json) requires SHA-256 `6aadb2fdb67d93edade833a074619e6be6b060d25ef47b0cebb6f0aa952bd410`. WSL's Python 3.12.3 (3.12.3-1ubuntu0.16) hashes to `a92f0f95e883390c7256b2e441484aac06b1002dbe1d924141a77c8d82f96223`. The dpkg-deb digest matches.

Separate inspection found UID/GID 999/989 instead of 1000/1000, a different repository path and missing native prefixes, run parent and driver environment. See the [index manifest](../../../../eval/manifests/postgresql-index-candidate.json). These are additional prerequisites, not further executed preflight stages.

Use the original pinned host or review a separate WSL profile with verified interpreter, ownership, paths, libraries and exact artifacts. Preserve the existing hashes and admission guards. No live server, index matrix, SIGINT or SIGTERM observer ran. The direct async-flat finding remains open. Task 3.3 and downstream acceptance remain pending.
