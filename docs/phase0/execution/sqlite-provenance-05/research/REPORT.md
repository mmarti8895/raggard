# SQLite generated initializer provenance

Task RG-P0-DEPS-SQLITE-PROVENANCE-05. Read-only research for CORE-009, CORE-011, CORE-012 and HUB-024. No repository edits, installs, candidate execution, upstream-script execution, model calls, maintainer contact, license election or distribution approval occurred.

The 501-byte generated initializer prefix has exact correspondence with an immutable sqlite-dist source template. The historical executable used for the release and the generated component's license coverage remain unverified. This resolves the source-correspondence question, not the complete provenance or licensing gate.

Pstack investigation was used. Throughput checkpoint is n/a, read-only investigation. The Prove It Works principle changed verification from visual similarity to exact wheel hashes, Git blob identities and an offline literal-byte comparison. The investigation stopped after locating the template, its license candidates and the missing historical executable identity.

## Exact artifact and comparison

The retained wheel is `sqlite_vec-0.1.9-py3-none-manylinux_2_17_x86_64.manylinux2014_x86_64.manylinux1_x86_64.whl`. Its SHA-256 is `1515727990b49e79bcaf75fdee2ffc7d461f8b66905013231251f1c8938e7786`, and its size is 163388 bytes. Both match the selected PyPI metadata and exact retained sqlite-dist release manifest. The wheel was hash-verified before its members were read.

The wheel's WHEEL member reports `Generator: sqlite-dist 0.0.1-alpha.22`. That is a version declaration in the artifact, not proof of the executable's hash. The separate release manifest still records `sqlite_dist_version` as `TODO`.

The template is `templates::base_init_py` in [sqlite-dist src/targets/pip.rs at commit 1eed44c38fadf03dd16d9c6e30ec3fafb149a5fc](https://github.com/asg017/sqlite-dist/blob/1eed44c38fadf03dd16d9c6e30ec3fafb149a5fc/src/targets/pip.rs). The source file is 14726 bytes with SHA-256 `51bf8fdee95a0f8821aa26c811162c750c069aa7062f7bf87a4c99917633e463` and Git blob `e1527733907a26a0fc64169249c0cd545c0790a1`.

Reading the Rust raw string as data and replacing `{version}` with `0.1.9`, `{package_name}` with `sqlite-vec` and `{entrypoint}` with `vec0` produces exactly 501 bytes. Its SHA-256 is `122a300eab14fae3606dd3376bd269d67e554ab06d7e89cf215067216f8a3d0c`, identical to the wheel prefix. Concatenating the retained 1404-byte `bindings/python/extra_init.py` reproduces the complete 1905-byte wheel initializer. The generator's `write_base_packages` function performs this template-plus-helper composition. No generated Python or Rust source was executed.

## Release-to-generator chain

1. The retained release workflow at sqlite-vec commit `e9f598abfa0c06b328d8fe5da9c3760cce74be10` invokes setup action `asg017/setup-sqlite-dist@fadb0183a6ec70c3f1942de7d232b087ff2bacd1`, then `sqlite-dist build --set-version`.
2. The pinned [action.yml](https://github.com/asg017/setup-sqlite-dist/blob/fadb0183a6ec70c3f1942de7d232b087ff2bacd1/action.yml) executes `dist/index.js`. Both that full compiled bundle and `src/main.ts` were retained and Git-blob verified. The bundle reads the pinned `version.json`, sorts entries by descending creation date and selects its first entry. The selected tag is `0.0.1-alpha.22`; the equal-date `v0.0.1-alpha.22` entry follows it.
3. The action constructs `https://github.com/asg017/sqlite-dist/releases/download/0.0.1-alpha.22/sqlite-dist-x86_64-unknown-linux-gnu.tar.xz` for Linux x86_64. The inspected download path does not bind that asset to an expected checksum.
4. The observed tag and release metadata both associate `0.0.1-alpha.22` with commit `1eed44c38fadf03dd16d9c6e30ec3fafb149a5fc`. Its commit metadata identifies tree `8d5f808c3c30bf84def6aaf13428db302ae99fd3`. The complete tree and exact files are retained. `Cargo.toml` also declares version `0.0.1-alpha.22`.
5. The observed release is marked `immutable: false`. Current asset ID 378378038 has size 931492 and advertised digest `sha256:94ebfee5cab7ee22ed993e1e92e3b13124da6c713093c3479d33ff864957f654`. No generator binary was downloaded or executed. Current release metadata, even with that digest and matching template bytes, does not establish the bytes downloaded by the historical sqlite-vec build. No signed publisher attestation, historical download receipt or reproducible-build verification was obtained.

## License evidence and its scope

The exact [sqlite-vec sqlite-dist.toml](https://github.com/asg017/sqlite-vec/blob/e9f598abfa0c06b328d8fe5da9c3760cce74be10/sqlite-dist.toml) declares `license = "MIT OR Apache"`. This 504-byte file was verified against blob `ab1c08a36692836190d5093f8d32dbb632f11b1f` in the retained exact source tree. Combined with the same source revision's retained MIT text and Apache License Version 2.0 text, this is explicit package-level alternative-license intent. Earlier conclusions based only on comma-separated wheel metadata should be updated to include it. No license election is made here. The declaration does not independently prove permissions for every generated, native or vendored component in the wheel.

The immutable generator candidate's complete tree has no path containing LICENSE, NOTICE or COPYING. Its `Cargo.toml` has no `license` or `license-file` field. Its README and inspected `pip.rs` contain no generator-source license grant or explicit generated-output exception. These are bounded observations about the inspected revision and files, not a claim that no relevant grant exists elsewhere.

The generator's `dist_info_metadata` function hardcodes the wheel's `License: MIT License, Apache License, Version 2.0` declaration. It is not derived from the sqlite-vec package license in this function. This explains the metadata bytes but does not independently grant a license to the template or establish output coverage.

The pinned setup action has an MIT LICENSE with `Copyright GitHub`. That evidence applies to the separate setup-action repository. It does not establish the license of sqlite-dist's template or its generated Python output. The setup action's license must not be substituted for the generator's missing scope evidence.

Keep generator-source licensing, generated-output licensing and sqlite-vec package-level intent separate. Do not adopt a new runtime dependency, elect a license, approve distribution or close OpenSpec 2.3 from this result. The next licensing decision needs a reviewed scope determination for the generated component alongside the existing native and recipient-delivery work.

## Receipts and verification

All outputs are under `/tmp/raggard-sqlite-provenance-05/research`. Each of the 15 source GETs has a `.response` file and a `.receipt.json` with requested URL, fetch time, UTF-8 byte count and SHA-256. The connector exposes returned UTF-8 source text, not raw HTTP wire bytes or response headers. Source-file bytes were independently checked against Git blob IDs and sizes, so no wire-byte claim is made. No mutable-current-template match was used as release build proof.

`verify_correspondence.py` is investigator-authored standard-library verification. It reads archives, JSON and source text. It never imports candidate modules or runs upstream code. `comparison.json` records nine passing Git-blob/size checks, exact wheel identity, the 501-byte template match and the full initializer match. It reconstructs all setup and generator Git subtrees and root tree hashes from the returned entries, binds root hashes to immutable commit metadata, and checks the observed tag and release against the generator commit. This handles the connector's tree response `sha` field echoing the requested commit reference. It does not treat that echoed reference as a tree-object hash.

Every acceptance guard uses an explicit exception, so optimized Python preserves it. Both `python3 -I -B verify_correspondence.py` and `python3 -I -B -O verify_correspondence.py` exited 0. A copied source fixture changed `from os import path` to `from os import math` inside the template. Its optimized verifier exited 1 with the expected evidence-check error. No upstream code ran in this negative case. Exact absolute commands, exit codes and source mutation hashes are in `verification-runs.json`. The stdout and stderr logs are retained. `negative-source-case/` contains only copied evidence and the altered fixture, clearly separated from original responses. `MANIFEST.sha256` hashes the final local artifacts recursively.

The source comparison is VERIFIED. Historical generator executable identity and generated-output license coverage are NOT VERIFIED. Final repository integration and independent review belong to the lead agent.
