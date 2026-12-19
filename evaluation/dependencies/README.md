# Dependency qualification experiments

## Active PostgreSQL profile

[postgres-index.json](postgres-index.json) selects `async_hnsw` for asynchronous vector evaluation. It records the preferred case in the existing five-case matrix. The harness still runs all five. Keep the direct flat failure visible and the separate sync bootstrap experimental. To check the selection against the lock, fixture and retained WSL results without a server, run from the repo root

```sh
python -B -m unittest evaluation.dependencies.postgres_controls.test_dispositions
```

Use [postgres.in](postgres.in) and [postgres.lock](postgres.lock) for the Ubuntu 24.04 x86_64 CPython 3.12 evaluation. From the repo root, verify the six direct requirements and all 60 wheel pins against the [Native-33 inventory](../../docs/phase0/execution/native-33/python.cdx.json). The check runs offline and prints the verified requirements. Stop if it fails. Changes to the inventory digest require a new dependency review.

```sh
python -I -B evaluation/dependencies/verified_profile.py
python -B -m unittest evaluation.dependencies.test_verified_profile
```

To stage the verified wheels in a fresh directory, run this block in a POSIX shell. It passes only the verified output to uv. Add `--dry-run` to `uv pip install` to check the selection without installing packages.

```sh
pins=$(python -I -B evaluation/dependencies/verified_profile.py) || exit 1
stage=$(mktemp -d) || exit 1
printf '%s\n' "$pins" | uv pip install --target "$stage" --python-platform x86_64-manylinux_2_39 --python-version 3.12 --require-hashes --no-python-downloads --only-binary :all: --keyring-provider disabled -r -
```

Expect 60 distributions. [ADR 0009](../../docs/adr/0009-postgresql-only.md) excludes the SQLite adapter and separates DSPy. The [driver controls](postgres_controls/README.md) still require their own exact native and Python inputs. Do not substitute this profile for those fixtures.

## Historical experiments

[Dependabot alert #1](https://github.com/mmarti8895/raggard/security/dependabot/1) identifies DiskCache 5.6.3 in the [historical 71-package inventory](../../docs/phase0/execution/resume-05/sbom/README.md). Keep that directory as evidence only. Do not run `uv sync` there or install its DSPy stack. The [advisory](https://github.com/advisories/GHSA-w8v5-vhqr-4h9v) lists no patched version at review time. The active profile excludes both packages. This check does not qualify caching, recursion or a future DSPy release.

The SQLite and mixed dependency instructions below and in the resume guides describe earlier experiments only. Do not use them to provision current environments.

These synthetic tests contribute to RG-P0-DEPS (CORE-009, CORE-011, CORE-012, HUB-024). They exercise actual installed upstream libraries. They do not implement Raggard or qualify its authentication, authorization, tenant isolation, sandbox or production deployment. The [second-run guide](RESUME-02.md) adds wheel integrity, real PostgreSQL namespace controls and DSPy cache experiments; it does not qualify the whole PostgreSQL store.

The lead retained Python 3.12.3 test environments under `/tmp/raggard-execution/lead`. These directories are disposable. Reconstruct on a suitable Linux Python 3.12 host using the repository-owned hash locks below. Installation needs registry access and executes candidate libraries during tests; use a credential-free isolated evaluation environment. Do not sync these experimental locks into the application or global interpreter.

From the repository root, after creating separate temporary environments with the existing `uv` tool:

```sh
uv venv --python 3.12 /tmp/raggard-store-fixed
uv pip sync --python /tmp/raggard-store-fixed/bin/python --require-hashes --only-binary :all: docs/phase0/dependency-results/resolution/store-fixed.lock
env -i PATH=/usr/bin:/bin PYTHONDONTWRITEBYTECODE=1 timeout 45 /tmp/raggard-store-fixed/bin/python -I -B evaluation/dependencies/test_sqlite_namespace.py

uv venv --python 3.12 /tmp/raggard-store-control
uv pip sync --python /tmp/raggard-store-control/bin/python --require-hashes --only-binary :all: docs/phase0/dependency-results/resolution/store-vulnerable.lock
env -i PATH=/usr/bin:/bin PYTHONDONTWRITEBYTECODE=1 timeout 45 /tmp/raggard-store-control/bin/python -I -B evaluation/dependencies/test_sqlite_namespace.py

uv venv --python 3.12 /tmp/raggard-mcp
uv pip sync --python /tmp/raggard-mcp/bin/python --require-hashes --only-binary :all: docs/phase0/dependency-results/resolution/mcp.lock
env -i PATH=/usr/bin:/bin LANG=C.UTF-8 TMPDIR=/tmp timeout 45 /tmp/raggard-mcp/bin/python -I -B evaluation/dependencies/test_mcp_audience.py --validate-resource off
env -i PATH=/usr/bin:/bin LANG=C.UTF-8 TMPDIR=/tmp timeout 45 /tmp/raggard-mcp/bin/python -I -B evaluation/dependencies/test_mcp_audience.py --validate-resource on
```

The old SQLite and disabled-audience runs deliberately return nonzero. Treat that as evidence only when the expected behavioral assertions fail; an import error, timeout or fixture exception is not a valid negative control. The vulnerable adapter belongs only in this disposable synthetic control environment. All other store dependency versions match the fixed environment.

Observed SQLite result: 128 unique tests, 62 failures with adapter 3.1.1; 128 passing with 3.1.2. Both use checkpoint 4.3.2. Modern core validation already protects some direct operations; the older adapter's batch paths still fail. Assertions cover direct and batch sync/async paths, malformed namespaces, no mutations on rejected mixed batches, sibling prefixes, literal metacharacters, case and wildcard boundaries, with permitted operations as positive controls.

Observed MCP result: one test with nine HTTP/dispatch subcases. Disabling intended-resource validation produces three failures: wrong, absent and wrong-path resources reach the tool. Enabling validation passes all nine. Synthetic decoded claims come from a fixture verifier; this does not test JWT signatures, issuer verification, OAuth flows or Raggard resource ACLs. ASGI transport remains in process; a test audit hook rejects network and process creation.

This session's sandbox stalled even the standard-library `asyncio.to_thread(lambda: 42)` control. An approved outside-sandbox run returned 42; the final SQLite tests used that approved execution context with a sanitized environment. This is a recorded environment limitation, not evidence of an upstream defect or permission to weaken production isolation.

See [the consolidated evidence](../../docs/phase0/dependency-results/REPORT.md), retained red/green logs and JSON evidence. The original temporary filenames remain in historical command records; the persisted tests have matching SHA-256 hashes. No aggregate `python -m evaluation.dependencies` approval program exists. The full dependency acceptance gate remains incomplete.
