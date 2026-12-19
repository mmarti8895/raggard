# PostgreSQL caller grants on a pooled connection

RG-P0-PG-CALLERS-40, December 19, 2026. Base 3dec264. This is partial [task 3.3](../../../../openspec/changes/rg-p0-deps/tasks.md) evidence for CORE-009, CORE-011, CORE-012 and HUB-024 after 1.1, [Native-34](../native-34/REPORT.md) and [Roles-38](../postgres-roles-38/REPORT.md).

## What the database returned

A trusted synthetic reader and a requested tenant form one key in a server-owned grant table. The [fixture](../../../../evaluation/dependencies/postgres_controls/caller_cases.py) holds the exact grant object across awaits. Replacement withdraws the previous read even when the new grant names the same caller and tenant. Each permitted query uses a fixed transaction-local role and an explicit parameterized owner predicate in addition to forced row security.

All eight [observations](observations.json) used the same private pool. The database reported backend 3058 on every diagnostic checkout. Each unfiltered diagnostic saw the original pool role, active row security and zero rows. The counters below exclude these independent diagnostic reads.

| Attempt | Operation observed | Returned to caller |
| --- | --- | --- |
| Missing principal | No checkout | Denied |
| Reader A requests Bravo | No checkout | Denied |
| Reader A commits | SET and SELECT | alpha |
| Remove A on checkout | Checkout only | Denied |
| Retry A after removal | No checkout | Denied |
| Reader B rolls back | SET and SELECT | bravo |
| Reissue A after the read, before release | SET and SELECT | Denied |
| Retry B | SET and SELECT | bravo |

The original five unfiltered role observations matched the same backend. All 13 driver classifications matched, including the expected negative controls. The process, PID file and socket were absent after shutdown. All 49 original host hashes, 26 lab hashes and the recovery archive matched after namespace exit.

This evaluates a caller check in front of a shared pool. It assumes trusted caller identity and does not enforce the choice of role against arbitrary SQL. The two fixture owner names stand in for tenants. No product authorization flow, credentials or database schema changed. The private socket uses the existing synthetic trust profile. Authentication, encrypted transport and broader recovery remain open. Keep task 3.3 unchecked and preserve all five [index results](../postgres-wsl-29/index.json).

## Reproduce in the disposable profile

Use the [Native-34 procedure](../native-34/REPORT.md#reproduction-and-isolation) with the [WSL inputs](../../../../evaluation/dependencies/postgres_controls/WSL.md). Require all 18 replacement archives and 26 substituted objects to match before running. Confirm the driver, namespace and index preflights. Use only the copied lab mounted inside the private namespace. Never add this entry to the original lab.

Run the following from the checkout in the private namespace using Python 3.12 without optimization. It adds eight probes inside the copied Roles-38 fixture. Each event is recorded before forwarding the operation to the real connection. The two revocations happen at deterministic context manager boundaries.

~~~python
scenario = '''from contextlib import asynccontextmanager
grants = {("reader-a", "alpha"): object(), ("reader-b", "bravo"): object()}
a = ("reader-a", "alpha")
b = ("reader-b", "bravo")
observed = report["caller_cases"] = {}
@asynccontextmanager
async def observed_connection():
    events.append("checkout")
    async with pool.connection() as conn:
        if phase == "queued":
            grants.pop(a)
        class Observed:
            transaction = conn.transaction
            async def execute(self, sql, *args, **kwargs):
                events.append(sql.split()[0])
                return await conn.execute(sql, *args, **kwargs)
        yield Observed()
    if phase == "release":
        grants[a] = object()
class ObservedPool:
    connection = staticmethod(observed_connection)
for phase, key in (
    ("missing", (None, "alpha")), ("wrong", ("reader-a", "bravo")),
    ("commit", a), ("queued", a), ("withdrawn", a),
    ("rollback", b), ("release", a), ("sibling", b)
):
    events = []
    if phase == "release":
        grants[a] = object()
    try:
        result = await scoped_read(ObservedPool(), grants, *key, rollback=phase == "rollback")
    except PermissionError as exc:
        if str(exc) != "scope denied":
            raise
        result = "denied"
    async with pool.connection() as control:
        cursor = await control.execute(
            "SELECT pg_backend_pid(), session_user, current_user, "
            "row_security_active('public.rg_rows'), ARRAY(SELECT value FROM public.rg_rows)",
            prepare=False,
        )
        observed[phase] = [events, result, await cursor.fetchone()]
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
anchor = b"        await pool.open(wait=True, timeout=3)\n"
assert roles.count(anchor) == 1
roles = roles.replace(anchor, anchor + textwrap.indent(scenario, " " * 8).encode())
anchor = b"        async def collect_pools():\n"
assert source.count(anchor) == 1
addition = textwrap.indent((caller + b"\n" + roles).decode(), " " * 12).encode()
addition += b'\n            from psycopg_pool import AsyncConnectionPool\n            report["role_cases"] = await role_cases(dsn, psycopg.AsyncConnection.connect, AsyncConnectionPool)\n'
derived = source.replace(anchor, anchor + addition)
assert derived.replace(addition, b"") == source
assert lab.stat().st_dev == Path("/tmp/private").stat().st_dev
target = entry.with_name("callers40.py")
with (lab / target).open("xb") as f:
    f.write(derived)
record = json.loads(Path("docs/phase0/execution/postgres-callers-40/observations.json").read_bytes())
assert hashlib.sha256(derived).hexdigest() == record["script_sha256"]
assert hashlib.sha256(caller).hexdigest() == record["fixture_sha256"]
~~~

From the disposable lab, use the same UID 999, GID 989, zero effective capabilities, umask 077 and 130-second outer timeout as Roles-38. Keep the original 45-second pool deadline and private socket. No TCP listener is allowed.

~~~sh
env -i PATH=/usr/bin:/bin LANG=C.UTF-8 /usr/bin/python3.12 -I -B -S \
  evaluation/dependencies/postgres_controls/callers40.py --profile pgdg16-alias \
  --native-root /home/raggard/pg29/.local/postgresql-16.16/root \
  --native-manifest eval/manifests/postgresql-pgdg16-alias.json \
  --wheel-directory /tmp/raggard-pg-profile-03/wheels \
  --python-environment /tmp/raggard-pg-profile-03/venv \
  --evidence-dir /tmp/raggard-resume-05/pg-lab/callers40
~~~

Require exit zero. Compare identity, script hash, bounds, shutdown, classifications and every new observation separately. Backend PID and timestamp will vary. The raw driver receipt is local under %LOCALAPPDATA%/Raggard/qualification/callers40/driver.json. The checked-in summary retains its SHA-256.

## Regression checks

Seven unit scenarios and one sibling rollback control exercise dispatch, selection and release. The first six methods failed with 11 assertion failures against the empty implementation, including missing denials and a missing positive row. An independent design review required a parameterized predicate, unfiltered diagnostics, and withdrawal at checkout and release. The receipt test checks the eight outcomes independently of the driver's existing classifier.

~~~powershell
$env:PYTHONDONTWRITEBYTECODE='1'
$env:COVERAGE_FILE=Join-Path $env:TEMP 'rg40.coverage'
uvx --offline coverage run --branch -m unittest evaluation.dependencies.postgres_controls.test_caller_cases evaluation.dependencies.postgres_controls.test_role_cases evaluation.dependencies.postgres_controls.test_checkpoint_cases evaluation.dependencies.postgres_controls.test_dispositions evaluation.dependencies.postgres_controls.test_wsl_profile
$files=@('evaluation/dependencies/postgres_controls/caller_cases.py','evaluation/dependencies/postgres_controls/test_caller_cases.py')
uvx --offline coverage report --include='*caller_cases.py' --fail-under=100
uvx --offline ruff check @files
uvx --offline ruff format --check @files
uvx --offline --python 3.13 mypy==1.18.2 --cache-dir "$env:TEMP/rg40-mypy" --explicit-package-bases --check-untyped-defs @files
~~~

All 33 tests passed. Coverage measured 108 statements and 12 branches with zero misses across both changed Python files. Ruff check, formatting and mypy passed.

Independent Codex review reconstructed the driver digest, compared the raw receipt hash and confirmed the eight decisions, five role controls and 13 original classifications. Four expected negative controls include the intentional stalled-child timeout. The reviewer checked the three shutdown flags. The separate post-exit file comparison was lead-observed only.
