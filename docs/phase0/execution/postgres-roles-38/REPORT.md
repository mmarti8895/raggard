# Pooled role visibility on PostgreSQL 16.16

RG-P0-PG-ROLES-38 · December 18, 2026 · base 69b41f9 · CORE-009, CORE-011, CORE-012 and HUB-024. Partial task 3.3 after 1.1, the [driver dispositions](../postgres-dispositions-30/REPORT.md) and [ADR 0010](../../../adr/0010-async-hnsw.md).

## Observations

The [fixture](../../../../evaluation/dependencies/postgres_controls/role_cases.py) used a new synthetic table with forced row-level security. Its owner created two rows. A separate nonowner login without inherited privileges, superuser status or RLS bypass used a one-connection async pool. The login and both roles had SELECT. The policy matched each row's owner to current_user. Each checkout used an explicit transaction and recorded the result of row_security_active.

| Checkout | Effective role | Visible values | Finish |
| --- | --- | --- | --- |
| 1 | rg_pool | none | commit |
| 2 | rg_a | alpha | commit |
| 3 | rg_pool | none | commit |
| 4 | rg_b | bravo | rollback |
| 5 | rg_pool | none | commit |

[All five observations](observations.json) reported RLS active, session user rg_pool and backend PID 514. The two positive reads guard against a policy that hides everything. Transaction-local roles cleared across both commit and forced rollback. PostgreSQL 16.16, libpq 16.16, psycopg 3.3.9 and psycopg-pool 3.3.3 matched the prior profile. All 13 original classifications matched, including four expected failures. Normal shutdown removed the server process, PID file and socket.

This shared login can select either role. The result covers scoped reads under trusted role selection. Authentication, caller authorization to choose a role, writes, encrypted transport, cancellation during a scoped operation and checkpoint recovery remain outside this check. Keep direct async flat excluded and preserve the five [index cases](../postgres-wsl-29/index.json).

## Live reproduction

Use only the [Native-34 disposable namespace](../native-34/REPORT.md#reproduction-and-isolation) with its private copy, 26 temporary replacements, verified inputs, no effective test capabilities and the WSL-29 private Unix socket. Keep the original 26 lab files unchanged. No TCP listeners or installed package changes. Verify the original script and fixture SHA-256 against observations.json before staging. The separate entry adds one block to the copied driver inside its existing 45-second pool deadline. Its own role result is separate from check_suite. The historical task identifier inside the raw driver output belongs to the original harness.

The following Python fragment defines the exact derivation. Run from the checkout with the copied lab mounted privately. The new entry is exclusive to the disposable copy.

~~~python
from pathlib import Path
import hashlib, json, textwrap

lab = Path("/home/raggard/pg29")
entry = Path("evaluation/dependencies/postgres_controls/qualify.py")
record = json.loads(Path("docs/phase0/execution/postgres-roles-38/observations.json").read_bytes())
source = (lab / entry).read_bytes()
roles = entry.with_name("role_cases.py").read_bytes().replace(b"\r\n", b"\n")
assert hashlib.sha256(source).hexdigest() == record["original_sha256"]
assert hashlib.sha256(roles).hexdigest() == record["fixture_sha256"]
anchor = b"        async def collect_pools():\n"
assert source.count(anchor) == 1
addition = textwrap.indent(roles.decode(), " " * 12).encode()
addition += b'\n            from psycopg_pool import AsyncConnectionPool\n            report["role_cases"] = await role_cases(dsn, psycopg.AsyncConnection.connect, AsyncConnectionPool)\n'
derived = source.replace(anchor, anchor + addition)
assert derived.replace(addition, b"") == source
assert hashlib.sha256(derived).hexdigest() == record["script_sha256"]
assert (lab / "wsl29-inputs.tar.gz").stat().st_dev == Path("/tmp/private").stat().st_dev
with (lab / entry.with_name("role38.py")).open("xb") as f:
    f.write(derived)
~~~

From the lab directory run the following through the Native-34 UID 999 and GID 989 child with umask 077 and a 130-second outer timeout.

~~~sh
env -i PATH=/usr/bin:/bin LANG=C.UTF-8 /usr/bin/python3.12 -I -B -S \
  evaluation/dependencies/postgres_controls/role38.py --profile pgdg16-alias \
  --native-root /home/raggard/pg29/.local/postgresql-16.16/root \
  --native-manifest eval/manifests/postgresql-pgdg16-alias.json \
  --wheel-directory /tmp/raggard-pg-profile-03/wheels \
  --python-environment /tmp/raggard-pg-profile-03/venv \
  --evidence-dir /tmp/raggard-resume-05/pg-lab/roles38
~~~

Require exit zero, the derived digest, the five ordered results on one positive backend PID, all 13 classifications and all shutdown flags. The original raw evidence.json was retained locally as %LOCALAPPDATA%/Raggard/qualification/roles38/driver.json. After exit all 49 original host object hashes and 26 lab file hashes matched.

## Regression and review

Pre-execution review required a separate derived entry, bounded shutdown and explicit checks beyond the 13-case classifier. A regression reproduced acceptance of five invalid zero PIDs before the positive PID guard. Independent receipt review reconstructed the entry and checked both script hashes, raw digest, row observations, driver outcomes and cleanup.

~~~powershell
$env:COVERAGE_FILE = Join-Path $env:TEMP 'rg38.coverage'
$env:PYTHONDONTWRITEBYTECODE = '1'
uvx --offline coverage run --branch -m unittest evaluation.dependencies.postgres_controls.test_role_cases evaluation.dependencies.postgres_controls.test_dispositions evaluation.dependencies.postgres_controls.test_wsl_profile
uvx --offline coverage report --include='*role_cases.py' --fail-under=100
$files=@('evaluation/dependencies/postgres_controls/role_cases.py','evaluation/dependencies/postgres_controls/test_role_cases.py')
uvx --offline ruff check @files
uvx --offline ruff format --check @files
uvx --offline --python 3.13 mypy==1.18.2 --cache-dir "$env:TEMP/rg38-mypy" --explicit-package-bases --check-untyped-defs @files
~~~

All 13 offline tests passed with 84 statements and 12 branches covered across the two new files. Ruff lint, format and mypy passed. No application code or production roles changed.
