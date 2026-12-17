# Reproducing the second dependency qualification run

These are synthetic upstream dependency experiments for RG-P0-DEPS. They do not qualify Raggard, waive the DiskCache finding, or approve production dependencies. The owner permits OpenAI API use but set evaluation spending to **$0**. No model or embedding service is called by these experiments.

Run from the repository root. Use Linux x86_64, Python 3.12 and a credential-free temporary environment. The observed interpreter was Python 3.12.3. Reuse the unchanged experimental lock; do not install it into a system interpreter or an application environment.

```sh
uv venv --no-config --no-python-downloads --python /usr/bin/python3 \
  --cache-dir /tmp/raggard-eval-uv-cache /tmp/raggard-candidate-reproduction
uv pip sync --no-config --no-python-downloads \
  --python /tmp/raggard-candidate-reproduction/bin/python \
  --require-hashes --only-binary :all: --keyring-provider disabled \
  --index-url https://pypi.org/simple --cache-dir /tmp/raggard-eval-uv-cache \
  docs/phase0/dependency-results/resolution/candidate.lock
uv pip check --python /tmp/raggard-candidate-reproduction/bin/python
```

Check Python's version first; this command deliberately does not download another interpreter. The observed installation contained 71 distributions and passed `uv pip check`. Registry retrieval needs network access. A setup failure is not a behavioral negative result.

## Wheel bytes and embedded notices

```sh
python3 -I -B -O evaluation/dependencies/wheel_artifacts/test_inspect_python_artifacts.py
python3 -I -B evaluation/dependencies/wheel_artifacts/select_and_fetch_wheels.py \
  --resolution docs/phase0/dependency-results/resolution \
  --tags docs/phase0/dependency-results/wheel-artifacts/logs/pip-compatible-tags.log \
  --destination /tmp/raggard-wheel-reproduction --fetch
python3 -I -B -O evaluation/dependencies/wheel_artifacts/inspect_python_artifacts.py \
  --metadata-dir docs/phase0/dependency-results/resolution/metadata \
  --wheel-dir /tmp/raggard-wheel-reproduction/wheels \
  --selection /tmp/raggard-wheel-reproduction/selected-wheels.json \
  --output /tmp/raggard-wheel-reproduction/inventory.json
```

The tests must pass all 13 cases. The collector must exit **2** for sqlite-vec's missing embedded license text. It verifies 71 selected wheels, including their WHEEL metadata and RECORD, without importing them. Exit 2 is an unresolved evidence result, not a production pass. Exit 1 is invalid input or failed collection; do not reuse an older output after failure. Exact source licenses recovered separately do not repair missing wheel notices or approve redistribution. The [license supplement](../../docs/phase0/dependency-results/sqlite-vec-license/REPORT.md) preserves that distinction.

To reproduce the supplement without modifying archived evidence, copy it into a new temporary directory named `licenses`, with a sibling `artifacts/wheels` holding the exact retrieved sqlite-vec wheel. For example:

```sh
mkdir -p /tmp/raggard-license-reproduction/artifacts/wheels
cp -R docs/phase0/dependency-results/sqlite-vec-license /tmp/raggard-license-reproduction/licenses
cp /tmp/raggard-wheel-reproduction/wheels/sqlite_vec-0.1.9-*.whl \
  /tmp/raggard-license-reproduction/artifacts/wheels/
python3 -I -B -O /tmp/raggard-license-reproduction/licenses/verify_sqlite_vec_license_evidence.py
```

Start with a new reproduction directory; the verifier writes its output beside that temporary copy. Its exit 0 means the exact required source-license and release relationships hold. The reviewed correction rejects omitted license entries even when optimized Python is used. It leaves distribution approval explicitly ungranted.

## DSPy response caching and serializer controls

The fixture, runner and source manifest belong together in `evaluation/dependencies/dspy_cache/`. The runner requires a new output directory and launches each scenario in a fresh process.

```sh
env -i PATH=/usr/bin:/bin LANG=C.UTF-8 python3 -I -B \
  evaluation/dependencies/dspy_cache/runner.py \
  --python /tmp/raggard-candidate-reproduction/bin/python \
  --evidence-dir /tmp/raggard-cache-reproduction
env -i PATH=/usr/bin:/bin LANG=C.UTF-8 \
  /tmp/raggard-candidate-reproduction/bin/python -I -B -O \
  evaluation/dependencies/dspy_cache/test_fixture_gates.py
```

The runner exits 0 only when all seven expected outcomes occur. Default and late-disable controls intentionally fail the cache-absence assertion after real cache activity; the four disabled-cache cases and serializer case pass. An import failure, signal, timeout or different assertion cannot satisfy a control. Each LM keeps `cache=True` while the global disk and memory tiers are disabled. Repeated and concurrent calls exercise real public APIs through synthetic engines. No provider response is mocked as a successful remote request.

The retained syscall trace is gzip-compressed without changing its original bytes. Decompress it into a temporary file to reproduce the summary:

```sh
gzip -dc docs/phase0/dependency-results/dspy-cache/run-05-syscalls.log.gz \
  > /tmp/raggard-cache-run05.trace
python3 -I -B -O evaluation/dependencies/dspy_cache/summarize_trace.py \
  --trace /tmp/raggard-cache-run05.trace \
  --evidence docs/phase0/dependency-results/dspy-cache/run-05/evidence.json
```

The classifier records one denied, exact-source urllib3 IPv6 capability probe per process. The audit guard still raises before bind. No Internet endpoint operation appeared in the observed trace; native libc made failed local name-service socket attempts. Neither Python audit hooks nor a trace establishes OS containment. The [worker report](../../docs/phase0/dependency-results/dspy-cache/README.md) details boundaries and helper-test commands. Its original relative paths describe the temporary worker directory; use this guide and the [integration map](../../docs/phase0/execution/resume-02/integration-map.json) for repository locations.

## PostgreSQL namespace controls

The historical Ubuntu 16.15 server is affected by CVE-2026-6460. Do not recreate or launch that cluster. Use the [patched candidate instructions](postgres_controls/README.md) for live tests. The [original archive identities](../../docs/phase0/execution/resume-02/native-artifacts.json) and [shutdown receipt](../../docs/phase0/execution/resume-02/postgres-stop-retry.json) remain historical evidence.

The old adapter 3.1.1 had 62 assertion failures in 128 cases. Adapter 3.1.3 passed all 128. Those results concern namespace behavior only. They do not establish server security, tenant authorization or checkpoint durability.

## Evidence locations and execution context

Frozen worker manifests retain original paths and hashes. [integration-map.json](../../docs/phase0/execution/resume-02/integration-map.json) maps them to byte-identical repository files, or to gzip data whose decompression restores the original bytes. PostgreSQL's archived `test_postgres_namespace.py` path maps to `evaluation/dependencies/test_postgres_namespace.py`; its SHA-256 is recorded in `postgres-tests/evidence.json`. Wheels, generated cache databases and temporary PostgreSQL data are not included in the source tree.

The sandbox denied Unix sockets and stalled async thread controls. Narrow approved runs outside that sandbox supplied actual behavioral results; their setup failures and successful retries are both retained. This is not permission to remove Raggard's production security controls. The standard library, process limits and test audit hooks used here do not replace the pending OS isolation qualification.
