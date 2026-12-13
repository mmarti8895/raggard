# PostgreSQL 16.16 qualification candidate

Status: prepared evaluation contract. The owner authorized preparing and independently reviewing this candidate. No current evaluator consumes its manifest. The executable 16.15 guards remain unchanged. This document does not promote the baseline or accept a dependency.

Task RG-P0-PG-CANDIDATE-02 contributes to RG-P0-DEPS and OpenSpec task 3.3. Requirements are CORE-009, CORE-011, CORE-012 and HUB-024. [ADR 0008](../../../docs/adr/0008-postgresql-local-evaluation.md) governs the candidate. [Database contracts](../../../docs/contracts/database.md) remain unchanged.

## Candidate identity

The [candidate manifest](../../../eval/manifests/postgresql-pgdg16-candidate.json) describes one immutable PGDG Noble amd64 package set. Server, client and libpq use `16.16-1.pgdg24.04+1`. Expected server and libpq numeric versions are both `160016`. Repository-relative paths resolve from the repository root. Absolute paths are local retained input locations, not portable artifact identities.

The manifest binds signed metadata, package hashes and sizes, all 1,944 installed non-directory members, notices and historical smoke receipts. There are 1,942 regular files and two symlinks. Its hashes are integrity references, not a new trust root. The independent review and the retained PGDG signing identity establish the preparation's provenance. A future runner must pin the reviewed manifest digest in trusted code. A caller-supplied self-consistent manifest cannot authorize execution.

Python remains 3.12 with psycopg 3.3.9, psycopg-pool 3.3.3 and the Python libpq implementation. The existing candidate lock is unchanged. Null wheel-directory and environment fields mean missing inputs and prohibit execution. They do not request auto-installation, system-Python fallback or another package version.

Namespace qualification also requires the locked langgraph-checkpoint 4.3.2 and langgraph-checkpoint-postgres 3.1.3 packages and their verified transitive dependencies. The existing namespace test accepts sockets only under `/tmp/raggard-resume-02`. Its candidate adaptation must bind the new run's owned socket explicitly and retain rejection of unrelated sockets. The older 3.1.1 comparison is a separate historical control, not an implicitly selected candidate dependency.

## Proposed runner changes

The future runner must require an explicit candidate profile. The existing historical profile must retain its exact pins and separate results. Unknown profiles, malformed manifests, unsupported fields and absent required inputs fail before dependency import or candidate execution. No arbitrary manifest path, version range or automatic fallback establishes trust.

Native root, wheel directory and Python environment must be independent explicit inputs. Wheel bytes must match the unchanged lock. Installed Python files must match those wheels with no extra code or bytecode. The current native-root sibling convention is not valid for this candidate.

Before execution, the runner must compare authenticated archives to every installed member. It must reject missing, extra, changed, conflicting, escaping, set-id or unsupported members. Regular-file checks must use file type without following a substituted symlink. Hashes alone cannot validate file types. Symlink targets and directory traversal must remain within the candidate root. The only two package symlinks are recorded in the manifest. The dangling `README.Debian.gz` documentation link remains recorded as a packaging limitation. It must never become permission to tolerate a missing executable or library.

The installation has no `libpq.so` linker alias. The future implementation must first prove deterministic discovery of the exact `libpq.so.5.16` file with the selected Python driver. If that cannot work without an alias, a reviewed profile amendment must bind the alias and its target before it is created. Preparation does not create an alias or relax the exact-tree guard.

The runtime identity must include exact package versions, Python implementation, server version, libpq version and the mapped library path from the process. A matching SQL version alone does not prove the client loaded the selected library. Required host-library observations must be refreshed for that run. The old loader receipt is historical evidence, not proof of today's runtime linkage.

## Execution contract

Future execution uses synthetic data and a new evidence directory. It binds a private Unix socket with TCP disabled and JIT off. It retains existing finite process, CPU, memory, disk, connection, statement, output and wall-time limits. Startup and owned cleanup use the same execution context. SIGINT and SIGTERM must enter bounded teardown. A forced kill cannot be reported as successful cleanup.

The 13 existing driver and pool cases keep their current expected classifications, including intentional dependency failures. A successful exit means the observed classifications matched expectations. It never means all dependency behavior was safe or acceptance passed. An observation that changes on 16.16 requires investigation and review, not a relabeled expectation.

No provider calls, paid spending, production data, system service or reference benchmark is part of this profile. Optional native extensions and LLVM remain unqualified even with JIT disabled. Full license, notice, advisory and dependency closure remains separate from a runnable fixture.

## Required regressions before adoption

Every row below is pending for the new profile. Historical passes remain historical.

| Boundary | Required observations | Existing source to adapt or preserve |
|---|---|---|
| Profile selection | Explicit historical and candidate profiles select only their pinned digest. Missing or unknown profile, unknown fields, malformed or substituted manifest fail closed. | `qualify.py`, `test_qualify.py` |
| Native provenance | Valid exact tree reaches a pre-execution sentinel. Changed archive, executable, library, data, symlink, special file, mode or extra member fails before native execution. | `ProvenanceBoundary` |
| Python provenance | Exact locked wheels and installed files reach the sentinel. Changed wheel, wrong version, added code or bytecode fails before importing the dependency. | `ProvenanceBoundary` |
| Loaded identities | Expected library path, Python implementation, libpq160016 and server160016 pass. Wrong same-version library, other root or wrong numeric identity fails. | `qualify.py` |
| Prepared statements | Valid positive control observes preparation. Empty and error cases retain expected growth classifications. Threshold-None controls stay empty and errors permit connection reuse. | Five `prepared-*` cases |
| Pool lifecycle | Checkout and active-query cancellation propagate, reuse the same backend and close without newly pending tasks. | Two `pool-cancel-*` cases |
| Marker isolation | No-reset control shows leakage. Normal, error and cancellation reset controls clear the marker on the same backend. | Four `marker-reset-*` cases |
| Stalled connection | Real startup barrier, cancelled-worker observation and timeout classify the unclosed defect. Managed close propagates the original error and exits. | Two `stalled-*` cases |
| Interruption | SIGTERM after an observed case stops the owned server and records cleanup. SIGINT has equivalent bounded teardown evidence. | `test_interruption.py` and new SIGINT coverage |
| Namespace | Candidate-specific namespace positive and denied-path tests identify the exact server and libpq. | `../test_postgres_namespace.py` |
| Native review | New inventory binds this candidate independently. Existing native inventory pins must remain intact. | `../native_notices/inventory.py` |

Remaining index, RLS, authorization, encrypted transport, checkpoint recovery and replacement cases need their own bounded contracts and evidence. The 13-case suite cannot complete OpenSpec task 3.3 by itself.

## Promotion and rollback

After implementation review and affected regressions, a separate decision may select the new profile for qualification. Production acceptance still requires all RG-P0-DEPS criteria and downstream gates. A failed candidate run stops its owned resources and leaves both profiles unpromoted. It must not start the older server as a fallback.

OpenSpec task 2.2 concerns the retained 16.15 artifact. This candidate cannot check that item. The historical finding remains unresolved unless its own criterion passes or the owner explicitly accepts a reviewed scope revision. Historical artifacts and failed attempts remain immutable in either case.
