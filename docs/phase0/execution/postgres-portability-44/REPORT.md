# Checkpoint portability on the selected PostgreSQL stack

RG-P0-PG-PORTABILITY-44, December 20, 2026, base a7b0eef. Partial evidence for [RG-P0-DEPS 4.2](../../../../openspec/changes/rg-p0-deps/tasks.md), CORE-009, CORE-011, CORE-012 and HUB-024. The [checkpoint migration review](../maintenance-02/migration/REPORT.md), [workflow contract](../../../contracts/workflows.md), [Checkpoint-39](../postgres-checkpoint-39/REPORT.md) and [Closure-41](../postgres-closure-41/REPORT.md) define the boundary.

## Live qualification stopped before setup

The first host identity check in the [TLS-43 procedure](../postgres-tls-43/REPORT.md#reproduce-the-isolated-observation) failed on the expected 49 original ELF hashes. No mount, PostgreSQL process, framework import or adapter test followed. No installed package or prior lab file changed during this experiment.

The [read-only observation](preflight.json) matched 23 original libraries and exactly 26 [staged replacement members](../native-33/host/replacements.json) at their resolved paths. All 18 archive hashes, all 26 private lab files and the recovery archive matched. The active Python 3.12 executable differs from the [approved input](../../../../eval/manifests/postgresql-wsl.json), with digest 665275d9… instead of a92f0f95…. Keep the isolated profile required even with these library matches. This check does not establish when or why the host changed.

**Resume condition.** Supply a separate host matching the approved profile, or separately review and authorize a new reproducible profile including its interpreter, shared library inventory and dependent manifests. Preserve the existing pins and original lab. Keep task 4.2 pending.

## Offline transfer

The [fixture](../../../../evaluation/dependencies/postgres_controls/portability_cases.py) targets langgraph-checkpoint 4.3.2 with langgraph-checkpoint-postgres 3.1.3, psycopg 3.3.9 and PostgreSQL 16.16. Offline tests inject adapter observations. They exercise a real independent in-memory JSON reader. They cannot establish how the adapter actually serializes these new values.

Two synthetic owners share namespace `handoff` and checkpoint ID `010`. The exporter reads the returned scope, checkpoint ID, channel values, versions and pending writes. Each owner has a separate trusted fixture mapping of approved scope to expected JSON digest, computed before the write. The reader checks it on every import and read. The mapping models a current grant for a known synthetic record. It provides no production authorization or signature validation.

The [tests](../../../../evaluation/dependencies/postgres_controls/test_portability_cases.py) require exactly one pending review write after two imports, a waiting approval, distinct source IDs with revision v3 and byte range [8, 24), and 72 or 51 units left from 100 after spending 21 or 42 and reserving 7. They check withdrawal, conflicting imports, scope drift, a foreign read, changed evidence and lost work. No job executes.

Seven initial tests failed with an empty reader and adapter fixture. A separately granted mismatched ID originally passed, and an absent record raised KeyError instead of the same denial as a foreign record. The reader now checks both the requested scope and embedded ID, and checks authorization before decoding a record.

Migration cost remains high for in-flight runs. Each serializer needs an explicit field mapping and an authoritative budget and grant reconciliation. This experiment covers two fixed JSON-compatible records only. It does not prove crash recovery, arbitrary framework state transfer, lease fencing, interrupt resumption, durable replacement storage or the other replacement contracts.

Independent review found that inserting the fixture inside `run_matrix` made its later `import json` local. The generated script compiled, but line 482 raised `UnboundLocalError` on the earlier binding read. The corrected assembly defines the fixture before the function and inserts only the call and checks in the function. The offline test rebuilds the pinned source and calls its matrix entry with an isolated binding. It verifies the decoded PID reaches the identity check and stops there. No adapter, namespace setup or server runs in that test.

## Verify offline

Run in PowerShell from the project root using the cached tools. The two changed files passed Ruff 0.17.7 and mypy 1.18.2. All 38 tests passed, including eleven new cases. Coverage.py 7.18.0 reported 211 statements and 28 branches with zero misses across the two new files.

~~~powershell
$files=@('evaluation/dependencies/postgres_controls/portability_cases.py','evaluation/dependencies/postgres_controls/test_portability_cases.py')
uvx --offline ruff format --check @files
uvx --offline ruff check @files
uvx --offline --python 3.13 mypy==1.18.2 --cache-dir "$env:TEMP/rg44-mypy" --explicit-package-bases --check-untyped-defs @files
$env:PYTHONDONTWRITEBYTECODE='1'
$env:COVERAGE_FILE="$env:TEMP/rg44.coverage"
uvx --offline coverage run --branch -m unittest evaluation.dependencies.postgres_controls.test_portability_cases evaluation.dependencies.postgres_controls.test_checkpoint_cases evaluation.dependencies.postgres_controls.test_checkpoint_profile evaluation.dependencies.postgres_controls.test_wsl_profile evaluation.dependencies.postgres_controls.test_dispositions evaluation.dependencies.test_verified_profile
uvx --offline coverage report --include='*portability_cases.py' -m --fail-under=100
~~~

## Reproduce the read-only comparison

This diagnostics block expects the observed December 20 drift. It exits on a different library set. It reads the existing host and staged files without mounting, replacing or loading the candidates.

~~~powershell
$archive = wsl.exe -d Ubuntu-24.04 -u raggard --exec wslpath -a "$env:LOCALAPPDATA\Raggard\qualification\native-33\rg-archive33"
@'
from datetime import datetime, timezone
from pathlib import Path
import hashlib, json, sys
lab = Path('/home/raggard/pg29')
native = Path('docs/phase0/execution/native-33/host')
host = json.loads((native/'inventory.json').read_bytes())['host_elf']
archives = Path(sys.argv[1])
profile = Path('eval/manifests/postgresql-wsl.json').read_bytes().replace(b'\r\n',b'\n')
assert hashlib.sha256(profile).hexdigest()=='14cbe6d86c610518fd2134a0a3f1f13c5b8cfc5d4e5cec4fa54ec0202b147c30'
files = json.loads(profile)['files']
def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()
arcs=json.loads((native/'replacements.json').read_bytes())['security_replacements']
assert len(arcs)==18
matches={}
for a in arcs:
    assert digest(archives/(a['name']+'.deb'))==a['sha256']
    for k,v in a['matches'].items():
        path=str((Path('/usr/lib/x86_64-linux-gnu')/k).resolve(strict=True))
        assert path in host and host[path]['package']==a['name']
        matches[path]=v['sha256']
assert len(matches)==26
assert len(files)==26 and all(digest(lab/name)==rec['output'] for name,rec in files.items())
assert digest(lab/'wsl29-inputs.tar.gz')=='84ad4d1ecf4ce4714a3f0a78a84c5a527586d556601cf8a70d297515ab8ab8da'
assert len(host)==49
observed={p:digest(Path(p)) for p in host}
pin=files["evaluation/dependencies/postgres_controls/namespace.py"]["replace"]["6aadb2fdb67d93edade833a074619e6be6b060d25ef47b0cebb6f0aa952bd410"]
python=digest(Path('/usr/bin/python3.12'))
assert all(observed[p]==matches.get(p,v["sha256"]) for p,v in host.items())
assert any(observed[p]!=v["sha256"] for p,v in host.items()) and pin!=python
print(json.dumps(dict(status="blocked_before_setup",observed_utc=datetime.now(timezone.utc).isoformat(),
    observed_host=observed, expected_python=pin, observed_python=python,
    lab_files_verified=len(files),archives_verified=len(arcs)),indent=2,sort_keys=True))
'@ | wsl.exe -d Ubuntu-24.04 -u raggard --exec /usr/bin/timeout 60 /usr/bin/python3.12 -I -B -S - "$archive"
~~~

## Live check after profile qualification

Keep the original [Native-34](../native-34/REPORT.md#reproduction-and-isolation) host checks, private temporary copy and staged member verification. Require an isolated network namespace with only loopback, a Unix socket only, remapped UID 999 and GID 989 with zero effective capabilities, private mode 0700 directories and the clean [WSL-29 preflight commands](../postgres-wsl-29/runs.json) for driver, namespace and index. Stop on any mismatch.

In the [Checkpoint-39 reproduction](../postgres-checkpoint-39/REPORT.md#live-reproduction), derive and verify the full script through its digest check. In the private lab only, use the following addition before writing the derived script under a fresh name. The fixture is defined at module scope so its imports cannot shadow the launcher’s JSON reader. Call it after the synthetic roles and policies exist. Retain the original adapter, bootstrap guard, 45-second matrix deadline, 128 namespace cases and six shutdown checks.

~~~python
port = entry.with_name("portability_cases.py").read_bytes().replace(b"\r\n", b"\n")
assert hashlib.sha256(port).hexdigest() == "93c234b57e238b65517f95ce81e2de468a31771807722fd72d4cffe75ffad3c4"
extra = b"""
    observed = portability_cases(connect, PostgresSaver, empty_checkpoint)
    guard.check()
    print("PORTABILITY44 " + json.dumps(observed), flush=True)
"""
assert derived.count(addition) == 1
anchor = b"def run_matrix(run):\n"
module = port + b"\n\n"
assert derived.count(anchor) == 1
candidate = derived.replace(anchor, module + anchor).replace(addition, addition + extra)
assert candidate.replace(module, b"").replace(extra, b"") == derived
assert hashlib.sha256(candidate).hexdigest() == "a9fb00927d2b5ab17f0b9660d2a1ef3f445c2a0b95fe871d446b54f904ff3104"
assert (lab / "wsl29-inputs.tar.gz").stat().st_dev == Path("/tmp/private").stat().st_dev
with (lab / entry.with_name("portability44.py")).open("xb") as dest:
    dest.write(candidate)
~~~

Use the same bounded command and environment as Checkpoint-39, substituting `portability44.py` and a fresh `/tmp/raggard-resume-02/pgdg16-namespace-portability44` run path. Require exactly one PORTABILITY44 line with the two ordered records matching the independent expected values in `test_round_trip`, byte counts and SHA-256 digests. Recheck original inputs after namespace exit. Record independent review and a separate sanitized receipt before claiming a live result.
