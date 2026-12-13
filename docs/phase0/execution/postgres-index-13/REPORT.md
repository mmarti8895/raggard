# PostgreSQL index preparation assessment

Scope: read-only data/source inspection and primary-source browsing. Only scratch evidence under `/tmp/raggard-pg-index-13` was written. This specialist imported no selected code, ran no native extension, downloaded/installed no package, and changed no repository file or existing profile. The lead subsequently acquired the exact archive as data, as recorded below.

## Reviewed existing facts, freshly checked as data

PASS: nine retained PostgreSQL-local-01 metadata/review inputs still match their historical manifest SHA256 values. The main Packages.gz SHA256 is `12f8ee58b208bbb23028ae2fa27ab3cfdd6d943bdd9efa3dc155f6c01db780e8`; the retained InRelease lists that digest and size 1632023. InRelease SHA256 is `05bc96df8a2a6b0e4d990f07c30b4afda714e745382565a835c182cdb866a92f`. Retained authentication.json SHA256 is `f50390b67fe7dac343d1c2c6aca8d824c53d8738446f021651f281673184784e`; it records successful verification with fingerprint `B97B0AFCAA1A47F044F244A07FCC7D46ACCC4CF8`. The independent-review receipt records PASS for both signed indexes. This pass freshly checks content correspondence and reuses reviewed signature evidence; this specialist performed no fresh GPG verification. The lead subsequently reported a successful fresh gpgv check of the retained keyring/InRelease and the same official fingerprint; its execution receipt is lead-owned. The release date is December 5, 2026; this is retained provenance, not a current advisory/freshness assertion.

PASS: that index supplies this exact candidate:

- Package `postgresql-16-pgvector`, version `0.8.7-2.pgdg24.04+1`, architecture `amd64`, source package `pgvector`.
- Size 269092; SHA256 `8db618ce0d3505fbe81edcbcb6518be0e113bb9ce4f569f934b0101bcba4bfc2`.
- Exact archive URL: <https://apt.postgresql.org/pub/repos/apt/pool/main/p/pgvector/postgresql-16-pgvector_0.8.7-2.pgdg24.04+1_amd64.deb>.
- Declares `postgresql-16 (>> 16.16), libc6 (>= 2.38)` and `Breaks: postgresql-16-jit-llvm (<< 19)`.

The retained server selection is `16.16-1.pgdg24.04+1` and provides `postgresql-16-jit-llvm (= 19)`. Read-only host package metadata records amd64 libc6 `2.39-0ubuntu8.12`. Interpretation: these versions meet the stated metadata constraints under Debian version ordering. This was not an installed dependency-resolver test, native-linkage inspection, or runtime compatibility observation. The existing extracted installation deliberately omits full Debian management integration and optional-extension acceptance; JIT remains off. No complete advisory or dependency qualification follows from these metadata matches.

PASS: installed `langgraph/store/postgres/base.py` and `aio.py` exactly match their bytes in retained `langgraph_checkpoint_postgres-3.1.3-py3-none-any.whl`. The wheel itself matches the version, size and SHA256 in Namespace11 closure.json. Exact hashes are in evidence.json. Static source correspondence:

1. `base.py` VECTOR_MIGRATIONS creates the vector extension and vector table; its ANN migration is conditional on index type not being flat (around lines 94–147).
2. Synchronous setup evaluates that migration condition (around 1154); asynchronous setup does not (around 257).
3. Both setup implementations only accept hnsw/ivfflat in index_type interpolation. Thus static analysis predicts async-flat reaches ValueError while sync-flat skips the ANN migration. This aligns with retained issue10015 research; it is not runtime reproduction, and does not establish every reported issue detail.

## Current primary-source observations

On December 13, 2026, the [PGDG pool directory](https://apt.postgresql.org/pub/repos/apt/pool/main/p/pgvector/) listed the exact candidate filename, size 269092 and November 25 timestamp. It also listed the corresponding .dsc and amd64.buildinfo text metadata. These are availability observations; the web observation itself did not fetch or authenticate archive bytes; subsequent lead acquisition is recorded below. Attempts to open those text metadata through the browsing tool did not provide usable evidence. No exact signed upstream tag object or source-to-binary reproducibility proof was established.

The tagged [v0.8.7 README](https://raw.githubusercontent.com/pgvector/pgvector/v0.8.7/README.md) declares PostgreSQL 13+ support. Tagged [vector.control](https://raw.githubusercontent.com/pgvector/pgvector/v0.8.7/vector.control) declares extension version 0.8.7 and `$libdir/vector`. Tagged [LICENSE](https://raw.githubusercontent.com/pgvector/pgvector/v0.8.7/LICENSE) has PostgreSQL-license terms. These observations support candidate selection only; they do not authenticate the PGDG payload, its installed notices, relocation, or exact PostgreSQL16.16 compatibility. SQL extension relocatability is not proof of arbitrary filesystem-prefix relocation.

## Remaining prerequisite / blocker status

PASS for exact archive acquisition: the initial bounded inventory found no extension archive, vector.control or vector.so, subject to 15 permission errors and no symlink traversal. That observation preceded acquisition and remains in evidence.json. The lead then downloaded the exact candidate as inert data and recorded archive-verification.json. This specialist independently rehashed the now-present archive: length 269092 and SHA256 `8db618ce0d3505fbe81edcbcb6518be0e113bb9ce4f569f934b0101bcba4bfc2` match the authenticated index. See acquisition-followup.json. This proves archive correspondence, not safe content or runtime compatibility.

BLOCKED for native index execution pending uncompleted engineering prerequisites: inspect full control/data inventory, retain notices, evaluate ELF dependency declarations and prefix implications, and obtain independent review of the new exact profile and synthetic contract. New package advisory disposition must be recorded before acceptance. Original profiles must remain unchanged. No additional owner product decision or version substitution was identified for this preparation. Production adoption, broader advisory disposition and RG-GATE-IMPLEMENT remain unchanged.

See proposed-contract.md for the smallest proposed index fixture. Assumptions still requiring evidence: actual package content, native loader closure, exact extension-path lookup in the isolated prefix, actual async-flat runtime outcome, and complete current vulnerability disposition. None is reported as passed.

Reproduce retained-data checks with `/usr/bin/python3.12 -I -B -S /tmp/raggard-pg-index-13/assess.py`. This executes only the scratch stdlib assessor, never the selected dependencies. evidence.json records all input hashes and exact archive metadata; specialist-manifest.json binds this specialist scratch handoff; lead-owned acquisition artifacts are separately identified.

## Lead integration and independent artifact review

The exact archive is acquired and independently rehashed. Fresh lead and reviewer gpgv checks pass with the expected PGDG fingerprint. Data-only inspection enumerates 91 payload members (70 files, 21 directories) and 3 control members (control, md5sums, directory). No maintainer scripts, links, special files or set-id members were found. [Inventory](archive-inventory.json) and [independent audit](reviewer/artifact-audit.json) retain exact member hashes and the full package copyright notice. No package was installed or loaded.

Static readelf observes an ELF64 amd64 shared object, only libc.so.6 as direct DT_NEEDED, GLIBC symbol requirements through 2.38 and no RPATH/RUNPATH. This is not a runtime loader-closure proof. [Readelf](readelf.json) retains the actual output. [Advisory observations](reviewer/advisory-observations.json) record scoped upstream version dispositions; full native/advisory acceptance remains withheld.

[Independent review](reviewer/review.json) permits bounded implementation after freezing extension schema/search_path, the exact async-flat migration 2 error/state and HNSW ready/valid catalog predicates. Native execution remains pending an exact combined-prefix profile and reviewed runner. An architect is resolving those concrete contract details; no owner product decision is inferred. Existing profiles and sources remain unchanged.

The [final entry design](design/ENTRY-DESIGN.md) resolves all three contract findings and the circular source-pin requirement. [Independent design recheck](reviewer/design-recheck.json) passes for bounded implementation. The directly invoked reviewed launcher is an explicit trust root; downstream hash checks and detached audit receipts have separate roles. Index13 completes preparation only. Index14 owns implementation, concrete source review and subsequent qualified execution.
