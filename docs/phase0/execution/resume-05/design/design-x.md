Candidate A: independent qualification commands. No files changed, services started, or tests executed.

Caller usage comes first; each command creates a fresh evidence directory and owns one domain:

```sh
python3 -I -B evaluation/dependencies/native_notices/inventory.py \
  --archives /tmp/raggard-resume-02/native-archives \
  --native-root /tmp/raggard-resume-02/native-root \
  --native-manifest docs/phase0/execution/resume-02/native-artifacts.json \
  --wheel-inventory <retained-inventory.json> --wheels <exact-wheel-directory> \
  --evidence-dir /tmp/raggard-native-05

<candidate-python> -I -B evaluation/dependencies/postgres_controls/qualify.py \
  --native-root /tmp/raggard-resume-02/native-root \
  --native-manifest docs/phase0/execution/resume-02/native-artifacts.json \
  --evidence-dir /tmp/raggard-resume-02/postgres-controls-05

python3 -I -B evaluation/dependencies/cache_containment/qualify.py \
  --python <candidate-python> \
  --manifest evaluation/dependencies/dspy_cache/source-manifest.json \
  --evidence-dir /tmp/raggard-containment-05
```

**Problem and grounding.** RG-P0-DEPS needs narrower remaining evidence for CORE-009, CORE-011, CORE-012 and HUB-024. Existing ownership is already domain-specific: `inspect_python_artifacts.py` verifies wheel bytes and records missing notices; `test_postgres_namespace.py` accepts an externally created private socket and tests namespaces; `dspy_cache/runner.py` launches isolated scenarios and recognizes literal expected failures. Preserve those files and historical results. These additions do not constitute full dependency, legal, tenant-isolation, or sandbox acceptance.

**Shape.** Add three directories, each containing its CLI and `test_<domain>.py`. Keep domain dataclasses and pure classification functions in that domain’s CLI; do not create a shared evaluation framework. Each CLI hides subprocess ownership, bounded capture, source verification and cleanup behind one invocation.

Use local discriminated results: `Observed(evidence, checks)`, `BehaviorMismatch(evidence, failed_check)`, and `SetupFailure(evidence, reason)`. Inventory additionally reports unresolved facts without turning them into malformed-input failures. Every report contains task ID, requirement references, command/environment, exact input and script hashes, bounds, raw output locations/hashes, actual exits, observed checks and limitations. Never infer success solely from a child exit code.

1. **RG-P0-DEPS-NATIVE-05 — native and notice inventory.**

   ```python
   Artifact = {identity, path, sha256, bytes}
   NativeMember = {artifact, member, sha256, format, needed, resolution_candidates}
   Notice = {artifact, member, sha256, text_status}
   Inventory = {artifacts, native_members, notices, unresolved}

   inspect_inventory(inputs: InventoryInputs) -> Inventory
   parse_dynamic_section(text: str) -> tuple[str, ...]
   classify_notice(declarations, members) -> NoticeAssessment
   ```

   Validate exactly the retained archive identities/hashes before inspection; compare relevant extracted members with archive bytes. Read bounded archive members and wheel contents without installation. Invoke `readelf` on verified ELF files, never `ldd` or the target binaries. Record DT_NEEDED and host candidate paths/ownership/hashes using read-only loader-cache/package metadata; label candidates as resolver observations, not proof of runtime linkage. Record static archives, vendor markers and missing text separately. Follow legitimate recorded library symlinks only within allowed roots; report other links without following them.

   Behavioral controls: a valid synthetic archive/member maps correctly; altered archive bytes fail before inspection; absent declared notice remains missing; an ELF with no DT_NEEDED remains statically/vendor-unresolved rather than “dependency-free”; ambiguous host candidates remain ambiguous. Tests also reject traversal, escaping links and oversized members.

2. **RG-P0-DEPS-PG-05 — driver and pool controls.**

   ```python
   PgEndpoint = {socket_directory, port, database, user}
   PreparedObservation = {iteration, server_names, driver_entry_counts}
   PoolObservation = {phase, backend_pid, tenant_marker, pending_tasks}
   qualify_postgres(inputs: PgInputs) -> PgReport
   check_prepared_growth(samples, expected_bound) -> CheckResult
   check_pool_lifecycle(observations) -> CheckResult
   ```

   The command owns one fresh cluster and private socket, reusing documented init/start settings and finite resource limits. Validate exact driver, pool, server and libpq identity before behavioral cases. Retain startup and teardown evidence; terminate only owned processes. Do not import the namespace fixture or add pgvector.

   Prepared-statement cases inspect both server catalog and narrowly identified driver bookkeeping after repeated empty statements and deliberate errors. A successful repeated parameterized statement must demonstrate preparation; merely observing zero statements is insufficient. Run observation queries with preparation disabled. Assert bounded counts and post-error recovery.

   Pool cases use one connection to force reuse: cancel a waiting checkout, cancel an executing query, reacquire successfully, and close with bounded task settlement. Tenant-reset controls deliberately leave a synthetic session marker without reset, then show the same backend is clean with reset enabled; authorized marker use still succeeds. No RLS or authorization claim follows. Handshake/thread stalls are setup failures.

3. **RG-P0-DEPS-CACHE-05 — cache reachability and containment probes.**

   ```python
   SourceEdge = {file, sha256, line, imported_symbol, callsite, certainty}
   BoundaryObservation = {probe, boundary, attempted, outcome, control}
   qualify_cache_containment(inputs: CacheInputs) -> CacheReport
   analyze_cache_references(source_root, manifest) -> SourceReachability
   check_boundary(observations) -> CheckResult
   ```

   Hash sources first. Inventory imports and relevant callsites without importing packages; distinguish direct references, unresolved dynamic dispatch and unexamined code. Exercise additional cache paths only through synthetic data and verified upstream APIs.

   Separately run native filesystem/network/process probes under the candidate OS profile. Each denial needs a corresponding permitted synthetic control and verified probe execution. A wrapper startup failure—including bwrap’s known NETLINK_ROUTE denial—is setup evidence. Python hooks cannot satisfy an OS-boundary check. Keep recursion/cache disabled.

**Tradeoffs and alternative.** Per `principle-model-the-domain`, domain records encode distinct evidence states instead of synchronized booleans. Accept small duplication in capture/JSON code for independent review and precise ownership. Reject a shared `Scenario` registry plus generic runner: it hides launching but exposes domain assertions through callbacks and encourages false aggregate acceptance.

Synthesis remains the lead’s responsibility. Open implementation risks are exact prepared-bookkeeping observability and available native network controls. Start with failing classifier tests, then bounded real controls, independent review, and traceability evidence.
