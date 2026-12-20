# Native dependency review and isolated replacements

RG-P0-DEPS-NATIVE-33, December 18, 2026. Partial task 2.4 after 1.1, 2.1, 2.3 and [Inventory-32](../postgres-inventory-32/REPORT.md). Requirements CORE-009, CORE-011, CORE-012 and HUB-024. Base bde05a8. The owner authorized isolated replacement archive preparation and verification only. No installed package, dependency lock, active WSL profile, production control or historical receipt changed. No candidate binaries were started.

## Decision

Keep 2.4 open. The current WSL host still has older libraries. The replacement archives meet the version floors in the selected notices. They have no measured runtime or ABI compatibility result. Keep Ubuntu PostgreSQL 16.15 rejected, JIT off and the optional XML module inactive. This review grants no release, distribution, waiver or dependency acceptance.

## Active profiles

- [Corrected Python inventory](python.cdx.json). Seven ZIP directory entries inflated the previous 81 notice candidates. The verified count is 74 files across 60 wheels. A regression initially observed 81 against 74 expected. Replay now pins the original document digest and verifies the corrected document differs only by excluding directories.
- [Wheel and source members](wheel-native.json). Fourteen ELF members from 12 wheels have 41 direct dependency references. The exact package URL, member name and SHA-256 bind each to the [readelf evidence](../resume-05/native/run-03/inventory.json). All six distinct sonames map to amd64 WSL candidates. The seven historical /lib32 paths cannot stand in for these amd64 inputs.
- [PostgreSQL and WSL](host/REPORT.md). All 119 PGDG ELF files and four notices matched the private copy. All 49 host objects and 38 distinct copyright files matched authenticated Ubuntu archives. The signed Ubuntu systemd record is separate from the unsupported historical Pop build. Optional LLVM 19 and XSLT candidates have archive-only evidence. The additional LLVM 17 archive supplies the historical soname, without identifying any previously installed version.
- [Python source releases](sources.json). PyPI release digests matched all 12 source archives and the replay checks PKG-INFO identities. The notice filename search returned 64 source members. Eight [publication records](publication.json) contained the wheel name and digest. Four endpoints returned 404. Signatures were not independently authenticated.
- [Rust inventories](wheel-native.json). The 234 hashed Cargo rows refer to 186 distinct exact archive identities. All archive hashes and manifest identities matched. The archives contain 344 notice candidates. The one package without a matching filename, wit-bindgen-rt 0.39.0, references a revision with [three upstream licenses](wit-notices.json). Independent review verified their hashes. The offline test binds their URLs to the embedded VCS revision.
- [Cryptography receipt](crypto/receipt.json). The seven local Rust components account for 57 files. They and six shared files matched the 51.0.1 source release and tag. The OpenSSL 4.1.1 archive digest matched the embedded record. Its 10,175-byte LICENSE.txt matches the beginning of the wheel's LICENSE.APACHE. Preserve the three wheel license texts and identify the embedded OpenSSL component separately. This establishes text correspondence only. The [upstream advisory record](https://openssl-library.org/news/vulnerabilities-4.1/) is distinct from Ubuntu's system OpenSSL.
- [Build inputs](build-inputs.json). The tagged CFFI workflow references libffi 3.4.6. PyYAML defaults to libyaml 0.2.6 with overridable inputs. Both candidate notice hashes are recorded. The xxhash and zstandard source archives contain separate upstream license files and headers declaring 0.8.4 and 1.6.0 respectively. The orjson source includes yyjson.h declaring 0.12.0 and a copyright header. Source contents do not establish linked versions or full distribution obligations.

## Isolated Ubuntu archives

[Replacement manifest](host/replacements.json). Verify the [December 18 Noble security snapshot](https://snapshot.ubuntu.com/ubuntu/20261218T000000Z/dists/noble-security/InRelease) with the Ubuntu archive keyring, require signing fingerprint F6ECB3762474EDA9D21B7022871920D1991BC93C and check the signed main/binary-amd64/Packages.xz hash and size. Of the 40 active host package records including the shared copyright provider, 18 had newer versions in that index. For historical LLVM 17 use the separate Noble main index on WSL. The receipt records both index digests.

| Binary | Installed | Staged | Published Noble floor |
|---|---|---|---|
| libc6 | 2.39-0ubuntu8.8 | 2.39-0ubuntu8.13 | [2.39-0ubuntu8.12](https://ubuntu.com/security/notices/USN-9065-1) |
| libssl3t64 | 3.0.13-0ubuntu3.15 | 3.0.13-0ubuntu3.18 | [3.0.13-0ubuntu3.18](https://ubuntu.com/security/notices/USN-9466-1) |
| libkrb5-3 | 1.20.1-6ubuntu2.8 | 1.20.1-6ubuntu2.12 | [1.20.1-6ubuntu2.12](https://ubuntu.com/security/notices/USN-9202-1) |

For each recorded URL require the index SHA-256, byte count, Package, Version and amd64 Architecture. Inspect regular objects with dpkg-deb --fsys-tarfile and readelf -dW using anonymous files. All 26 currently required library names within the replacement packages were present. Their direct requirements have static candidates. Historical LLVM adds one separate match. All 17 notice hashes matched. libgcc-s1 and libstdc++6 share the gcc-14-base notice. Independent review repeated signature and digest checks, parsed ELF sections separately and checked the three floors with dpkg --compare-versions. This set is not an installation transaction. No package manager dependency resolution, maintainer scripts, ABI or live behavior were tested.

## Published advisory reconciliation

The [historical review](advisory/REPORT.md) preserves all 33 package rows and the original batch failures. The two tracker conflicts now agree with Ubuntu's source records. Of 68 timeouts, [50 subsequent responses](advisory/refetch.json) supplied exact source rows. The [remaining 18 cross-checks](advisory/crosschecks.json) use 14 Ubuntu web rows, three mappings from [USN-9533-1](https://ubuntu.com/security/notices/USN-9533-1) and one provisional indexed libxml2 entry. The latter remains unresolved.

The [source comparison](advisory/source-comparison.json) covers all 112 previously identified pairs. For 36, dpkg --compare-versions showed the installed version below and the staged version at or above the published source boundary. Another 55 concern the historical Ubuntu PostgreSQL build or inactive XSLT. Twenty-one have no comparable fixed boundary. These include deferred, in-progress, ignored, not-affected and uncertain records. No new advisory discovery or blanket clearance is implied. Binary-level applicability still requires separate evidence.

## Replay

From the repository root on this Windows host, use the verified local copies below. Recreate missing files from the exact URLs and digests in the receipts. For each Cargo entry use https://static.crates.io/crates/NAME/NAME-VERSION.crate and the recorded SHA-256. The original Python wheels use the filenames in the corrected inventory. Source release filenames in the local directory are normalized package names followed by .tar.gz. No tool should import the candidates.

~~~powershell
$base = Join-Path $env:LOCALAPPDATA 'Raggard/qualification/native-33'
$env:RG_ARCHIVES = Join-Path $base 'rg-archive33'
$env:RG_WHEELS = Join-Path $base 'rg-inventory32'
$env:RG_NATIVE_SOURCES = Join-Path $base 'rg-native33-sources'
$env:RG_CRATES = Join-Path $base 'rg-native33-crates'
$env:COVERAGE_FILE = Join-Path $env:TEMP 'rg33.coverage'
$env:PYTHONDONTWRITEBYTECODE = '1'
$uv = @('run','--no-project','--offline','--with','packaging==26.4','--with','jsonschema==4.26.0','--with','coverage','python')
uv @uv -m coverage run --branch -m unittest evaluation.dependencies.verify_postgres_inventory evaluation.dependencies.verify_native_inventory
uv @uv -m coverage report --include='*postgres_inventory.py,*native_inventory.py' --fail-under=100
~~~

Fourteen checks passed with 335 statements and 92 branches covered, zero misses. Ruff check and format passed. Independent review verified the 14 ELF hashes and direct requirements, the source and crate archive identities, the notice counts and all three wit-bindgen license hashes. Review prompted additional PKG-INFO and VCS binding tests. The replay checks the retained archive hashes and joins. It does not repeat network retrieval, signature verification or all independent static inspections.

## Remaining work

1. Obtain authenticated historical Pop binary and notice evidence or a reviewed scope decision for those superseded inputs. A 404 and an Ubuntu replacement are insufficient.
2. Resolve source-only and deferred dispositions with vendor or build evidence. Review redistribution terms for the actual delivery model, including static and vendored components.
3. Qualify any replacement profile separately under explicit authorization. Preserve the current pins and historical restrictions. Do not install these archives as a group or promote the current machine on this evidence.
