# Recovery correction and historical test entry — proposed, not implemented

## Data-only extractor correction

Reverify all three archive lengths and original hashes before decoding. Build one combined inventory before writing extracted members. Permit the archive root directory entry; reject absolute member paths, member `..` segments, unsupported types, hardlinks and set-id modes. Reject conflicting duplicate members across archives.

A symlink target must be relative. Resolve it from its member's parent against the combined link inventory and actual staging state. Reject escapes and cycles; allow internal `..` and legitimate dangling targets. Preserve literal link bindings. Reject writes through symlink ancestors. Use a new exclusively created owned staging directory and `tarfile`'s `filter="data"` as an additional containment check, not the entire policy.

Verify all 1,579 expected non-directory members by type, exact regular-file content and literal symlink target. Create the approved alias exclusively, then verify the 1,580-member resulting tree. Archive permission/ownership normalization by the filter must not be described as complete metadata identity. Do not follow dangling documentation links to read their targets.

Preserve the existing partial restoration under a fresh sibling name, then promote verified staging without replacing an existing destination. Record both paths. On promotion failure retain both trees and stop; never merge or overwrite. The trusted-host and no-concurrent-same-user-mutation assumptions remain explicit.

Required negative tests: absolute and parent-traversal members; absolute and escaping symlink targets; indirect escapes through intermediate links; writes through symlink ancestors; cycles; hardlinks/FIFOs/devices/set-id members; conflicting duplicate files/links/types; existing staging/promotion destinations; altered or truncated archives. Positive controls: both actual documentation links, a dangling internal link and the libpq link chain.

## Separate evaluation-only historical launcher

Keep the existing runner, historical verifier, pins and six provenance test methods unchanged. Check their frozen source hashes before importing them in each executable mode; later hash recording alone is insufficient. Record input inventories before and after tests and use disposable copies for mutation cases. Start the pinned host interpreter with `-I -B -S` and a clean environment. Authenticate the existing reviewed three-wheel Python snapshot through the current candidate verifier without activating the candidate native profile. Append only the verified site-packages directory, with no site or `.pth` processing. Reverify historical native archives, member inventory, approved alias and original wheel inputs before native activation.

Run the five negative provenance cases in fresh processes before driver import or native-library loading. Install an audit guard with sticky violations that fail the whole run even if a test catches the exception. Check loaded modules and native mappings as well as audit events; cached imports need not emit an import event. Preload necessary trusted standard-library support before guarding. Reject dependency imports and non-null native library loads in the negative phase.

Only after those cases pass, launch a fresh positive process and reverify both input gates. Load the exact historical libpq by absolute path with default local visibility and retain its handle. Use Python psycopg implementation; scope the historical library search path only to reviewed discovery and restore it immediately. Verify the expected mapping, version 160015 and observed SONAME-handle reuse. Run the unchanged positive initdb-sentinel test. This executes historical libpq library code; it must never be described as execution-free, even though initdb is intercepted.

Independently deny PostgreSQL executable launch, including wrapper routes. Check executable and full argv; allow only exact reviewed host-tool templates required for verification/discovery. Deny unexpected shell, env, timeout, prlimit, system/exec/spawn routes. Test guards with inert markers, never real native executables. Explicitly test that caught violations remain fatal, relative and symlink executable aliases are rejected, malformed audit arguments fail closed, and altered host-tool templates are rejected. Preserve separate Python and historical-native provenance; do not forge a candidate profile or claim restoration of the former 71-package environment. Record exact test IDs, hashes, guard outcomes and before/after process/socket inventories.

Audit guards are defense in depth, not an OS sandbox. Host interpreter, loader, standard library and verification tools remain trusted; concurrent same-user mutation is outside the existing contract. This design does not authorize historical server execution or establish CVE clearance. Implementation requires behavioral tests and fresh independent review on resume.
