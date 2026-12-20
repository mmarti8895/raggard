# PostgreSQL checkpoint recovery after reconnect

RG-P0-PG-CHECKPOINT-39 · December 18, 2026 · base 696075d · CORE-009, CORE-011, CORE-012 and HUB-024. Partial task 3.3 following 1.1, [WSL-29](../postgres-wsl-29/REPORT.md) and [Roles-38](../postgres-roles-38/REPORT.md). The [database contract](../../../contracts/database.md) requires scoped persistence and recovery.

## Live result

The [fixture](../../../../evaluation/dependencies/postgres_controls/checkpoint_cases.py) ran against PostgreSQL 16.16, psycopg 3.3.9, langgraph-checkpoint-postgres 3.1.3 and langgraph-checkpoint 4.3.2. Two synthetic roles shared a namespace and checkpoint identifiers. The administrator initialized the empty database with PostgresSaver.setup. Each runtime login was a nonowner without superuser or RLS bypass privileges. Both connections for each role confirmed row security on checkpoints, checkpoint_blobs and checkpoint_writes.

| Owner | Writer PID | Reader PID | Recovered | Own rows by table | Other owner's rows visible |
| --- | ---: | ---: | --- | --- | --- |
| rg_alpha | 517 | 519 | 001 | 1, 1, 1 | 0, 0, 0 |
| rg_bravo | 518 | 520 | 001 | 1, 1, 1 | 0, 0, 0 |

Both writers committed 001 and read back provisional 002 before forcing rollback. Both writer connections closed before either reader opened. Latest and exact-ID reads on new connections returned the expected owner, namespace, inline value, blob, channel versions and pending write. Exact reads of 002 and the other owner's 001 returned no checkpoint. Explicit owner predicates in direct counts checked for orphaned and foreign records.

The [receipt](observations.json) records one checkpoint result, all 128 successful namespace cases, matching schemas and six successful cleanup checks. Initializing, starting, running the matrix and stopping each exited zero. No TCP listener was enabled. After namespace exit, all 49 host and 26 original lab file hashes matched. No production data, dependency, schema or security policy changed.

The synthetic policy maps one thread to each database login. This tests recovery after client reconnect and rollback. It cannot establish production tenant-key design, who may choose an identity, authentication, transport encryption, crash recovery, backup restoration or lease fencing. Preserve [ADR 0010](../../../adr/0010-async-hnsw.md) and all five prior index outcomes.

## Live reproduction

Use the [Native-34 disposable profile](../native-34/REPORT.md#reproduction-and-isolation) with its verified private lab copy and replacements. Keep the WSL-29 files intact. The following fragment runs from the checkout inside that mount namespace before dropping to the test identity. It creates a separate script in the disposable copy. The new block runs in the verified matrix child immediately after server identity verification. The original 45-second deadline and bootstrap guard remain active.

~~~python
from pathlib import Path
import hashlib, json, textwrap

lab = Path("/home/raggard/pg29")
entry = Path("evaluation/dependencies/postgres_controls/namespace.py")
record = json.loads(Path("docs/phase0/execution/postgres-checkpoint-39/observations.json").read_bytes())
source = (lab / entry).read_bytes()
fixture = entry.with_name("checkpoint_cases.py").read_bytes().replace(b"\r\n", b"\n")
assert hashlib.sha256(source).hexdigest() == record["source_sha256"]
assert hashlib.sha256(fixture).hexdigest() == record["fixture_sha256"]
anchor = b"    identity = server_identity(verified, binding)\n"
assert source.count(anchor) == 1
addition = textwrap.indent(fixture.decode(), "    ").encode() + b"\n"
addition += b'''    import psycopg
    from langgraph.checkpoint.base import empty_checkpoint
    from langgraph.checkpoint.postgres import PostgresSaver
    from psycopg.rows import dict_row

    def connect(user):
        return psycopg.connect(host=str(run.socket), port=run.port, dbname=run.database,
                               user=user or run.role, password=SYNTHETIC_PASSWORD,
                               autocommit=True, connect_timeout=3, row_factory=dict_row,
                               prepare_threshold=None)

    result = checkpoint_cases(connect, PostgresSaver, empty_checkpoint)
    guard.check()
    print("CHECKPOINT39 " + json.dumps(result), flush=True)
'''
derived = source.replace(anchor, anchor + addition)
assert derived.replace(addition, b"") == source
assert hashlib.sha256(derived).hexdigest() == record["script_sha256"]
assert (lab / "wsl29-inputs.tar.gz").stat().st_dev == Path("/tmp/private").stat().st_dev
with (lab / entry.with_name("checkpoint39.py")).open("xb") as output:
    output.write(derived)
~~~

Run from the private lab through the Native-34 child as UID 999 and GID 989 with zero effective capabilities, umask 077 and a 130-second outer timeout.

~~~sh
env -i PATH=/usr/bin:/bin LANG=C.UTF-8 /usr/bin/python3.12 -I -B -S \
  evaluation/dependencies/postgres_controls/checkpoint39.py \
  --run /tmp/raggard-resume-02/pgdg16-namespace-checkpoint39
~~~

Require exit zero, the pinned client and environment, successful matrix and shutdown, and exactly one CHECKPOINT39 line in matrix.stdout. Require both ordered roles, distinct positive writer and reader PIDs per role, 001, and the counts above. The original namespace classifier alone cannot qualify the new case. The raw evidence.json, matrix.stdout and derived script remain in %LOCALAPPDATA%/Raggard/qualification/checkpoint39.

## Verification

Independent design review required provisional visibility and direct orphan checks. Fixture review prompted exact lookup argument checks. A simulated foreign pending write initially produced no error. Direct counts now reject it. Independent review verified the five receipt hashes, reconstructed the original entry by removing the single insertion and checked both live results and cleanup.

~~~powershell
$env:COVERAGE_FILE="$env:TEMP/rg39.coverage"
$env:PYTHONDONTWRITEBYTECODE='1'
uvx --offline coverage run --branch -m unittest evaluation.dependencies.postgres_controls.test_checkpoint_cases evaluation.dependencies.postgres_controls.test_role_cases evaluation.dependencies.postgres_controls.test_dispositions evaluation.dependencies.postgres_controls.test_wsl_profile
uvx --offline coverage report --include='*checkpoint_cases.py' --fail-under=100
$files=@('evaluation/dependencies/postgres_controls/checkpoint_cases.py','evaluation/dependencies/postgres_controls/test_checkpoint_cases.py')
uvx --offline ruff check @files
uvx --offline ruff format --check @files
uvx --offline --python 3.13 mypy==1.18.2 --cache-dir "$env:TEMP/rg39-mypy" --explicit-package-bases --check-untyped-defs @files
~~~

All 24 offline tests passed. The two new files covered 152 statements and 22 branches with zero misses. Ruff lint, formatting and mypy passed. No dependency acceptance follows.
