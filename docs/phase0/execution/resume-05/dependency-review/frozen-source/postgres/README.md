# Run PostgreSQL driver and pool controls

Use the unchanged candidate environment and retained native assets from RESUME-02. This command requires Linux, Python 3.12, psycopg 3.3.9 using its Python implementation, psycopg-pool 3.3.3 and PostgreSQL/libpq 16.15. It also reads the retained driver and pool wheels beside native-root in artifacts/wheels.

Run the observation oracle tests first.

```sh
python3 -I -B -O evaluation/dependencies/postgres_controls/test_qualify.py
```

Choose a new evidence directory under /tmp/raggard-resume-05/pg-lab. The command refuses an existing directory. It initializes a synthetic cluster, binds a private Unix socket, runs 13 cases, and stops its own server. It preserves data and raw evidence. No TCP listener or provider call is used.

```sh
env -i PATH=/usr/bin:/bin LANG=C.UTF-8 \
  LD_LIBRARY_PATH=/tmp/raggard-resume-02/native-root/usr/lib/x86_64-linux-gnu \
  timeout --kill-after=5s 90s \
  /tmp/raggard-resume-02/candidate-venv/bin/python -I -B \
  evaluation/dependencies/postgres_controls/qualify.py \
  --native-root /tmp/raggard-resume-02/native-root \
  --native-manifest docs/phase0/execution/resume-02/native-artifacts.json \
  --evidence-dir /tmp/raggard-resume-05/pg-lab/reproduction-01
```

An unavailable private socket is a setup failure. If sandbox restrictions deny binding or connecting, use the normal approval mechanism for this exact local command. Do not replace the socket with TCP. Startup and shutdown must use the same process context.

Exit 0 means the named experiments matched their expected observations. It includes genuine dependency defects and does not approve the dependencies. Exit 1 means an unexpected behavioral observation. Exit 2 means setup or evidence was incomplete. The report records expected and observed results separately. Missing cases cannot produce success.

The prepared-statement cases inspect the public server catalog at 0, 10 and 20 iterations. Every observation query disables preparation. A repeated parameterized SELECT proves that the catalog can observe preparation. Empty and failing statements reproduce growth at threshold 0. The threshold-None controls observe no prepared statements. The failed SQL cases also verify successful connection reuse after each error.

The pool cases cancel a queued checkout and an active pg_sleep query. Pool queue statistics and pg_stat_activity provide barriers before cancellation. Both cases require cancellation propagation, successful reuse on the same backend, explicit close and no newly pending tasks. Marker controls show leakage without a reset callback, then reset success after return, rollback and cancellation on the same backend PID. Setting the next synthetic tenant marker must still work.

The stalled-connect child uses a private Unix listener that accepts a real libpq startup packet and leaves the handshake pending. It raises a synthetic main-coroutine error. The unclosed-pool control requires a live cancelled worker snapshot and a supervised timeout before classifying swallowed cancellation. A timeout or failure alone is insufficient. The explicit-close control must propagate the original synthetic error and exit normally. These controls reproduce the retained report for psycopg issue 1502 without changing dependency code.

The command records CPU, memory, process, file, connection, statement and wall limits. Each captured stdout and stderr stream is limited to 65,536 bytes. The process limit is the observed current user's thread count plus 64 and is not a production containment profile. Native file limits permit PostgreSQL WAL segments. The outer timeout is a final guard, not an expected successful outcome. If the evaluator is forcibly killed, inspect its evidence and stop only its recorded owned cluster from the same execution context.

This suite does not test RLS, real authentication, cross-tenant authorization, encrypted transport, pgvector, checkpoint recovery or performance. It does not rerun namespace tests. Native license and advisory closure, replacement acceptance and the production implementation gate remain separate.
