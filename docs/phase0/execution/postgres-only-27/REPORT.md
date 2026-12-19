# PostgreSQL-only dependency selection

RG-P0-DEPS-PG-ONLY-27 • 2026-12-18 • CORE-009, CORE-011, CORE-012 and HUB-024

After 1.1 and 2.1, the owner selected PostgreSQL instead of SQLite. [ADR 0009](../../../adr/0009-postgresql-only.md) supersedes the original distribution objective of OpenSpec 2.3. The lead owns the evaluation profile, decision, instructions and tracking records at base `e0bf30c1a5250fd91190e1c1b16812adfea44395`. Acceptance requires independent verification of the active dependency graph, exact versions and hashes, and preservation of the [sqlite-vec redistribution hold](../sqlite-provenance-26/REPORT.md). No runtime, data, approved PRD or historical fixture changed.

## Selection

The [six inputs](../../../../evaluation/dependencies/postgres.in) retain MCP, LangGraph, its PostgreSQL adapter 3.1.3, Psycopg 3.3.9, FastAPI and Pydantic. The [60-wheel lock](../../../../evaluation/dependencies/postgres.lock) includes psycopg-pool 3.3.3. The native server, libpq and pgvector have separate qualification requirements.

Starting from the [historical Linux graph](../resume-05/sbom/uv.lock), removing langgraph-checkpoint-sqlite drops that adapter, sqlite-vec and aiosqlite. Separating the DSPy comparison drops dspy, diskcache, cachetools, cloudpickle, gepa, json-repair, regex and tqdm. All 60 retained versions and individual hashes match [wheel bindings](../resume-05/sbom/artifact-bindings.json). Keep the 71-component SBOM as historical evidence. Generate the current complete SBOM before acceptance.

## Verification

Windows uv 0.11.2 resolved the six roots with all historical versions constrained. The initial generic Linux target selected a different cryptography 51.0.1 wheel and failed its hash check. Explicitly targeting Ubuntu 24.04 glibc 2.39 preserved the original cp311-abi3 manylinux_2_34 wheel digest. No digest was relaxed. The Windows uv host reported CPython 3.13.2. The installation target was Linux CPython 3.12.

Run from the repository root. Compare the 60 resolved name/version lines with the lock after dropping its comment and hash suffixes.

```sh
uv pip compile evaluation/dependencies/postgres.in --constraint evaluation/dependencies/postgres.lock --python-version 3.12 --python-platform x86_64-manylinux_2_39 --only-binary :all: --no-python-downloads --keyring-provider disabled --no-annotate --no-header
```

The [staging command](../../../../evaluation/dependencies/README.md) installed 60 hash-checked distributions into a fresh temporary directory. Repeating with `--dry-run` reported no changes. WSL Python 3.12.3 read the distribution metadata without importing candidates. A traversal of the frozen uv.lock dependencies including requested extras such as PyJWT[crypto] reproduced 71 historical and 60 current packages. Names normalized for case and punctuation, versions and hashes matched exactly. Adding any SQLite adapter, sqlite-vec, aiosqlite, DiskCache or DSPy root changed the closure. Adding any of the four excluded storage pins separately failed exact lock equality.

An independent native Codex verifier reproduced both dependency closures and all 60 bindings. A direct Python import search in staged sources found no SQLite or DiskCache imports. Static checks do not prove dynamic behavior or absence of SQLite from the Python standard library.

Under the unprivileged WSL account, all 20 offline PostgreSQL policy and observation tests passed.

```sh
timeout 60s python3 -B -m unittest evaluation.dependencies.postgres_controls.test_server_policy evaluation.dependencies.postgres_controls.test_qualify.ObservationOracles
```

The previous sqlite-vec source comparisons, signed sibling evidence and independent license review remain historical. No permission to ship that wheel is inferred. Task 3.3 still requires exact native inputs and live tests. DSPy containment remains unqualified. Downstream and production gates remain closed.
