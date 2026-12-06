# RG-P0-DEPS-NATIVE-05 evidence

Status: bounded offline evidence collected, pending independent review. RG-P0-DEPS remains incomplete. Requirements CORE-009, CORE-011, CORE-012 and HUB-024 retain their existing acceptance status.

The final collector exits **2**, explicitly reporting `observed_with_unresolved_findings`. Its frozen result is `run-03/inventory.json`, SHA-256 `a6c424ac86994f37b6cd9d3adbe50009b0d881f7d711d34fcf0bc59b47963205`. Collector SHA-256 is `7fa91f7f86226527c8bfffcbfb896622ad1e30d1fbbfb656680d2b9fd290ba86`. No dependency, distribution, legal or production approval follows.

## Actual observations

- All 74 archive identities were bound to retained byte hashes: three native `.deb` archives and 71 wheels. The pinned input-manifest hashes prevent omitted artifacts from silently reducing the collection profile. No package version changed.
- Readelf inspected 134 ELF members without loading them: 118 from the native archives and 16 from wheels. Relevant extracted native-root bytes matched the archive members. The collector records direct dependencies and raw readelf output, without redoing the prior wheel WHEEL/RECORD review.
- The report contains 119 notice records: 86 wheel texts, three native archive copyright files, and 30 host package copyright texts. It preserves composite license expressions and two DSPy embedded-component provenance declarations. These remain unreviewed obligations and declarations.
- The report hashes 43 permitted-root host library candidates and records ownership across 30 package identities. Architecture flags, multiple candidates and package diversions remain visible. Loader-cache candidates do not prove runtime linkage or precedence.
- The retained libpq library symlink was checked against its archive target and byte hash within the native root. Three documentation links were reported without following them.
- The final run captured 231 commands. All 459 retained stdout/stderr streams matched their recorded hashes in `self-check.json`. The three temporary decompressed tar streams are explicitly marked unretained and are reproducible from the retained archives.

## Behavioral verification

The final 24-case test suite passed under Python `-I -B -O`, exit 0. Tests cover verified bytes; corruption; linked and oversized inputs; safe, traversal and absolute member paths; escaping archive links; oversized members; actual synthetic `.deb` inspection; extracted-member corruption before readelf; direct and absent dynamic dependencies; malformed readelf output; ambiguous and missing candidates; blank notices; composite expressions; absent declared notices; notice digest mismatch; diversion parsing; and CLI rejection of an omitted input profile before tool execution.

The synthetic native fixture copies `/usr/bin/true` only as inert ELF bytes. It is never executed. The fixture digest is recorded in `self-check.json`.

The initial six-case reader suite had three assertion failures: linked input, oversized input and traversal path were accepted. The preserved initial reader and tests reproduce those failures. The first real collection then stopped on a dpkg diversion record, after inspecting all 134 ELF members. A regression using that exact output failed against the preserved parser and passed after separating diversion evidence from package ownership. `run-01/` retains that incomplete result. `pre-fix/run-01-inventory.py` was reconstructed from the unchanged logic and verified byte-for-byte against the source digest recorded by that failed run. `run-02/` is the completed intermediate collection before adding the explicit missing-loader finding. The final result is `run-03/`.

`verification-evidence.json` contains exact commands, environments, exits, output locations and hashes for the failing controls, reproductions, passing suite and final collection. The reproduction command is in `evaluation/dependencies/native_notices/README.md`; it requires a fresh evidence directory.

## Findings and limits

Thirteen unresolved records remain. SQLite-vec still has no embedded wheel notices. Seven `/lib32` loader-cache candidates lie outside the explicitly permitted host roots and were not read. PostgreSQL's `usr/lib/postgresql/16/lib/llvmjit.so` needs `libLLVM-17.so.1`, for which the inspected loader cache supplied no candidate. The collector does not establish whether a measured PostgreSQL execution uses that JIT module.

The remaining records preserve static/vendored source and build uncertainty, host transitive and runtime linkage uncertainty, license/distribution acceptance, and excluded advisory/SBOM/model/image/Deno/Pyodide/WASM work. There are 218 direct dependency observations: 181 have multiple unranked candidates, 36 have one candidate and one has none. Architecture compatibility is not resolved by the candidate count.

The historical sqlite-vec source-license supplement is unchanged. Source recovery does not repair embedded notices. No library is described as dependency-free merely because readelf reports no dynamic dependencies. No vulnerability scan, complete native closure, full SBOM, legal decision, model call, package install, service start or production change occurred.

## Method and handoff

The chosen synthesis uses one standalone domain command, with no shared runner or plugin framework. Model the Domain kept artifact identities, native members, notice records and unresolved findings distinct. Test Behavior, Not Implementation led to literal byte/record assertions, real CLI rejection, actual dpkg/readelf inspection of inert fixtures, and retained failing controls. Throughput checkpoint: one owner, retained inputs, one command and a focused behavioral suite.

All changes are confined to `evaluation/dependencies/native_notices/` and this evidence directory in the isolated worktree. The lead owns integration. Next action is independent review of the collector and selected real/negative controls. Subsequent qualification should address the explicit unresolved records; this unit does not reopen completed wheel acquisition or source-license recovery.
