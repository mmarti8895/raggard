# RG-P0-PG-INDEX-13 entry and fixture design

Status: concrete proposal for independent review, not an approved runtime or execution receipt. Parent RG-P0-DEPS / OpenSpec 3.3. Requirement references: CORE-009, CORE-011, CORE-012, HUB-024, FR-04, FR-08. Dependencies: completed Namespace12; authenticated pgvector artifact; independent profile/fixture review. Scope: separately verified extracted PostgreSQL+pgvector prefix and four public store cases. No production changes, dependency upgrades, provider calls, paid spending, source build, system install or runtime execution occurred in this design task. The existing roots, source pins, manifests and receipts remain authoritative and unchanged.

## Decision and alternatives

Use a new entry with a distinct frozen `VerifiedIndex` composition record. Reuse the unchanged namespace verifier for the ORIGINAL native and Python fixtures, and reuse its bounded process/ownership helpers. Verify the combined prefix separately. Reuse `namespace.activate(base_namespace)` to keep Python loading and libpq identity exactly as reviewed; use the combined prefix only for the native PostgreSQL server/tool processes. The Python client's original libpq and server prefix need not be colocated. Both versions remain 160016.

Alternatives evaluated:

| Alternative | Disposition |
| --- | --- |
| Add vector files to original root or amend original manifest | Reject: violates exact historical profile and immutable input requirements. |
| Manufacture a `VerifiedProfile` pointing at combined root | Reject: old verifier does not accept that root or extension extras; a dataclass instance is not proof. |
| Monkeypatch namespace constants or replace its `native` field | Reject: hides new authority behind old proof and changes identity semantics. |
| Completely standalone copy of all namespace verification/lifecycle code | Feasible but larger and likely to duplicate the already corrected startup/cleanup behavior. Reserve only for a demonstrated helper incompatibility. |
| Separate entry composing base proof plus combined-prefix proof | Selected: new authority is explicit; source hashes and original tests remain unchanged. |
| Place extension in first case schema | Reject: later cases can resolve unqualified migration tables in that schema and silently skip their own setup. |
| Four independent databases | Feasible but unnecessary extra lifecycle. Dedicated extension-only schema plus four case schemas is sufficient for this experiment. |

This is an evaluation harness, not a new production abstraction or provider dependency. No runtime model API enters the contract.

## Interfaces and proof boundary

Proposed interfaces (contracts, not implemented declarations):

```text
verify_index(run_root: Path) -> (VerifiedIndex, NamespaceHelpers)
index_native_environment(verified: VerifiedIndex) -> exact native environment
activate_client(verified: VerifiedIndex) -> namespace.activate(verified.base)
check_server(verified, postmaster_binding) -> ServerObservation
check_extension_backend(verified, connection) -> ExtensionObservation
run_four_cases(verified) -> CaseObservations[4]
accept_observations(observations) -> qualification disposition
```

`VerifiedIndex` carries `base: VerifiedNamespace`, `combined_root`, `combined_tree_digest`, `extension_archive_digest`, `extension_inventory_digest`, and the exact run binding. Construction occurs only after every profile check succeeds; no caller-supplied receipt or success boolean substitutes for checking bytes. The returned `NamespaceHelpers` is the module whose source the profile checked before import; this preserves Python class identity for `namespace.activate(base)`. The runtime entry separately authenticates its downstream fixture source before activation. Old `VerifiedProfile`, `VerifiedNamespace`, and profile registries are neither extended nor overwritten. `pg.native_environment` is not called with a made-up record: the new function returns an environment bound to the new proof. `namespace.server_identity` hardcodes the base root and must NOT be reused for the combined server; implement the small explicit identity query/binding function in the new entry.

To reuse `namespace.RunPaths.from_path` without a source change, use fresh direct children named `/tmp/raggard-resume-02/pgdg16-namespace-index13-<suffix>`. The index entry additionally requires the `index13-` discriminator, private owned paths and a fresh root. This is an index task despite the historical path spelling. Port remains 55436 with one cluster at a time; exact socket path and PID binding, not port alone, establish ownership. `verify_namespace(run)` then creates its authentic base proof using that validated run. `namespace.activate(base)` does not start a server.

Bootstrap the pinned `/usr/bin/python3.12 -I -B -S` with exactly `PATH=/usr/bin:/bin` and `LANG=C.UTF-8`. Check host digest and flags before importing selected code. Hash-check namespace.py BEFORE importing it (observed SHA256 `49a13b44a7faac17392b0480fe533ee33a82e79da635927bfada3d5278260080`). Its original manifest, qualify.py and namespace fixture source hashes remain enforced by its own entry. The trusted runtime entry pins the new profile module, which pins the new artifact manifest; reject a self-consistent caller-generated replacement. No hidden activation flag/token bypass.

Verification order: clean host and profile-source checks; base `verify_namespace`; authenticated extension archive/inventory; exact combined tree; pinned four-case fixture; THEN client activation/native subprocess launch. Every parent, case child, and signal observer uses this same new verified entry. A child independently re-verifies all inputs. The signal observer pins the entry, not vice versa. Preflight stops before `ctypes.CDLL`, selected imports or native candidate execution. Verification may invoke only the same bounded host archive parser already accepted for provenance; it is not candidate runtime execution.

Reuse unchanged helpers only where their semantics fit: `file_bytes`, `safe_path`, `verify_snapshot`, `write_json`, `supervise`, `successful_command`, `resource_limits`, `process_start`, `owned_processes`, `reconcile_startup`, `inspect_postmaster`, `bound_run`, `RunInterrupted`, bootstrap guard. Pass the explicit combined executable/root to ownership helpers. Reuse lifecycle patterns without delegating to `namespace.qualify` or `run_matrix`, which are fixed to Namespace12. The original 128-case acceptance function must not be loosened to accept four cases.

## Acyclic source trust graph

Arrows below mean an enforced hash check BEFORE importing/consuming the target. All top-level launcher files are reviewed trusted source supplied by the operator's invocation; executing a file does not authenticate that file itself.

```text
trusted index signal observer -> index runtime entry
trusted index runtime entry   -> index profile module
trusted index runtime entry   -> index behavioral fixture
trusted prefix builder       -> index profile module
index profile module         -> new artifact manifest
index profile module         -> unchanged namespace.py
new artifact manifest        -> immutable archive/inventory/base-data references
unchanged namespace.py       -> existing namespace manifest and its existing graph
```

The profile's downstream manifest binds artifact inputs and tree rules ONLY. Neither that manifest nor the profile pins the runtime entry, signal observer, builder, or behavioral fixture. The fixture imports no index runtime/profile module and receives its runtime context/identity callback from the entry; it is a leaf in this source graph. The entry pins profile and fixture but does not pin observer. The observer pins entry and relies on the entry's downstream checks. A builder pins the profile, never the reverse. No module embeds its own hash, and no source reads a receipt to approve its own bytes. The original namespace graph stays unchanged.

Direct invocation of index.py trusts that reviewed index.py file as a root, exactly as direct invocation of the old namespace entry trusted its source. For signal runs the reviewed observer is the root and authenticates index.py. These are explicit trusted-code boundaries, not an entry-self-authentication claim. The host executable, interpreter startup and standard library remain trusted as already documented. A reported digest of the running entry is an observation for comparison with independent review, not an enforced self-pin.

At trusted parent startup record its entry's current digest for same-run consistency. Before launching a child from the same path, require the file still matches that baseline. Each child checks the same hardcoded downstream pins again. This detects later source changes under the existing no-concurrent-same-user-mutation assumption; it cannot detect replacement of the trusted entry before initial invocation and is not described as doing so. Do not accept a caller-supplied expected-entry-hash parameter as new authority. The independent reviewer verifies root-source digests against the reviewed receipt before actual invocation.

Produce a detached review/source receipt LAST, containing exact hashes of manifest, profile, builder, fixture, entry, observer and tests. That receipt can bind all completed artifacts because none of those artifacts contains or consumes its digest for runtime authority. It may reference the reviewed design and commands. This is an audit/evidence manifest, distinct in name and function from the enforced artifact profile manifest. Do not place the audit receipt hash back into any source or artifact manifest it covers. Otherwise the circular-hash problem returns.

Freeze in dependency order: artifact inventory/manifest; profile module; builder and fixture; runtime entry; signal observer; detached review receipt. A change to a leaf requires updating only upstream enforced pins, then regenerating the detached receipt. The lead owns final pin integration after both workers' files stop changing. A change after review invalidates the affected review evidence; an observed self-digest does not repair it.

## Two-worker implementation boundary

Two disjoint workers are worthwhile: profile preparation/provenance is independently testable with synthetic data, while runtime/fixture/lifecycle work shares a different set of stateful concerns. Keep entry and fixture with ONE worker; splitting them would create unnecessary coupling. Both workers must preserve others' edits and all original files. No implementation is performed by this design task.

| Owner | New files / responsibility | Explicit non-ownership |
| --- | --- | --- |
| Profile worker | `evaluation/dependencies/postgres_controls/index_profile.py`, `prepare_index.py`, `test_index_profile.py`; draft new `eval/manifests/postgresql-index-candidate.json`; dedicated new prefix-preparation evidence | No old namespace/qualifier edits; no runtime entry, behavioral fixture or observer; no selected/native execution |
| Runtime worker | `evaluation/dependencies/postgres_controls/index.py`, `test_index.py`, `test_index_interruption.py`; `evaluation/dependencies/test_postgres_index.py`; new bounded runtime evidence contracts | No profile/manifest edits or original files; no prefix creation; no native execution until concrete reviewed contract and tests satisfy prerequisites |
| Lead | Final integration, enforced hash constants after dependency files freeze, detached source receipt, task/traceability/report changes, authorized execution coordination | Does not weaken evidence or amend original source pins |

Proposed profile API, finalized before worker implementation:

```text
profile.verify_index(run_root: Path)
    -> tuple[VerifiedIndex, NamespaceHelpers]
profile.index_native_environment(verified: VerifiedIndex)
    -> dict[str, str]
profile.prepare_index(run_root: Path)
    -> tuple[VerifiedIndex, NamespaceHelpers]
```

`verify_index` performs read-only provenance checks and never activates native libraries, imports selected dependencies, creates a run directory or launches PostgreSQL. It validates the lexical run_root and index-specific discriminator itself, then constructs the unchanged namespace.RunPaths through its factory. The runtime caller obtains the bound run from `verified.base.run`; it does not need to import namespace separately. The function returns the same checked namespace module handle used to construct `base`. `index_native_environment` accepts only this proof type and creates the exact combined native environment. `prepare_index` is called only by the reviewed builder CLI: verify immutable input provenance, exclusively create the fixed new prefix from data, then invoke full `verify_index`; existing destination fails without overwrite. The profile may factor private input checks for builder reuse, but `VerifiedIndex` is never returned before the finished combined tree passes. Neither function accepts arbitrary archive/native-root/manifest overrides. Synthetic tests may use inert test fixtures without turning test parameters into production bypasses.

The runtime worker consumes those APIs; it owns all client activation, SQL/backend identity, fixture context, accepted result classification, subprocess limits and teardown. Before candidate activation it hash-checks the fixture, and it imports/runs fixture code only afterward. `NamespaceHelpers` permits unchanged helper reuse without duplicate imports creating incompatible dataclass types. The behavioral fixture accepts only a validated context with owned socket/role/database/schema prefix and a backend-identity callback; it performs no profile verification, prefix construction, process signaling or lifecycle launch itself. Its only selected-code access follows entry activation.

Parallel work can start after this interface freezes: profile worker uses synthetic archive/tree tests; runtime worker uses synthetic proof/ownership/supervisor stubs and freezes four-case result tests. Runtime verification cannot actually pass until the completed profile and final fixture hashes are installed in the entry. No temporary all-zero hash or permissive placeholder may survive integration. Builder/profile preparation and actual native entry execution remain sequential activities after their respective checks and review.

## Independent combined-prefix proof

Proposed new fixed path: `/tmp/raggard-pg-index-13/runtime-prefix` (exclusive creation by future preparation work; no existing root overwrite). The final reviewed manifest binds its exact lexical path. Copy the verified base payload into a fresh owned tree using data operations only, then add the exact package data members. No hardlinks back to original roots, maintainer script execution, package-manager install, system registration, host-directory writes or path rewriting. Explicitly retain the existing approved relative libpq alias with its original target. The new proof is not a call to the old native verifier against this path.

Source package identity: `postgresql-16-pgvector` `0.8.7-2.pgdg24.04+1` amd64, archive 269092 bytes, SHA256 `8db618ce0d3505fbe81edcbcb6518be0e113bb9ce4f569f934b0101bcba4bfc2`. Static retained inventory contains 91 data members: 21 directories and 70 regular files; 3 control members: directory plus two files. Control metadata stays evidence, never executable runtime content. Preserve all payload files, including documentation/notices, headers, upgrade SQL and LLVM bitcode, in the exact tree inventory.

Expected non-directory union is 1945 base members plus 70 extension files = 2015 ONLY if overlap validation proves disjoint non-directory paths. Reject every collision, including file/directory collisions; compatible shared directory paths are enumerated once. Do not turn that arithmetic into an unverified constant. Bind every path, kind, mode, size/hash or link target and owned preparation metadata; validate all ancestors and exact directory inventory too. Reject extra members, special files, absolute/escaping links, set-id bits, malformed/duplicate names and changed manifests before loading anything. Reverify original base inputs as well as copy correspondence. Preparation must use exclusive writes and bounded archive parsing, never unrestricted tar extraction.

`vector.so` is expected at `PREFIX/usr/lib/postgresql/16/lib/vector.so`, 194632 bytes, SHA256 `2662baf4d36ea56132b6305e3e69ac9877cf0fc1f750c72ba9bea181b53861dd`. The frozen `vector.control` says version 0.8.7, `$libdir/vector`, relocatable true; it does not specify an alternate script directory. Preserve the exact corresponding `vector--0.8.7.sql`. Schema relocatability is not filesystem relocation proof.

The security reviewer reports ELF DT_NEEDED only `libc.so.6`, maximum GLIBC version 2.38 and no RPATH/RUNPATH. This is static linkage evidence, not proof of successful symbol resolution or a certified host closure. Host libc/loader/stdlib/tools remain trusted. LLVM bitcode and optional server JIT modules stay inventoried but inert: JIT off at startup and asserted per session; no compilation, preload or JIT probe. Reject observed LLVM/JIT mappings in inspected server/backend processes; do not broaden scope by installing LLVM. A metadata dependency declaration does not itself justify execution.

## Exact lookup and runtime identity

Expected native directories are:

```text
BINDIR    PREFIX/usr/lib/postgresql/16/bin
SHAREDIR  PREFIX/usr/share/postgresql/16
PKGLIBDIR PREFIX/usr/lib/postgresql/16/lib
control   SHAREDIR/extension/vector.control
SQL       SHAREDIR/extension/vector--0.8.7.sql
library   PKGLIBDIR/vector.so
```

`initdb -L` binds initdb's shared data; it does not alone bind the server's extension lookup. After starting the exact verified combined server, before extension creation, query `pg_catalog.pg_config()` for BINDIR, SHAREDIR and PKGLIBDIR and require the above absolute values. REL_16_16 source has the SQL function call `get_configdata(my_exec_path, ...)`; that common routine derives these directories via the path helpers. This makes the query a useful runtime relocation check, rather than assuming the control-file `relocatable` flag establishes paths. Sources: [server SQL function](https://raw.githubusercontent.com/postgres/postgres/REL_16_16/src/backend/utils/misc/pg_config.c), [path configuration routine](https://raw.githubusercontent.com/postgres/postgres/REL_16_16/src/common/config_info.c). Browsed 2026-12-13; upstream source observation is not source-to-PGDG-binary reproducibility proof.

Require availability version 0.8.7 and the exact inventoried control/SQL paths; create only that explicit version. Under the verified directory outputs and exact control without a `directory` override, PostgreSQL extension lookup uses its extension subdirectory. [REL_16_16 extension source](https://raw.githubusercontent.com/postgres/postgres/REL_16_16/src/backend/commands/extension.c). If actual directory outputs differ, STOP; no copy into a host directory, loader fallback, control edit or opportunistic symlink.

For each connection capture backend PID from SQL, UID/executable/start ticks and ownership under the bound postmaster. Before using a PID for /proc observation validate its current start identity; require exact combined `postgres` executable. Execute an explicitly schema-qualified vector operation to force load in that SAME backend, then inspect `/proc/<backend-pid>/maps` while connection remains open. PostgreSQL extension libraries load in backend processes, so the postmaster's maps alone are insufficient. Require exactly the expected `vector.so` absolute path, no alternate/deleted vector mapping; compare mapped inode/device and current file identity/hash. Reject read failures rather than silently omitting identity. Record the observed mapping and process binding for bootstrap and all four cases; inspect again after use. `pg_extension.extversion = '0.8.7'` alone is insufficient. Validate extnamespace and relevant extension-owned C-function `probin` values, but catalog strings alone are also insufficient.

Continue exact client libpq map/version checks from namespace.activate(base), owned socket, server version 160016, role/database/data_directory/port, no TCP and JIT off. Preserve the existing exclusion of concurrent same-user fixture mutation; these checks do not establish kernel containment or protection against that threat.

## Public fixture contract

Create one extension-only schema `rgidx_<run>_ext` in the fresh disposable database and explicitly `CREATE EXTENSION vector WITH SCHEMA <ext> VERSION '0.8.7'`. This is a separately recorded extension-creation positive control. Require extension absence beforehand. Do not use CASCADE or IF NOT EXISTS to conceal leftovers. Its expected vector objects are shared read-only fixtures; it must contain no store/migration tables.

Create four fresh schemas `rgidx_<run>_{sync_flat,sync_hnsw,async_flat,async_hnsw}`. Each connection uses only `search_path = <case>, <ext>` with implicit pg_catalog; never include public, another case or `$user`. Safely compose identifiers through psycopg.sql, assert current_schema and resolved vector type OID before setup, then inspect schema-qualified catalogs after setup. No untrusted inputs enter identifiers. All roles/data are synthetic and local; same-role schema separation is test hygiene, not Raggard tenant authorization proof.

Freeze public invocations to selected 3.1.3 source:

```python
# Fresh independent config object for every case; adapter mutates config internally.
index = {
    'dims': 3,
    'embed': local_embed,
    'fields': ['text'],
    'distance_type': 'cosine',
    'ann_index_config': {'kind': kind, 'vector_type': 'vector'},
}
store = PostgresStore(connection, index=index)
store.setup()
store.put(('synthetic', 'index13'), key, {'text': text})
store.search(('synthetic', 'index13'), query='query-nearest', limit=3)
# async: construct AsyncPostgresStore inside running loop; await setup/aput/asearch.
```

Use direct owned `psycopg.Connection`/`AsyncConnection`, autocommit true and dict_row, not pools/pipelines/TTL. Constructor index is keyword-only. Async setup is `await store.setup()`, NOT `asetup`. Connection close is explicit/context-managed. Fixed local synchronous function maps only `alpha->[1,0,0]`, `beta->[0,1,0]`, `gamma->[0,0,1]`, `query-nearest->[1,0,0]`, returns fresh floats/lists, rejects other text or excess cardinality, and logs calls. The installed wrapper supports this function for both sync and async; no provider-name string, credentials, model initialization or network embedding. Equal nonnearest scores are permitted; only alpha's unique top rank is asserted. Three records, three-dimensional vectors and bounded result length remain fixed.

| Case | Exact expected classification and assertions |
| --- | --- |
| sync/flat | Setup succeeds; own store/vector tables, vector dimension 3, vector migrations [0,1]; no HNSW/IVFFlat index on that table; insert three records then top result alpha with finite cosine score near 1. |
| sync/hnsw | Setup succeeds; own vector migrations [0,1,2]; named vector index belongs to this table/schema, AM hnsw, indisvalid and indisready true, dimension 3, cosine opclass owned by extension; three rows and unique top alpha. |
| async/flat | Expected dependency finding ONLY if ValueError exactly `Invalid index_type for pgvector: flat` originates from selected aio.py setup parameter check at migration 2; retain traceback and observed state. Require own vector table exists, migrations [0,1], no migration2/ANN index, no fixture writes or embedding calls, row counts zero. Any different error/state is unexpected failure. This is not functional success. |
| async/hnsw | Same success assertions as sync/hnsw using public async calls. |

Inspect tables by exact namespace/OID, not name alone; verify no store relations leaked into ext/public/other-case schemas. For each positive case require the exact three store rows and the exact three vector rows keyed by namespace/key/field_name: alpha/text/[1,0,0], beta/text/[0,1,0], gamma/text/[0,0,1]. Observe stored vector contents through schema-qualified SQL (for example embedding::text parsed as bounded numeric data), not just row counts. Require no extra field embeddings. Assert result alpha's key, namespace and full value as well as top score. Flat means no ANN access method on store_vectors; its expected primary-key index remains permitted. Positive HNSW catalog evidence does not prove the planner used HNSW for a three-row query, ANN recall or performance. Do not force a planner claim. Retain actual query results, dimensions, index definitions, migration state and schema inventory. All four cases run independently; an expected async-flat finding must not suppress later positive controls. An unexpected fixture/provenance/security error stops acceptance and still triggers cleanup.

For async-flat, read the actual state after the exception on the still-open autocommit connection (or an independently authenticated inspection connection if necessary). The [0,1] migrations and zero-row tables above are the predicted oracle, not a claimed observation; store raw rows and table/index existence before comparing them. Do not synthesize the expected state from the exception string or source. This freezes INDEX-CONTRACT-01 (dedicated extension schema and bounded public setup scope), INDEX-CONTRACT-02 (specific migration2 error plus observed partial state), and INDEX-CONTRACT-03 (concrete public index configuration, exact vectors and ready/valid catalog proof).

Because the explicit bootstrap preinstalls the extension, these four setups exercise their existing-extension branch, NOT the adapter's CREATE EXTENSION branch. This scope is intentional and must be stated in the report. Native extension creation is covered by the separate positive control. No vendor monkeypatch or hand-added index may turn async-flat into a pass.

Observed source hashes from read-only installed files: base.py `d17a3fd90e9d74930ddc1b4ee5ce8f30c20d1d972bf446d3412009c83798abf3`; aio.py `a0362f730898e615f6101537c6be0fefc6dcea2a45883ac9717a89e5daf8e57c`; postgres/__init__.py `1c3df4c5c3dfe1b6b5296a2f5fa7b93527aea1181e52bd043b523f27847a96fe`. Namespace wheel/member verification remains mandatory, not replaced by these three observations.

## Bounds, no-provider guard and cleanup

Carry forward finite native resource bounds: AS 1 GiB, CPU 60 s, NOFILE 256, NPROC current owned tasks +64, FSIZE 256 MiB, output 64 KiB/stream. Init/start/stop supervised wall deadlines 15 s (pg_ctl wait10); case child total wall45; each connection timeout3, statement_timeout5000, lock_timeout2000, idle-in-transaction5000. Shutdown and startup-reconciliation deadlines remain bounded exactly as Namespace12. No unbounded retry loop. Server shared_buffers32MiB/work_mem4MiB/max_connections8/max_parallel_workers0, TCP disabled, private owned socket0700, JIT off. Bounds are proposed reuse, not timings measured for Index13; a deadline failure is evidence, not automatic license to widen it.

Native environment is created after proof only: combined BINDIR first in PATH, fixed LANG, LD_LIBRARY_PATH only combined `usr/lib/x86_64-linux-gnu`. No candidate loader controls reach any Python startup. Guard sticky attempts to import bootstrap modules; provider/library name configuration is absent. For the case child, add fail-closed Python audit restrictions for Python-visible AF_INET/AF_INET6 connects, DNS, unauthorized subprocesses and model/provider imports while permitting the owned Unix connection and reviewed driver discovery. Freeze exact discovery allowances from existing guard evidence, not a generic subprocess allowlist. Native libpq bypasses Python socket audit, so hard-bind its DSN to the private Unix path and state this audit limitation. No network-namespace isolation claim is made. No secrets are read or inherited through the clean environment.

Parent registers SIGINT/SIGTERM before any native startup. Use process-group supervision, exact executable/data/user/start-time startup reconciliation, and combined-root postmaster binding. Cleanup attempts continue on setup errors, identity failures, timeout and interruption; observation failure never authorizes signaling an unrelated PID. Preserve fatal status for forced kill, cleanup error, surviving process/group, PID file or socket. Record ordinary completion cleanup and both signal runs through the same verified entry. Signal observers should wait for child verification and extension-loaded readiness (bounded, explicit marker) to improve on Namespace12's earlier child-created timing; a bounded test-only rendezvous may provide deterministic signaling without changing setup semantics. If a signal only reaches early startup, report exactly that weaker observation and do not claim interruption during SQL operations.

## Acceptance, verification work and blockers

Before native execution: independently review the concrete manifest, builder/verifier, entry, fixture, source hashes and tests. This is an engineering/security prerequisite within the authorized bounded phase, not a new owner-permission gate. No new owner decision is identified by this design. Original entry/profile source pins and roots must compare unchanged after preparation. Existing namespace test bodies and the 128-case result remain historical evidence, not a new four-case result.

Required behavioral tests for future implementation: wrong/missing archive/control/SQL/library; forged manifest; combined copied-base mismatch; extra/escaping/special member; wrong combined prefix; entry flags/environment/source pin; selected import or native load before proof; wrong libpq and vector mapping (including correct version/wrong path/deleted map); wrong backend PID/start identity; ext schema/migration table fallback; weak async-flat exception matching; invalid/unready HNSW index; pre-binding startup interruption; cleanup-error/forced-kill/child-group acceptance rejection. Positive synthetic controls must prove valid inputs reach the intended sentinel without importing/launching actual candidates. Keep tests independent of implementation internals where possible. Reuse Namespace12's 18 synthetic tests unchanged as regression because helpers are imported; broaden only on a demonstrated changed boundary.

Proposed verification commands, to freeze after file names exist:

```text
/usr/bin/python3.12 -I -B -S <new index boundary tests>
/usr/bin/python3.12 -I -B -S evaluation/dependencies/postgres_controls/test_namespace.py
env -i PATH=/usr/bin:/bin LANG=C.UTF-8 /usr/bin/python3.12 -I -B -S <index entry> --run <fresh bound run> --preflight-only
env -i PATH=/usr/bin:/bin LANG=C.UTF-8 /usr/bin/python3.12 -I -B -S <index entry> --run <fresh bound run>
env -i PATH=/usr/bin:/bin LANG=C.UTF-8 /usr/bin/python3.12 -I -B -S <index observer> --signal SIGTERM <fresh bound run/evidence>
env -i PATH=/usr/bin:/bin LANG=C.UTF-8 /usr/bin/python3.12 -I -B -S <index observer> --signal SIGINT <fresh bound run/evidence>
```

These commands were not executed in this design task. Exact new files/command syntax must be committed to the reviewed task contract before invocation; placeholders do not authorize arbitrary scripts.

Report `observations_complete_with_dependency_finding` only if all three positive cases, exact async-flat finding, proof checks and cleanup pass. Keep separate `functional_index_acceptance: withheld` for the failing async-flat requirement and overall dependency acceptance withheld. Do not call four observations four functional passes. A clean process exit may mean the harness produced all expected classifications, never that the dependency works in all modes.

Remaining blockers are concrete missing engineering evidence: no implemented/reviewed combined profile and entry; no observed directory relocation or backend vector identity; no native three-positive/one-finding outcomes; no Index13 signal/cleanup evidence. The retained artifact inspection and reviewer pass remove acquisition/static-inventory uncertainty but do not remove these runtime prerequisites. Current vulnerability/license disposition remains a dependency-acceptance obligation; use the independent security review's exact advisory scope rather than assert blanket closure. High-impact production gates remain closed.

Design completion evidence: read-only inspection of namespace.py, qualify.py, interruption observer, Namespace12 report, exact installed store sources and Index13 proposal/inventory; static counts and hashes recorded above; REL_16_16 source browsing for relocation observation contract. No selected imports, native candidate execution, install/download, repository edits or test-result claims. Only this agent's design directory was written.
