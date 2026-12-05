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

The actual run used PostgreSQL/libpq 16.15 from three exact Ubuntu archives, psycopg 3.3.9's Python implementation, checkpoint 4.3.2, and store adapters 3.1.1/3.1.3. Native archives were extracted under `/tmp/raggard-resume-02/native-root` using `dpkg-deb --extract`; no system installation or maintainer script ran. [Native artifact records](../../docs/phase0/execution/resume-02/native-artifacts.json) contain exact HTTPS URLs, lengths and SHA-256 values. Verify all three before extracting. Full native dependency, license and advisory closure remains outstanding.

Use a fresh directory under `/tmp/raggard-resume-02` because the fixture restricts its socket to this evaluation root. With `native-root` holding those extracted files, the native library search path is `native-root/usr/lib/x86_64-linux-gnu`; add a local `libpq.so -> libpq.so.5` symlink there if ctypes cannot discover the library. Keep `LD_LIBRARY_PATH` limited to this extracted directory. The [init record](../../docs/phase0/execution/resume-02/postgres-init.json) preserves the exact `initdb` command and result. It uses UTF-8, data checksums, local trust for synthetic fixtures and rejects host authentication. Do not use these authentication settings for product data.

The [start record](../../docs/phase0/execution/resume-02/postgres-start-final.json) preserves the exact server options and bounded process environment. It listens only on a private 0700 Unix socket directory, never TCP. CPU, address-space, file, descriptor, connection and statement limits are finite. The recorded process-count limit is specific to this desktop user's thread baseline; it is not a production containment profile. Do not blindly reuse that baseline on another host.

After recreating that synthetic server, the fixed adapter command is:

```sh
env -i PATH=/usr/bin:/bin LANG=C.UTF-8 \
  LD_LIBRARY_PATH=/tmp/raggard-resume-02/native-root/usr/lib/x86_64-linux-gnu \
  /tmp/raggard-candidate-reproduction/bin/python -I -B \
  evaluation/dependencies/test_postgres_namespace.py \
  --socket-directory /tmp/raggard-resume-02/pgsocket --port 55432 \
  --database postgres --user raggard_eval --expected-store-version 3.1.3
```

For the old control, retrieve the exact `langgraph-checkpoint-postgres` 3.1.1 wheel named in the retained registry metadata and require SHA-256 `6e353aecd8150de144fef8e51a49076f58b7d6830d4cf51392b7ad4d79832ba7`. Extract only its `langgraph/` and matching `.dist-info/` members to a separate temporary `control-site`; reject absolute or traversal paths. Add `--control-site` with that directory and change `--expected-store-version` to `3.1.1`. Keep every other dependency and assertion identical. The expected old result is 128 tests, 62 assertion failures and no errors/skips; the fixed result is 128 passing tests. Setup failures do not count.

The fixture retains unique synthetic schemas and closes its connections. Stop only the owned evaluation server with `pg_ctl -D /tmp/raggard-resume-02/pgdata -m fast -w -t 10 stop`, using the same execution context as startup. The observed server was stopped successfully; [the stop record](../../docs/phase0/execution/resume-02/postgres-stop-retry.json) confirms its PID file and socket were absent. No pooled workload, vector index, checkpoint durability, RLS, tenant authorization or reference benchmark is qualified by these namespace tests.

## Evidence locations and execution context

Frozen worker manifests retain original paths and hashes. [integration-map.json](../../docs/phase0/execution/resume-02/integration-map.json) maps them to byte-identical repository files, or to gzip data whose decompression restores the original bytes. PostgreSQL's archived `test_postgres_namespace.py` path maps to `evaluation/dependencies/test_postgres_namespace.py`; its SHA-256 is recorded in `postgres-tests/evidence.json`. Wheels, generated cache databases and temporary PostgreSQL data are not included in the source tree.

The sandbox denied Unix sockets and stalled async thread controls. Narrow approved runs outside that sandbox supplied actual behavioral results; their setup failures and successful retries are both retained. This is not permission to remove Raggard's production security controls. The standard library, process limits and test audit hooks used here do not replace the pending OS isolation qualification.
