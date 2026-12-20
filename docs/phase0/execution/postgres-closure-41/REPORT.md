# Checkpoint dependencies in the active profile

RG-P0-PG-CLOSURE-41, December 19, 2026. Base 35f12bf. Partial [task 3.4](../../../../openspec/changes/rg-p0-deps/tasks.md) evidence after 1.1 for CORE-009, CORE-011, CORE-012 and HUB-024. The [original traversal](../postgres-namespace-11/REPORT.md) used a 71-wheel inventory. This check connects that selection to the 60 active pins without repeating the historical recovery run.

## Result

The [offline regression](../../../../evaluation/dependencies/postgres_controls/test_checkpoint_profile.py) uses the [staging verifier](../../../../evaluation/dependencies/verified_profile.py) to authenticate the inventory and compare all current roots and lock entries. It traverses just the dependencies reachable from langgraph-checkpoint-postgres in the [Native-33 graph](../native-33/python.cdx.json). All 38 names, versions, wheel filenames and SHA-256 values match the [selection](../postgres-namespace-11/closure.json) recorded by [Checkpoint-39](../postgres-checkpoint-39/observations.json). The four live client versions match the graph. A separate archive read confirmed those 38 wheels total 14,248,490 bytes with no missing or additional wheel under the namespace directory.

| Path | Current evidence and limits |
| --- | --- |
| LangGraph | Checkpoint 4.3.2 and PostgreSQL adapter 3.1.3 used psycopg 3.3.9 and pool 3.3.3. The receipt covers scoped reconnect and rollback on PostgreSQL 16.16. Full authenticated transport, crash and replacement tests remain open. SQLite stays excluded under [ADR 0009](../../../adr/0009-postgresql-only.md). |
| MCP | 2.3.0 remains active. The [audience controls](../compatibility-04/REPORT.md) used decoded synthetic claims. Issuer validation and production authorization remain separate. |
| DSPy | Outside this lock. [Metadata-09](../dspy-metadata-09/REPORT.md) matched the declared bundled assets. Build provenance and [containment](../cache-24/REPORT.md) remain separate. |
| Singer | Outside this lock. [Resolution-08](../singer-resolution-08/REPORT.md) distinguishes the missing wheel from the conflicting jsonschema constraints. |
| Graphiti | Outside this lock. Keep the [reference service](../compatibility-04/REPORT.md) disabled pending independent isolation evidence. |

No runtime or optional path was enabled. The experiment verifies correspondence with retained evidence. It cannot qualify other environments or turn a prior test into a new live pass.

## Reproduce

From the repository root in PowerShell, use the offline tool cache.

~~~powershell
$env:PYTHONDONTWRITEBYTECODE='1'
$env:COVERAGE_FILE=Join-Path $env:TEMP 'rg41.coverage'
uvx --offline coverage run --branch -m unittest evaluation.dependencies.postgres_controls.test_checkpoint_profile evaluation.dependencies.test_verified_profile evaluation.dependencies.postgres_controls.test_checkpoint_cases evaluation.dependencies.postgres_controls.test_dispositions
$files=@('evaluation/dependencies/postgres_controls/test_checkpoint_profile.py')
uvx --offline coverage report --include='*test_checkpoint_profile.py' --fail-under=100
uvx --offline ruff check @files
uvx --offline ruff format --check @files
uvx --offline --python 3.13 mypy==1.18.2 --cache-dir "$env:TEMP/rg41-mypy" --explicit-package-bases --check-untyped-defs @files
~~~

The stub failed seven assertions including the missing 38-wheel result. The full check rejects a changed name, filename, version, digest, missing wheel, duplicate entry and changed client version. All 23 tests passed. The new test module covered 51 statements and 10 branches with zero misses. Ruff lint, formatting and mypy passed.

Independent Codex review repeated the graph traversal and the read-only archive comparison. The reviewer matched the 60 pins, 38 wheel files, four client versions and both receipt digests. Run CheckpointReceipt with the new regression as shown above to verify the original receipt hash and passing status.

For the byte comparison run the following with Python 3.12 in Ubuntu-24.04 as raggard from the mounted checkout. Only the private archive and selected metadata are read.

~~~python
from pathlib import Path
import hashlib, json, tarfile
archive = Path("/home/raggard/pg29/wsl29-inputs.tar.gz")
assert hashlib.sha256(archive.read_bytes()).hexdigest() == "84ad4d1ecf4ce4714a3f0a78a84c5a527586d556601cf8a70d297515ab8ab8da"
selection = Path("docs/phase0/execution/postgres-namespace-11/closure.json")
expected = sorted((r["filename"], r["size"], r["sha256"]) for r in json.loads(selection.read_bytes()))
seen = []
with tarfile.open(archive) as tar:
    for member in tar:
        name = Path(member.name)
        if name.parent == Path("raggard-pg-namespace-04/wheels") and name.suffix == ".whl":
            assert member.isfile()
            seen.append((name.name, member.size, hashlib.sha256(tar.extractfile(member).read()).hexdigest()))
assert len(seen) == 38 and sorted(seen) == expected
print(len(seen), sum(size for _, size, _ in seen))
~~~

The LF-normalized SHA-256 of the test is `f6ae0cfa39a7aecda1fb5fe05742650d057e46d6e8a04da1b81c3ba0b01cd306`. The [lock](../../../../evaluation/dependencies/postgres.lock) digest is `834f00544320a226710f30707541f554c98ca1a69efe8b0ec6fc96752c9b578d`. The checkpoint receipt binds selection digest `7bb80a027cf295c383a8eef687a9edf622a45683f13a8851a8fe3ef7ddc6abc7`.
