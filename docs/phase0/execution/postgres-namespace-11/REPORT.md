# Namespace prerequisite assessment

RG-P0-PG-NAMESPACE-11 preparation, read-only except these temporary receipts.

PASS: the retained 71-wheel selection digest and unchanged candidate lock digest match their previously bound values. All 71 referenced metadata files match their selection hashes and identities. Every selected wheel hash/version is present in that lock.

PASS: target-specific dependency traversal using pre-existing trusted host packaging 24.0 produces exactly 38 selected wheels for Linux x86_64 CPython 3.12.3. Requirements, marker decisions, extras propagation and selected-version constraint checks are recorded in assessment.json. This is authenticated metadata traversal, not a new resolver result or installed compatibility proof.

PASS: all 38 wheels already retained in /tmp/raggard-pg-namespace-04/wheels have matching original SHA-256 digests and lengths. Its selection.json equals the newly derived complete closure. No download is needed for those bytes. Inventory also records other matching filenames under /tmp, repository .local and /var/cache/apt/archives. Unreadable unrelated directories are listed in wheel-search.stderr; the search is not exhaustive of the host.

The immediate namespace04 directory contains selection.json, inputs.lock, download-receipts.json, install.log, pip-check.log, wheel-inspection.json, installed-comparison.json, script-transformation.json, wheels, venv and uv-cache. Assessment.json hashes the top-level files. A scoped repository search found no namespace04 references under docs, evaluation, eval or tasks. Therefore these are recovered temporary evidence, not a repository-owned accepted handoff. Their author/session provenance is not established by filenames or modification times.

The retained receipts report 38 verified downloads, installation of 38 packages and a compatible pip check. The installed comparison explicitly says INCOMPLETE. It reports 1,566 non-RECORD site members matching and no mismatches, but leaves jsonpointer-3.12.data/scripts/jsonpointer mapping open. A separate script-transformation receipt records only the expected interpreter shebang replacement, equal script bodies and executed=false. These historical claims were read, not rerun. The existing environment is not currently accepted. Its _virtualenv.pth contains `import _virtualenv`; supported activation must keep automatic site processing disabled.

Next work can reuse the exact wheels after normal revalidation. Review the .data script mapping, all installed code/native members, rewritten metadata/RECORD and exact extra-member policy; produce an immutable environment snapshot and reviewed namespace-specific clean entry. Preserve the current three-wheel candidate profile. Then adapt owned-socket and 160016 identity checks without changing the 128 behavioral assertions. No native library, selected Python package, server or namespace test was executed in this assessment.

Reproduce from any directory with:

    env -i PATH=/usr/bin:/bin LANG=C.UTF-8 /usr/bin/python3.12 -I -B -S /tmp/raggard-pg-namespace-11/assess.py

The script writes only its receipt files in this directory. It imports the inspected host packaging library, not packaging 26.4 from the selected wheel set. Host-tool module paths and source digests are recorded as trusted-environment observations, not independently certified package provenance. No installations, repository edits, provider calls, paid spending or acceptance-gate changes occurred.

## Fresh installed data comparison

The subsequent inspect_installed.py run compares authenticated wheels directly with the retained namespace04 environment without importing selected code. All 1,566 original installed wheel payload members are byte-identical. The one jsonpointer .data script has exactly the expected environment interpreter shebang replacement and unchanged body. It was not executed.

All 38 wheel RECORD inventories/hashes, WHEEL tags and filename tags pass. Each wheel has a compatible tag on the trusted current Linux x86_64 CPython 3.12.3 host. Requires-Python and Requires-Dist match the authenticated selection metadata; all Python constraints accept this host. The existing 38 generated installed RECORDs are internally hash/size-consistent. Generated RECORD consistency does not authorize extra files.

installed-snapshot.json includes every observed environment member's type, mode, ownership, regular-file hash and size, or literal symlink target, plus root identity and the pinned system interpreter. Counts are 246 directories, 1,566 original wheel payload files, one transformed wheel script, eight generated entrypoints, 152 generated metadata files and 19 virtualenv/bootstrap entries. No unbound members were found in this observed tree. The .lock file is world-writable mode 0666; it is recorded as a virtualenv artifact, not accepted as executable/runtime authority. Generated entrypoints are associated with wheel-declared entrypoint targets but their bodies are not accepted merely from that association. All generated/bootstrap/transformed categories remain for explicit policy review.

This fresh comparison resolves the old byte-mapping uncertainty, not environment execution acceptance. No installed module, entrypoint, bootstrap, native extension or PostgreSQL library/server ran. The next step remains review of the concrete generated-file policy, immutable snapshot and supported clean namespace entry.

Reproduce the new read-only comparison after assess.py with:

    env -i PATH=/usr/bin:/bin LANG=C.UTF-8 /usr/bin/python3.12 -I -B -S /tmp/raggard-pg-namespace-11/inspect_installed.py

## Lead integration and accepted preparation scope

The lead preserved these temporary receipts and scripts in repository evidence. Independent review re-derived all 38 dependency bindings, compared every installed payload and all 1,992 snapshot members, and found no scoped data issue. [Review](reviewer/review.md) and [verification](reviewer/verification.json) retain observed checks. The generated-file policy in [design.md](design.md) was accepted for implementation through engineering review. It grants no execution authority to bootstrap, generated entrypoint or installer metadata files. Runtime enforcement remains unverified until Namespace12 passes. The original snapshot retains its observation-time pending label; it is not rewritten retroactively.

RG-P0-PG-NAMESPACE-11 completes its bounded prerequisite/design scope. It does not complete OpenSpec 3.3 or any dependency acceptance. All 38 retained wheels are available, so no download or installation was needed. Continue with RG-P0-PG-NAMESPACE-12 separate clean entry, lifecycle tests and unchanged namespace matrix after independent code review.
