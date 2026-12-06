# RG-P0-DEPS: exact DSPy disk-cache review

Scope: exact downloaded DSPy 3.5.0 wheel cache implementation, disabled-cache initialization, restricted pickle trust limits and next behavioral gate. Requirements: CORE-011, CORE-012; tenant/context/credential isolation in SECURITY.md. No dependency approval or security waiver results from this review. No repository files changed.

Artifact read: `/tmp/raggard-execution/dependencies/artifacts/dspy-3.5.0-py3-none-any.whl`. SHA-256 `4e7b7eb62058b614f8debcbd907aa4252b539fccd555b077068b050141ab6fdd`.

## Actual wheel observations

| Wheel member | SHA-256 |
|---|---|
| dspy/__init__.py | 4828105044e44daecdba922e2d013f589a1f769a9a722ac35dc2f16b0e210d79 |
| dspy/clients/cache.py | 0e0ebbb7dbe7648e528d47daae0a382bc787ec550a5427b1dc64e5c39445d9e0 |
| dspy/clients/disk_serialization.py | 9ba551038b302e677aec2ac84c0aef8baf15261fe74d3b18a91645d445ef579d |
| dspy/clients/__init__.py | bec64413c9f99ee1cfe4579a1d22156ca716e2f19e1708557df7f605b91583aa |
| dspy/utils/caching.py | d8c4c9502cd01a4b657123014889267be99ce121c40637fd9a97045e21259e27 |

Unlike merely inspecting an upstream tag, these observations establish the mitigation source is present in the downloaded wheel. They do not establish installed compatibility or that production executes the intended path.

The root module lazily constructs `dspy.cache` through `__getattr__` under `_cache_lock`. `configure_cache(enable_disk_cache=False, enable_memory_cache=False)` constructs Cache with dictionary placeholders and then assigns it under the same lock. In Cache.__init__, diskcache and RestrictedDisk are imported only inside the enabled-disk branch; cachetools is imported only in the enabled-memory branch. Disabled get/put return before serialization. The default first cache access instead enables both tiers, using default directory and a restricted serializer; failed initialization falls back to memory-only caching.

The lock prevents a concurrent lazy build from overwriting the newly configured cache after assignment. It does not prove no earlier thread has already opened or read the default cache, nor revoke an existing cache object held by another caller. Configure before first request/worker activity and prove it under fresh-process effect instrumentation. Import-time directory resolution is distinct from directory creation: default_cache_dir resolves DSPY_CACHEDIR or the home path, while create_subdir_in_cachedir performs mkdir. This review did not execute import-time paths. Interpreter `sandbox_bundle` archives and snapshots remain a separate cache mechanism unaffected by disabling response caches.

A whole-wheel text scan found direct diskcache imports only in cache.py and disk_serialization.py. Response-cache calls appear in the sync/async decorator and clients/execution.py. This bounded lexical inventory is not a dynamic reachability proof and does not include external dependency consumers.

## Restricted pickle trust limits

Enabled response caching defaults to `restrict_pickle=True`, passes a custom Disk class to FanoutCache and restricts keys and values. Extra `safe_types` entries are checked only to be class objects, then represented as module/qualified-name pairs. The unpickler permits either those pairs or any `openai.types.*` module, then checks the resolved object's class identity. It does not analyze constructors, state hooks or the safety of class behavior. Allowlisting a class consequently trusts its pickle reconstruction behavior; it is not permission to accept arbitrary user classes. The broad OpenAI prefix also trusts the installed package and its import behavior rather than a frozen reviewed list of individual classes.

Primitive data can be decoded without resolving globals. No payload byte ceiling, aggregate object-count ceiling or allocation budget appears in `_restricted_load`; restricting class lookup does not establish resistance to resource exhaustion. NumPy paths use `allow_pickle=False`, but require their own byte/shape/resource limits and selected dependency evidence.

`restrict_pickle=False` bypasses the restricted disk class. `load_memory_cache(..., allow_pickle=True)` separately invokes cloudpickle. Both are policy surfaces that need explicit prohibition for untrusted execution inputs. Preventing code execution also does not prevent an attacker with cache write access from replacing data with well-formed false results.

The POSIX file-backed implementation rejects malformed path components and uses directory-relative no-follow operations for descendants. Its configured root directory is opened without O_NOFOLLOW, so trusted root ownership and parent-directory controls remain necessary; this is an observed trust dependency, not a demonstrated escape. Windows checks explicitly admit a concurrent junction/symlink replacement race. No filesystem attack test was run.

Request-cache keys exclude API key and base-URL fields by default. Cache entries therefore cannot be treated as tenant/resource authorization decisions. Separate scope/revocation proof is still required even with memory-only caching.

## Behavioral status and next gate

No installed diskcache package or downloaded diskcache wheel was found in the inspected execution directories; only registry metadata and resolver-cache metadata exist. The supplied environments are for MCP and stores. Running actual RestrictedDisk now would require more dependencies. No full DSPy install, dependency stubs, rewritten serializer implementation or provider/runtime execution was attempted.

`test_cache_unpickler.py` is a deferred four-case fixture, not a passed test. It refuses versions/source bytes other than the reviewed serializer. It checks valid primitive decoding, rejection of a function canary, rejection of an untrusted class state hook and the documented trust limitation that an explicitly allowlisted class can run its state hook. Canaries only append to an in-memory list; there are no shell/network/file side effects. The fixture tests the real private serializer function after an actual package import; it does not prove FanoutCache behavior or full startup. No imports/tests were executed. Only its syntax was parsed with stdlib AST.

Minimum actionable next gate: provision a separately qualified exact dependency environment, then (1) run a fresh-process public import/configure/first-use test with both response caches disabled and observe no disk-cache opens/reads/writes across sync/async/concurrent first calls, (2) run this serializer fixture, and (3) test real FanoutCache key/value deserialization plus cache-database filename/mode tampering under an isolated worker with filesystem, CPU/memory/time limits. Include permitted-operation controls and scope/revocation cases. Until then retain the DiskCache advisory as unresolved and keep caching disabled; the fact that mitigation source exists is not an approved exception or closure.

Actual verification: stdlib ZIP reads, SHA-256 hashing and lexical inspection succeeded. Fixture syntax parsed successfully. Runtime tests: not run. Result: source-level mitigation presence confirmed; startup non-reachability, safe_types policy enforcement, filesystem safety and dependency qualification remain unverified.
