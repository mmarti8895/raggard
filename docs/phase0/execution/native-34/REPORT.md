# Native library runtime and bundled notice review

RG-P0-DEPS-NATIVE-34 · December 18, 2026 · base 89d2343 · CORE-009, CORE-011, CORE-012 and HUB-024. Partial task 2.4 following [Native-33](../native-33/REPORT.md) and [WSL-29](../postgres-wsl-29/REPORT.md).

The owner authorized temporary testing of the staged replacements, excluded the superseded Pop builds from the current profile and selected bundled wheels, PostgreSQL, pgvector and supporting libraries for review. Retain the [unresolved historical record](../openspec-apply-01/asset-matrix/REPORT.md). No system package change, installer creation, publication, waiver or release acceptance.

## Runtime results

[Runtime receipt](runtime.json) records all 15 command outcomes, hashes of combined stdout and stderr, normalized live results and object identities. The [command list](../postgres-wsl-29/runs.json) uses the same labels. Omit prepare because the verified combined prefix already exists.

- Three preflights passed. Profile, namespace and index suites passed 23, 21 and 62 tests respectively. The first profile run failed seven fixture mode checks because umask 077 removed requested 0755 directory bits. Repeating with umask 022 for unit fixtures inside private storage passed unchanged tests. Live runs retained 077.
- PostgreSQL 16.16 and pgvector 0.8.7 reproduced all 13 driver classifications including four expected failures. All 128 namespace cases passed with matching schemas. The index classifications matched WSL-29. Sync flat, sync HNSW, async HNSW and sync bootstrap with async flat passed. Direct async flat remains a dependency finding under 3.3. All three shutdown checks and six INT/TERM observers passed.
- Each of nine live and signal runs sampled the same 41 host objects in postgres processes, including 21 replacements. A separate immediate local load check mapped all 49 inventoried host objects including all 26 replacements. The five additional replacements were libdl, libpthread, librt, libpcre2-8 and libuuid. The eighteenth package, gcc-14-base, supplies shared copyright text. Samples do not show every transient load, SQL path, wheel import or feature exercised.
- A static comparison of the 119 PGDG, 49 host and 14 wheel objects gave identical counts and exceptions before and after substitution. GNU readelf -WV and --dyn-syms -W yielded 1,025 distinct per-consumer provider/version pairs and 8,524 versioned undefined symbol references. Compare provider version definitions and visible symbol exports, normalizing @@ to @. Of 279 unmatched pairs and references combined, 190 concern LLVM and 15 XSLT. Keep JIT and pgxml disabled. The remaining 70 pthread, two dl and two rt references have matching libc exports. This comparison excludes 6,843 unversioned undefined entries and cannot establish general ABI compatibility.

## Reproduction and isolation

Use the [WSL guide](../../../../evaluation/dependencies/postgres_controls/WSL.md) and the same verified inputs. These are one-off measurements. Raw receipts reside under %LOCALAPPDATA%/Raggard/qualification/native-34. Hash runs.json from WSL-29 with LF endings. Run as raggard in Ubuntu-24.04.

1. Verify the recovery archive against Native-33, the 26 private files against the [WSL manifest](../../../../eval/manifests/postgresql-wsl.json), all host files against the [inventory](../native-33/host/inventory.json) and all 18 archives against [replacements](../native-33/host/replacements.json). Verify each regular ELF member before use.
2. Use `unshare --map-root-user --mount --fork` with only host UID 999 mapped. Require a distinct private mount namespace. Use a 2 GiB nosuid,nodev tmpfs at /tmp with mode 0700. Bind a private copy over the lab path inside this namespace only. Restore inputs with tar --no-same-owner --keep-old-files -xzpf into the private roots. No host root access is needed.
3. Bind the 26 verified files over the resolved inventory paths within this namespace using MS_BIND in one process without starting children between loader and libc changes. Recheck all 49 hashes. Run tests via `unshare --map-user=999 --map-group=989 --fork` with zero effective capabilities and WSL-29's clean environment. Run preflights, unit suites, normal runs and signals serially. Sample same-namespace postgres maps at approximately 150 ms intervals and match absolute path and inode.
4. In a fresh equivalent namespace use Python 3.12 -I -B -S and ctypes.CDLL with RTLD_NOW and RTLD_LOCAL on the 49 absolute paths. Hold handles and compare maps by path, device and inode against the hashed files. After namespace exit the 49 original host hashes, recovery archive and 26 original lab file hashes all matched.

## Bundled distribution review

[Notice manifest](notices.json) covers the evaluation inputs. The local review-only.zip holds 74 wheel notices from 60 wheels, four PGDG copyright files and 38 Ubuntu copyright files for 40 package records. libgcc-s1 and libstdc++6 reference gcc-14-base. Fourteen additional common license texts resolve literal /usr/share/common-licenses references after removing trailing punctuation. These supplemental texts came from WSL. Reconcile their versions with the release payload. Rebuild from [wheel properties](../native-33/python.cdx.json), the combined prefix and the staged or unchanged Ubuntu files. Sort paths, store uncompressed using ZIP epoch timestamps and compare every member SHA-256. Two in-memory builds matched, and the saved ZIP passed CRC and content checks.

- Preserve the [PostgreSQL](https://www.postgresql.org/about/licence/) and [pgvector](https://github.com/pgvector/pgvector/blob/v0.8.7/LICENSE) notices and disclaimers with copies. Review additional packaged third-party terms separately.
- For components under [LGPL 2.1](https://spdx.org/licenses/LGPL-2.1-only.html), review sections 4 and 6 for corresponding source, library replacement and linking requirements. A notice archive alone cannot discharge those obligations. Determine the actual license choices per shipped file and retain matching sources, patches and build materials where required.
- Check [Apache 2.0 section 4](https://www.apache.org/licenses/LICENSE-2.0) for license, attribution, modification and applicable NOTICE handling. Verify the embedded OpenSSL and Rust components separately from Ubuntu. Resolve exact linked versions and upstream notices for libffi, libyaml, xxhash, zstandard and yyjson using build evidence. The [source candidates](../native-33/build-inputs.json) alone cannot establish the shipped contents.

## Advisory and acceptance limits

Independent Codex review matched all 130 ZIP members and 104 mappings, all 15 run outputs and exit codes, control and live outcomes, the probe hashes and sampled library sets. The reviewer checked the supplemental texts against the manifest only and did not execute candidates. The offline inventory suites passed 14 tests with 100% statement and branch coverage across both inventory modules and their tests.

Cross-reference the [21 source rows without a fixed-version comparison](../native-33/advisory/source-comparison.json) with the observed package members below. These are retained vendor classifications, not findings of affected binary behavior.

| Package | Objects sampled / inventoried | Source rows |
| --- | --- | --- |
| libc6 | 4/7 | 1 ignored, 1 deferred |
| libicu74 | 3/3 | 1 deferred |
| libpam0g | 1/1 | 1 ignored |
| libssl3t64 | 2/2 | 4 not affected, 2 deferred, 1 in progress |
| libuuid1 | 0/1 | 1 ignored |
| libxml2 | 1/1 | 1 ignored, 7 deferred, 1 needs evaluation |

[Ubuntu's OpenSSL record](https://ubuntu.com/security/CVE-2026-120666) lists work in progress for Noble. The staged 3.0.13-0ubuntu3.18 has no confirmed fix for that row. The direct vendor page for CVE-2026-137073 remained unavailable during this check. Preserve the [limited evidence](../native-33/advisory/crosschecks.json). Loading a library cannot resolve advisory applicability or justify suppression.

Keep 2.4 open for upstream binary dispositions and exact build and redistribution review of the final bundle. No final installer manifest or corresponding-source delivery was verified. No application source, dependency lock or API changed.
