# Two PostgreSQL checkpoints transferred to an independent reader

RG-P0-PG-PORTABILITY-45, December 20, 2026, base 4b42ec4. Partial [task 4.2](../../../../openspec/changes/rg-p0-deps/tasks.md) evidence for CORE-009, CORE-011, CORE-012 and HUB-024 after 1.1 and [Portability-44](../postgres-portability-44/REPORT.md). The owner approved a separate reviewed WSL profile and a disposable synthetic test. The lead owns the [manifest](../../../../eval/manifests/postgresql-portability-45.json), [test](../../../../evaluation/dependencies/postgres_controls/test_portability_profile.py) and this evidence directory.

## What survived transfer

The [live receipt](observations.json) records PostgreSQL 16.16, psycopg 3.3.9, langgraph-checkpoint 4.3.2 and its PostgreSQL adapter 3.1.3. Both roles recovered 001 after reconnect and rollback. Each saw counts 1, 1, 1 for its own tables and zero foreign rows. The adapter then returned checkpoint 010 from each role. Two imports into the independent JSON reader left one pending review per owner. Both 305-byte records preserved approval, source revision v3, byte range [8,24), channel versions and a 7-unit reserve. With 21 and 42 units spent out of 100, 72 and 51 remained.

All 128 namespace tests and schema counts matched, with zero skips, failures or errors. The disposable cluster used a private Unix socket. The PID namespace supervisor reaped the owned postmaster with status zero. All six shutdown assertions passed. Before and after the run, the original 26 lab files, recovery archive, 49 host libraries, interpreter, parser and 18 archives matched. No system installation or old profile changed.

## Decision and verification trail

1. The first test saw 0 projected files where 12 were required. Independent inventory review identified the interpreter size and build timestamp alongside its hash. The overlay updates their dependent digests and leaves 14 files unchanged. The historical Portability-44 script must match before applying the two reviewed substitutions.
2. Driver and namespace preflights passed. The index preflight rejected the old archive reader digest fc9dde78… against f0f00941…. The regression reproduced that disagreement. The signed Ubuntu security index matched both downloaded archives. Windows tar independently recovered the exact installed binaries. No downloaded code ran.

| Host input | Version | Archive SHA-256 |
| --- | --- | --- |
| dpkg | 1.22.6ubuntu6.7 | 50bac6c36952bc5cef45d6c1feb6d103569d823560e2668dab3d7594eb684c7b |
| python3.12-minimal | 3.12.3-1ubuntu0.19 | 88a2a37ce8d1d0bbf3a55728ece8c93b79542b9cbcac267a5431d766075498cd |

The signed InRelease SHA-256 was 2c3ed39ade6742a68a7c7d470bf100fe073a58d27fdaee0decd5d9b978a42701 and main amd64 Packages was 03c80610a9402bdc68fb92ffc2c80d09b60ebb4028e1296461d65570dd806291. The [reproduction commands](REPRODUCE.md) include the signing fingerprint and checks.

3. Independent review recomputed the corrected profile and recommended absolute utility paths. All three preflights passed. The first matrix run failed cleanup. A diagnostic rerun showed 128 cases and only `owned_process_absent` false. PostgreSQL had removed its socket and PID file. The revised launcher gives PID 1 the job of collecting adopted children. It checks the remapped identity, zero effective capabilities and loopback-only network before forking. It requires exactly one successful wait for the recorded postmaster. The qualifier and all its checks remain intact.
4. Independent review cleared that supervisor before the successful live run. A separate reviewer recomputed both records, digests and budgets and verified the sanitized receipt. The raw streams disappeared with the private tmpfs. Their recorded hashes cannot be independently recomputed from the receipt. The regression now checks the 45-second deadline explicitly.

## Offline regression

From PowerShell at the repository root, run the following with the cached tools.

~~~powershell
$env:PYTHONDONTWRITEBYTECODE='1'
$env:COVERAGE_FILE="$env:TEMP/rg45.coverage";$files=@('evaluation/dependencies/postgres_controls/test_portability_profile.py')
uvx --offline ruff check @files
uvx --offline ruff format --check @files
uvx --offline --python 3.13 mypy==1.18.2 --cache-dir "$env:TEMP/rg45-mypy" --explicit-package-bases --check-untyped-defs @files
uvx --offline coverage run --branch -m unittest evaluation.dependencies.postgres_controls.test_portability_profile evaluation.dependencies.postgres_controls.test_portability_cases evaluation.dependencies.postgres_controls.test_checkpoint_cases evaluation.dependencies.postgres_controls.test_checkpoint_profile evaluation.dependencies.postgres_controls.test_wsl_profile evaluation.dependencies.postgres_controls.test_dispositions evaluation.dependencies.test_verified_profile
uvx --offline coverage report --include='*test_portability_profile.py,*portability_cases.py,*wsl_profile.py' -m --fail-under=100
~~~

The 40 offline tests passed with full line and branch coverage of the profile regression and related portability and rendering modules. Ruff formatting, lint and mypy passed. The synthetic handoff does not establish durable replacement storage, arbitrary framework state, crash recovery, lease fencing, authorization in production or full dependency acceptance. Migration cost remains high for live workflows because state, ownership and pending approvals need an explicit mapping per serializer.
