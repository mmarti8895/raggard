# Scoped cancellation and PostgreSQL connection reuse

RG-P0-PG-CANCEL-42, December 19, 2026. Base 3ed9c5a. This contributes to [task 3.3](../../../../openspec/changes/rg-p0-deps/tasks.md) after 1.1, [Native-34](../native-34/REPORT.md), [Roles-38](../postgres-roles-38/REPORT.md) and [Callers-40](../postgres-callers-40/REPORT.md) for CORE-009, CORE-011, CORE-012 and HUB-024.

## Result

On PostgreSQL 16.16, an authorized read by A returned alpha. The [next read](observations.json) waited on the synthetic table while A's transaction-local role was active. The [test helper](../../../../evaluation/dependencies/postgres_controls/scoped_cancel.py) cancelled that read and confirmed cancellation propagated before the blocker released its lock. The first unscoped checkout saw no rows. B then read bravo. Every checkout used backend 3378.

| Check | Observed |
| --- | --- |
| Identity inside the transaction before the blocked query | Session rg_pool, effective role rg_a |
| Independent observer | Active relation lock wait on the scoped SELECT, blocked by 3379 |
| Time from starting the read through cancellation cleanup | 4,708 microseconds in this run, below the 1.5 s test deadline and 2 s database lock timeout |
| First unfiltered read after cancellation | Session and effective role rg_pool, RLS active, empty result |
| Authorized sibling | Session rg_pool, effective role rg_b, RLS active, bravo only |

The timing distinguishes caller cancellation from a lock timeout. It is a single observation on the development host. The five original role controls and all 13 driver classifications matched the pinned baseline. The server, PID file and socket were absent on shutdown. After leaving the mount namespace the lead rechecked all 49 original host objects, the 26 lab files and the recovery archive. All hashes matched.

This test uses trusted synthetic grants and a disposable private Unix socket. Authentication, encrypted transport, production authorization and release readiness remain open. The existing driver, pool settings, grant fixture and five index outcomes remain unchanged.

## Reproduction

Use the [Native-34 isolation procedure](../native-34/REPORT.md#reproduction-and-isolation) and [WSL profile](../../../../evaluation/dependencies/postgres_controls/WSL.md). Require the 18 pinned replacement archives, 26 substituted objects, input checks and three preflights. Use the copied lab mounted inside the private namespace only. From the mounted checkout with Python 3.12 and assertions enabled, derive a separate entry as follows.

~~~python
scenario = '''from contextlib import asynccontextmanager
grants = {("reader-a", "alpha"): object(), ("reader-b", "bravo"): object()}
a = ("reader-a", "alpha")
b = ("reader-b", "bravo")
seen = report["scoped_cancel"] = {}
seen["before"] = await scoped_read(pool, grants, *a)
pid = seen["before"][0]
@asynccontextmanager
async def observe_role():
    async with pool.connection() as conn:
        class Observed:
            transaction = conn.transaction
            async def execute(self, sql, *args, **kwargs):
                cursor = await conn.execute(sql, *args, **kwargs)
                if sql.startswith("SET LOCAL ROLE"):
                    identity = await conn.execute(
                        "SELECT pg_backend_pid(), session_user, current_user, current_setting('lock_timeout')",
                        prepare=False,
                    )
                    seen["active"] = await identity.fetchone()
                return cursor
        yield Observed()
class ObservedPool:
    connection = staticmethod(observe_role)
async def read_a():
    return await scoped_read(ObservedPool(), grants, *a)
async with (
    await connect(dsn, autocommit=True) as blocker,
    await connect(dsn, autocommit=True) as observer,
    blocker.transaction(),
):
    await blocker.execute("LOCK TABLE public.rg_rows IN ACCESS EXCLUSIVE MODE", prepare=False)
    owner = seen["blocker"] = blocker.info.backend_pid
    async def observe_wait():
        while True:
            cur = await observer.execute(
                "SELECT pid, state, wait_event_type, wait_event, pg_blocking_pids(pid), "
                "strpos(query, 'FROM public.rg_rows WHERE owner =') > 0 "
                "FROM pg_stat_activity WHERE pid = %s", (pid,), prepare=False,
            )
            row = await cur.fetchone()
            if row == (pid, "active", "Lock", "relation", [owner], True):
                seen["waiting"] = row
                return
    loop = asyncio.get_running_loop()
    start = loop.time()
    async with asyncio.timeout(1.5):
        await cancel_blocked(read_a, observe_wait)
    seen["elapsed_us"] = round((loop.time() - start) * 1_000_000)
    if seen["elapsed_us"] >= 1_500_000 or seen["active"] != (pid, "rg_pool", "rg_a", "2s"):
        raise ValueError("invalid scoped cancellation")
    seen["cancelled"] = True
async with pool.connection() as control:
    cursor = await control.execute(
        "SELECT pg_backend_pid(), session_user, current_user, "
        "row_security_active('public.rg_rows'), ARRAY(SELECT value FROM public.rg_rows)",
        prepare=False,
    )
    seen["after"] = await cursor.fetchone()
seen["sibling"] = await scoped_read(pool, grants, *b)
if seen["after"] != (pid, "rg_pool", "rg_pool", True, []) or seen["sibling"][0] != pid:
    raise ValueError("pool reuse mismatch")
'''
from pathlib import Path
import hashlib, json, textwrap
lab = Path("/home/raggard/pg29")
entry = Path("evaluation/dependencies/postgres_controls/qualify.py")
baseline = json.loads(Path("docs/phase0/execution/postgres-roles-38/observations.json").read_bytes())
source = (lab / entry).read_bytes()
roles = entry.with_name("role_cases.py").read_bytes().replace(b"\r\n", b"\n")
caller = entry.with_name("caller_cases.py").read_bytes().replace(b"\r\n", b"\n")
assert hashlib.sha256(source).hexdigest() == baseline["original_sha256"]
assert hashlib.sha256(roles).hexdigest() == baseline["fixture_sha256"]
assert hashlib.sha256(caller).hexdigest() == json.loads(Path("docs/phase0/execution/postgres-callers-40/observations.json").read_bytes())["fixture_sha256"]
cancel = entry.with_name("scoped_cancel.py").read_bytes().replace(b"\r\n", b"\n")
anchor = b"        await pool.open(wait=True, timeout=3)\n"
assert roles.count(anchor) == 1
roles = roles.replace(anchor, anchor + textwrap.indent(scenario, " " * 8).encode())
anchor = b"        async def collect_pools():\n"
assert source.count(anchor) == 1
addition = textwrap.indent((cancel + b"\n" + caller + b"\n" + roles).decode(), " " * 12).encode()
addition += b'\n            from psycopg_pool import AsyncConnectionPool\n            report["role_cases"] = await role_cases(dsn, psycopg.AsyncConnection.connect, AsyncConnectionPool)\n'
derived = source.replace(anchor, anchor + addition)
assert derived.replace(addition, b"") == source
assert lab.stat().st_dev == Path("/tmp/private").stat().st_dev
target = entry.with_name("cancel42.py")
with (lab / target).open("xb") as f:
    f.write(derived)
record = json.loads(Path("docs/phase0/execution/postgres-cancel-42/observations.json").read_bytes())
assert hashlib.sha256(derived).hexdigest() == record["script_sha256"]
assert hashlib.sha256(cancel).hexdigest() == record["fixture_sha256"]
~~~

Run from the disposable lab as 999:989 with zero effective capabilities, umask 077 and an outer 130-second timeout. Keep the existing 45-second pool deadline and disabled TCP listener.

~~~sh
env -i PATH=/usr/bin:/bin LANG=C.UTF-8 /usr/bin/python3.12 -I -B -S \
  evaluation/dependencies/postgres_controls/cancel42.py --profile pgdg16-alias \
  --native-root /home/raggard/pg29/.local/postgresql-16.16/root \
  --native-manifest eval/manifests/postgresql-pgdg16-alias.json \
  --wheel-directory /tmp/raggard-pg-profile-03/wheels \
  --python-environment /tmp/raggard-pg-profile-03/venv \
  --evidence-dir /tmp/raggard-resume-05/pg-lab/cancel42
~~~

Require exit zero and compare the scoped observations independently of the original driver classifier. PIDs, timestamp and duration will vary. The raw receipt is local at %LOCALAPPDATA%/Raggard/qualification/cancel42/driver.json. The repository summary retains the raw and derived SHA-256 values.

## Tests and review

Before implementation the stub produced four assertion failures and one timeout. The cleanup event stayed unset, observer failure and two incorrect read outcomes were accepted, and the supervisor never saw the reader start. The tests use events for synchronization. Pre-run design review required the independent lock observer, direct role check, cleanup of failed observations and a single deadline shorter than the lock timeout.

~~~powershell
$env:PYTHONDONTWRITEBYTECODE='1'
$env:COVERAGE_FILE=Join-Path $env:TEMP 'rg42.coverage'
uvx --offline coverage run --branch -m unittest evaluation.dependencies.postgres_controls.test_scoped_cancel evaluation.dependencies.postgres_controls.test_caller_cases evaluation.dependencies.postgres_controls.test_role_cases evaluation.dependencies.postgres_controls.test_dispositions evaluation.dependencies.postgres_controls.test_wsl_profile
$files=@('evaluation/dependencies/postgres_controls/scoped_cancel.py','evaluation/dependencies/postgres_controls/test_scoped_cancel.py')
uvx --offline coverage report --include='*scoped_cancel.py' --fail-under=100
uvx --offline ruff check @files
uvx --offline ruff format --check @files
uvx --offline --python 3.13 mypy==1.18.2 --cache-dir "$env:TEMP/rg42-mypy" --explicit-package-bases --check-untyped-defs @files
~~~

All 28 tests passed. The two new Python files covered 90 statements and 10 branches with zero misses. Ruff lint, formatting and mypy passed.

Independent Codex review reconstructed the driver in memory and matched its digest and the raw receipt digest. The reviewer confirmed the scoped observations, all 13 driver classifications, the three shutdown checks and the original host, lab and archive hashes. The six focused tests passed on independent replay. The reviewer did not repeat the live run.
