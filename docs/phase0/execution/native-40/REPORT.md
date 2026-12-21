# Native-40 · Archive and source correspondence

December 21, 2026 · RG-P0-DEPS 2.4 after 1.1 and 2.1 · CORE-009, CORE-011, CORE-012, HUB-024 · base 8020d3a · integrated verifier c77a0fb.

**Both zstandard differences are explained by timestamps and derived fields.** The selected CPython 3.12 Linux x86-64 archives still fail exact identity. Keep the eight exact build pairs in [Native-39](../native-39/REPORT.md) and the separate [Native-37 signature results](../native-37/REPORT.md). None of these checks installs or executes a candidate, changes a lock, qualifies a binary or authorizes redistribution.

## zstandard 0.26.0

[Offline checks](../../../../evaluation/dependencies/native40/verify_artifacts.py) bind both [Actions ZIPs](../native-39/artifacts.tsv), their selected members and the [publication pins](../native-37/publication.json) before comparison. All digests below are SHA-256.

| Item | Actions member | Publication | Compared representation |
|---|---|---|---|
| Wheel | `042c199059beec1fa2a634818dea4121f7e2be839554599191e4ba17da28996a` | `9ee8f2c780ebbb80bc8e801f27a75d47a9472a278fc2135cca7cec4656e53b34` | `960743bd95425b2c8175db4b78dc093b671edbe0b482d5688f112eca9b133641` |
| Source | `a620ca8a1e5a7d1cf593a642979ebb0cb592bf4f2123969a8a02770de37579f2` | `f8512a3ab00919f3a0352a02478b342bf33f6e71909a07e68a30a87b16c96471` | `a29c356456ca72949afb03f5dc127888819aea310c8470acb181e496f30da2a1` |

- Both 5,567,724-byte wheels pass CRC checks. All 14 entries including three directories have the same DOS date of December 4. Times are 17:49:48 in Actions and 21:41:26 in the publication, without a zone. Zeroing only the two time bytes in each local and central header accounts for all 56 differing positions. Dates, modes, order, compressed payloads, extensions and directory records otherwise match.
- The Actions source has 730,873 bytes and gzip time 1796406104. The publication has 730,858 bytes and gzip time 1796420380. Both expand to 3,717,120 bytes. Re-encoding each original TAR with raw DEFLATE level 9, a fixed gzip header except for time, CRC32 and length reproduces its entire gzip stream. Each of 114 original headers, including ten directories, round-trips exactly with Python tarfile. The only PAX attribute is `mtime`. Setting PAX and TAR mtimes to zero and regenerating the affected lengths and checksums leaves the two TAR images identical, including padding and end blocks. The rightmost source digest covers this uncompressed representation.
- A substituted digest fails. Changes to a ZIP external attribute and a TAR mode survive normalization. Keep original bytes and digests for identity. Timestamp agreement or conversion cannot identify the release producer.

## Missing build records

The [receipt](sources.json) pins 14 GitHub API responses for four repositories. [Source checks](../../../../evaluation/dependencies/native40/verify_sources.py) bind tag, revision and untruncated recursive tree, then compare Git blob identifiers at shared paths. Git SHA-1 is used only for object correspondence. GitHub reported a valid commit signature for cffi and unsigned commits for the other three. These are hosting-service observations. Only the two Rust projects below have the earlier verified [PyPI publish predicates](https://docs.pypi.org/attestations/publish/v1/) binding these publication digests to these workflow revisions.

| Tag and revision | Exact shared paths / shared paths / source files | Wheel members with identical bytes somewhere in source / regular members | Wheel generator field |
|---|---|---|---|
| [cffi v2.1.1](https://github.com/python-cffi/cffi/tree/fd33e7700f0ebafe6f30bd5053f13327221b77a2) | 205 / 213 / 222 | 28 / 31 | setuptools 83.0.0 |
| [orjson 3.13.0](https://github.com/ijl/orjson/tree/bd00937c5c46ab20eb5d7fe1cfc034b906c4578f) | 130 / 131 / 1,285 | 7 / 11 | maturin 1.15.0 |
| [ormsgpack 1.13.1](https://github.com/ormsgpack/ormsgpack/tree/696df52d0811e5d72355e48518af49092b2120b6) | 80 / 81 / 82 | 8 / 13 | maturin 1.16.0 |
| [zstandard 0.26.0](https://github.com/indygreg/python-zstandard/tree/bcb8355ec313b7c2653a9eb033572d27e33c06a3) | 97 / 97 / 104 | 7 / 11 | setuptools 84.2.1 |

All four wheel METADATA files equal their source PKG-INFO. The receipt lists wheel-only files including all five native objects. The counts of matching files include empty files and do not establish which source path a build used.

- cffi copied the contents of eight example symlink targets. Each target and link text matched the Git tree using the [cached tag](../native-33/build-inputs.json). Comparison resolved names in memory only. The nine extra files are packaging metadata. The tagged workflow's libffi 3.4.6 reference still lacks a link to the exact compiled object.
- In both Rust packages the source Cargo.toml adds only `readme = "README.md"` to the upstream manifest. Cargo.lock matches exactly. orjson's .cargo/config.toml matches tagged ci/sdist.toml. Both wheel SBOMs match the corresponding locked SHA-256 values for every listed component, 20 for orjson and 29 for ormsgpack. All 22 and 32 checksummed lock entries respectively match local crate archives.
- The orjson source ships 22 crates. All 1,130 regular crate payloads match. The comparison verified each added .cargo-checksum.json against its lock and all vendored bytes. The 14 omitted files comprise 13 .gitignore files and one .gitattributes. The two orjson crates in the lock but absent from the wheel SBOM are gimli and unwinding. The three ormsgpack entries are crunchy, portable-atomic and serde_derive 1.0.229. These differences describe the wheel component lists. A lock entry alone cannot establish binary inclusion or absence.
- zstandard adds seven packaging records. Keep the optional Rust backend outside this C and CFFI comparison. Use [Native-33](../native-33/wheel-native.json) for exact native hashes and direct library names. Neither static declarations nor archive comparisons measure runtime loading.

## Offline replay

Use Windows Python 3.12.10, zlib 1.3.1 and the private [Native-33](../native-33/REPORT.md#replay) and [Native-39](../native-39/REPORT.md#offline-replay) inputs. Run from repository root with optimization off. Keep GitHub commit data private. No checkout of upstream code is required.

~~~powershell
$py = '.venv/Scripts/python.exe'
$env:RG_QUALIFICATION = Join-Path $env:LOCALAPPDATA 'Raggard/qualification'
$env:COVERAGE_FILE=Join-Path $env:TEMP 'rg-native40.coverage'
$dir='evaluation/dependencies/native40'
& $py -B -m ruff check $dir
& $py -B -m ruff format --check $dir
& $py -B -m mypy --follow-imports=silent $dir
& $py -B -m coverage run --branch -m unittest discover -s $dir -p 'verify_*.py'
& $py -B -m coverage report --include='*verify_artifacts.py,*verify_sources.py' --fail-under=100 -m
openspec.cmd validate rg-p0-deps --strict
~~~

The initial checks rejected both archive identities, eight example paths, both Cargo manifests and omitted Git metadata. The wheel inventory comparison also detected the difference between source and wheel component sets. Final result on this host was six tests passed, 212 statements and 36 branches covered with zero misses. Ruff check, format check, mypy and strict OpenSpec validation passed. Independent Codex review supported the archive normalization, tag checks and source lock comparisons within the stated limits. Final dependency acceptance remains pending.

### Reacquiring missing inputs

The private native-40 directory holds `NAME-LABEL.json` where NAME is the [receipt](sources.json) key. Use unauthenticated HTTPS GET under `https://api.github.com/repos/REPOSITORY/git/` with these suffixes. Use a five-second connect timeout, 12 seconds overall, no redirects or retries, and a 3,000,000-byte cap. Preserve original bytes. Stop on a changed digest, including metadata changes.

| Label | Suffix |
|---|---|
| ref | `ref/tags/TAG` |
| commit | `commits/REVISION` |
| tree | `trees/REVISION?recursive=1` |
| cargo, Rust projects only | `blobs/CARGO_BLOB` |

The same directory supplements the previous crate cache with these [crates.io](https://crates.io/) archives, obtained at `https://static.crates.io/crates/NAME/NAME-VERSION.crate` under the same limits. The replay checks Cargo.lock before reading members.

| File | Bytes | SHA-256 | Manifest license |
|---|---:|---|---|
| gimli-0.34.0.crate | 335386 | `1033caf0b349c518623b5396bfb2cf0bddf44f0306d543a250e5743297aafd10` | MIT OR Apache-2.0 |
| unwinding-0.2.10.crate | 29566 | `4b134ada16dda9e435abe2a6d76a01d497bc60707357845a15f9b0ed42dc88ce` | MIT OR Apache-2.0 |
| crunchy-0.2.4.crate | 3887 | `460fbee9c2c2f33933d720630a6a0bac33ba7053db5344fac858d4b8952d77d5` | MIT |
| portable-atomic-1.13.0.crate | 195086 | `f89776e4d69bb58bc6993e99ffa1d11f228b839984854c7daeb5d37f87cbe950` | Apache-2.0 OR MIT |

## Disposition

All eight unauthenticated GitHub [organization](https://docs.github.com/en/rest/orgs/attestations) and [user](https://docs.github.com/en/rest/users/attestations) attestation lookups returned HTTP 401 using the wheel and source SHA-256 subjects. The existence of attestations remains unknown. No sign-in or retry. Keep task 2.4 open.

- **D · Supplier evidence.** Request signed build records tying the exact selected hashes to source, builder, compiler, vendored inputs and output linkage. Reuse the publication evidence independently. Keep the original archives and do not substitute the Actions zstandard builds.
- **C · Rebuild alternative.** Prefer the same API and version to avoid changing CFFI ABI, JSON or MessagePack serialization and compression behavior. Start with the two publication-signed source pins and verified crates. Pin and qualify the builder image, exact backend and Rust toolchain including target, flags, system inputs and cache policy before two independent offline builds. The wheel generator fields are leads only. For cffi and zstandard also require authenticated release source and libffi or bundled zstd provenance. No untrusted build was run here. A differing rebuild needs its own candidate digest, compatibility tests, linkage, advisory and redistribution review.
- **G · Release review.** Reconcile [supplemental notices](../native-35/REPORT.md), corresponding sources, final file list and independent review. Preserve outstanding binary decisions, historical PostgreSQL rejection, superseded Pop records and optional exclusions.
