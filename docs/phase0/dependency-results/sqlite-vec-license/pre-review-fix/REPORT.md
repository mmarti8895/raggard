# sqlite-vec 0.1.9 source license recovery

Task RG-P0-DEPS-LICENSES-03 recovered exact upstream license evidence for the selected wheel. The missing embedded notice remains unchanged. Redistribution, native dependency closure, and dependency adoption remain unapproved.

The retained PyPI metadata contains five wheels and no source distribution. Its homepage and description are placeholders. The upstream release README links the sqlite-vec PyPI project, and the exact upstream release manifest independently names the selected wheel and its matching SHA-256. This supplies stronger release correspondence than the package name alone. [Tagged README](https://github.com/asg017/sqlite-vec/blob/e9f598abfa0c06b328d8fe5da9c3760cce74be10/README.md), [release manifest](https://github.com/asg017/sqlite-vec/releases/download/v0.1.9/sqlite-dist-manifest.json).

The v0.1.9 tag resolves to commit e9f598abfa0c06b328d8fe5da9c3760cce74be10. The commit points to tree 4158801ed18d6b5f36b82661d391b1ce92208ccb. The source contains separate MIT and Apache license texts. Their complete retained bytes match the immutable tree's Git blob identifiers. No license choice or distribution approval is inferred. [MIT text](https://github.com/asg017/sqlite-vec/blob/e9f598abfa0c06b328d8fe5da9c3760cce74be10/LICENSE-MIT), [Apache text](https://github.com/asg017/sqlite-vec/blob/e9f598abfa0c06b328d8fe5da9c3760cce74be10/LICENSE-APACHE).

| Subject | Verified SHA-256 |
|---|---|
| Selected Python wheel | 1515727990b49e79bcaf75fdee2ffc7d461f8b66905013231251f1c8938e7786 |
| Upstream release manifest | 835069bf534e478b2b576dd41a468281746192731d9197511f30f07425a84c44 |
| Upstream Linux x86_64 loadable archive | b959baa1d8dc88861b1edb337b8587178cdcb12d60b4998f9d10b6a82052d5d7 |
| vec0.so in both the wheel and release archive | 5923730861b86c707cca5602b5f91092f9e52a46706dbc6e269fd4bb9c4498e8 |
| LICENSE-MIT at the exact source commit | 6ce72bbe12d975bd5286e5ab0a064c069693300c47bccbc57bec18485f1621ea |
| LICENSE-APACHE at the exact source commit | a38070a94d4afd9cd710e3ce67bd1de78097cfe1784c1f0109ac95d3c196bfdc |

The release manifest's wheel size and checksum match the selected PyPI wheel. The release archive passes the digest and size recorded in the primary release API. Its sole native file is byte-identical to the wheel's vec0.so. The tagged Python helper is also an exact byte suffix of the wheel initializer. The generated initializer prefix was not independently reproduced. The release workflow describes building native artifacts and publishing generated Python wheels. It was read as text and never executed. [Release](https://github.com/asg017/sqlite-vec/releases/tag/v0.1.9), [release workflow](https://github.com/asg017/sqlite-vec/blob/e9f598abfa0c06b328d8fe5da9c3760cce74be10/.github/workflows/release.yaml).

The commit API marks the commit unsigned. The release manifest records its sqlite-dist build version as TODO. This evidence does not establish a signed publisher attestation, reproducible compiler output, or full native license inventory. The wheel still contains no license file, and no wheel bytes were modified. Retain the artifact collector's missing-license result until an independently reviewed notice/distribution decision supplies a documented resolution.

## Verification and retained operations

Run `python3 -I -B -O verify_sqlite_vec_license_evidence.py` from this directory. The command exits 0 for the retained package and writes sqlite-vec-license-evidence.json. It verifies source blob hashes, exact wheel identity, release digest and size, release-manifest wheel identity, native payload equality, and tagged helper correspondence. It never imports the package or loads the extension. Its exit 0 means these byte relationships hold, not that redistribution is approved.

Primary GitHub source retrieval used the connected GitHub tool. The tool could not retrieve release-download URLs and returned 404. Exact release assets were then fetched by a bounded standard-library downloader. Sandbox DNS failed, and the approved retry succeeded. No model calls, installs, upgrades, shell execution from upstream content, or credential access occurred.

An initial verification stopped because the tree response queried by commit identifier carried that identifier rather than the commit's actual tree hash. The commit's explicit tree URL was then retrieved, and the unchanged strict tree check passed. Both the first response and failed log remain retained. Source text serialization initially added one newline. It was removed only where the resulting bytes matched the immutable Git tree blob hash. source-evidence.json records this correction.

The corrected artifact collector directory remains frozen and was not modified during this recovery. Files here are a separate evidence supplement for the lead to integrate after review.
