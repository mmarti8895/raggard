# Namespace qualification evidence

RG-P0-PG-NAMESPACE-12 implements the separate verified namespace entry. The actual 128-case matrix and both interruption observers pass. [Independent audit of the actual receipts](reviewer/actual-audit.json) passes. OpenSpec task 3.3 remains incomplete; overall progress remains 4/17.

The entry uses a frozen `VerifiedNamespace` record containing native verification, the separate namespace snapshot and exact owned run paths. This follows Pstack's Model the Domain principle. Pstack's Prove It Works principle required the actual unchanged matrix and signal observers after synthetic boundary tests, rather than treating input preflight as execution evidence.

Every supported Python entry uses the pinned host interpreter with `-I -B -S` and a clean environment. Before activating the namespace site it authenticates the original native profile, all 38 wheels and all 1,992 installed members. It independently matches 1,566 original site payloads and the one documented transformed script. Generated metadata, entrypoints and bootstrap members remain inert. The original qualifier, historical launcher and 128 namespace test bodies remain unchanged.

## Review and synthetic checks

Eighteen synthetic tests pass in worker, independent reviewer and integrated runs. The integrated run took 2.429 seconds. [Review](reviewer/final-review.json) used the installed gstack review checklist without setup or telemetry. [Comments review](comment-review.json) found no scoped issue.

Independent review reproduced two draft defects using inert synthetic processes and receipts. NS-01 could incorrectly infer process absence when interruption preceded the saved postmaster binding. Exact executable, data path, user and process start identity now govern startup reconciliation. NS-02 could ignore a command cleanup error when reporting clean interruption. Final acceptance now rejects any command cleanup error, forced kill or surviving matrix process group while still attempting teardown. The original red receipts, corrected probes and tests are retained under `reviewer/` and `worker/`. These are control-flow reproductions, not claims about observed PostgreSQL startup timing.

## Actual execution

[Preflight](preflight.json) passed without selected dependency or native execution. The first live attempt initialized its synthetic data directory but the sandbox denied private Unix-socket binding. It exited 2 with all cleanup checks passing; [the failed attempt](runs/live-01/evidence.json) and server log remain preserved. The same reviewed command ran in a fresh directory through the normal escalation mechanism and passed. TCP stayed disabled.

[The successful matrix](runs/live-02/evidence.json) records 128 tests, zero failures, errors or skips, and 128 retained schemas matching the cases. The raw test runner reported 12.021 seconds; the supervised matrix command took 21.074 seconds, including child verification. This is a local development observation, not a reference benchmark. Both server and client identify as 160016; the client uses the Python psycopg implementation and the exact verified absolute libpq mapping. The server identity records its owned data path, Unix transport, synthetic role/database, port 55436, no TCP listener and JIT off.

[SIGTERM](observers/term-01/result.json) and [SIGINT](observers/int-01/result.json) returned 143 and 130 respectively from the qualification parent. Each observer exited 0, observed a live owned server and matrix child before signaling, and recorded child termination, process-group absence, owned-process absence, and removal of the PID file and socket. No forced kill or fallback cleanup occurred. Both signals arrived about 0.03 seconds after child creation, with empty matrix stdout. These prove startup interruption cleanup, not interruption during matrix mutations or completed child verification.

[Raw receipts](raw-manifest.json) retain 65 files with exact lengths and hashes. Disposable database directories remain at their recorded temporary paths; they are not copied into the repository. The manifest records original paths and repository copies. Commands and outcomes are in [execution records](commands.json).

The independent read-only audit matched 128 distinct case names (64 synchronous and 64 asynchronous), the result payload, source pins and unchanged 38-wheel/1,992-member fixtures. Its approved host process scan found no owned postmaster or matrix process and no inaccessible process entries. This was an audit of retained execution evidence and current state, not a replay.

## Limits and next work

The host interpreter, standard library, loader, tools and native host dependencies remain trusted. Concurrent same-user fixture mutation is excluded. Python audit guards and resource limits do not establish OS containment. No paid calls, login, dependency upgrade, push, merge, deployment or publication occurred.

This unit does not qualify indexes, RLS, real authentication, cross-tenant authorization, encrypted transport, checkpoint recovery, replacement, native licenses or advisory acceptance. The next index unit needs a separately reviewed pgvector artifact/profile and bounded fixture; adding extension files to the existing exact native tree is not permitted. Full RG-P0-DEPS acceptance and downstream gates remain closed.

## Later source correction, December 13

Credentials15 changes the namespace wrapper and affected tests/observer pins to supply explicit synthetic libpq credentials. The original source bytes for this report remain under historical-source. This report's live128-case and signal results apply to those earlier bytes; they do not verify the revised source or instrument default credential-file lookup. [Credentials15](../postgres-credentials-15/REPORT.md) retains reviewed synthetic results and the outstanding revised native regression. Original raw run receipts are unchanged.
