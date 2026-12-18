# sqlite-vec 0.1.9 • Installable software review

**Hold redistribution of this wheel.** RG-P0-DEPS-SQLITE-INSTALLABLE-25 on 2026-12-18 advances OpenSpec 2.3 after 1.1 and 2.1. The owner selected installable software. The [architecture decision](../architecture-approval.json) reserves distribution decisions. No license was elected, wheel changed, installer produced or package published.

The lead owns this evidence, two LF checkout rules and the tracking entries for CORE-009, CORE-011, CORE-012 and HUB-024. This unit checks the exact wheel, investigates native attributions, tests proposed notice access and obtains independent technical license review. It cannot grant legal clearance.

## Artifact and source findings

The [PyPI wheel](../sqlite-notice-04/selected-wheel.json) is the Linux x86_64 build, 163,388 bytes, SHA-256 `1515727990b49e79bcaf75fdee2ffc7d461f8b66905013231251f1c8938e7786`. A fresh download matched all six [member names, sizes and hashes](../sqlite-notice-04/archive-inspection.json). No license or NOTICE file is embedded. Its PyPI integrity endpoint returned HTTP 404 on this check. This supplies no attestation and cannot establish historical build identity.

The [source configuration](../sqlite-provenance-05/research/vec_config.response) declares MIT OR Apache. The [earlier comparison](../sqlite-provenance-05/REPORT.md) reproduces the 501-byte generator prefix plus 1,404-byte helper. Preserve this as source correspondence. No generated-output grant or historical generator binary was verified here.

The [source receipt](sources.json) binds the Makefile, release workflow, C source and header template to the retained [Git tree](../../dependency-results/sqlite-vec-license/source-tree.json). The Linux job invokes the loadable build. The rule at Makefile lines 88–95 compiles sqlite-vec.c with vendor headers. Static inspection of the wheel's vec0.so found libc.so.6 as its sole DT_NEEDED entry. That entry says nothing about statically included material or actual host resolution.

| Source reference in sqlite-vec.c | Exact native finding | Proposed handling |
| --- | --- | --- |
| Line 500, [Faiss](https://github.com/facebookresearch/faiss/blob/77e2e79cd0a680adc343b9840dd865da724c579e/faiss/utils/hamming_distance/common.h#L34) | hamdist_table at file offset 125696 matches the 256 upstream population counts | Include [Faiss MIT](LICENSE-FAISS-MIT) conservatively. Equality of a mathematical table cannot decide copyrightability, substantiality or inclusion of a full library. |
| Line 578, [SQLite](https://github.com/sqlite/sqlite/blob/a509a90958ddb234d1785ed7801880ccb18b497e/src/json.c#L153) | vecJsonIsSpaceX at 125440 matches 256 bytes, set only at 9, 10, 13 and 32 | The cited file disclaims copyright. Retain its provenance. |
| Lines 163–169 and 522–538 | hnswlib reference under NEON and ngtcp2 fallback for non-Clang MSVC ARM | No inclusion established for this x86_64 Linux artifact. Reassess for source or cross-platform delivery. |

Symbol __popcountdi2 and the GCC 11.4.0 comment warrant build and runtime support review. They cannot identify all compiler inputs. Native closure still requires the actual build and bundled component inventory, including headers and compiler support, with corresponding rights and notices. Carry that evidence into 2.4.

## Independent disposition and remaining decisions

A native Codex dependency evaluator independently verified the wheel, six members, source binding, both table matches and original notices. The reviewer confirmed one occurrence of each table, recommended the separate Faiss text and advised holding redistribution. This technical review does not replace a rights holder's grant.

1. Obtain authoritative coverage of generated output and bundled native material. Preserve build provenance separately. No choice between the project licenses can resolve missing third-party permissions.
2. Submit the complete contents and packaging decision for owner and independent license review. Under [MIT](https://opensource.org/license/mit), retain applicable copyright and permission notices. Under [Apache 2.0 section 4](https://www.apache.org/licenses/LICENSE-2.0#redistribution), supply the license, identify modified files, preserve applicable derivative source notices and carry applicable NOTICE attributions. The [original proposal](../sqlite-notice-04/PROPOSAL.md) describes the conditional obligations. The project attribution is not an upstream NOTICE.
3. Verify an actual approved installer digest, installed file inventory, modifications and offline recipient access as specified in the [delivery checklist](../sqlite-installable-07/REPORT.md). No such installer was available. Review the final attribution wording and renew checksums before shipment. Until then 2.3 stays unchecked.

## Reproduction and results

Use the [source URLs and digests](sources.json) and selected wheel above. Check SHA-256 and sizes before inspection. For each tagged file also compare Git blob SHA-1 over the Git blob header and raw bytes. Use an isolated temporary copy of the tracked sqlite-vec-license directory with LF Git bytes, placing the original wheel under sibling artifacts/wheels at its recorded filename. On Ubuntu 24.04 WSL2 as the unprivileged raggard user, the following verifier returned source_license_evidence_recovered_distribution_unreviewed and all 12 tests passed.

```sh
python3 -I -B -O verify_sqlite_vec_license_evidence.py
python3 -I -B -O test_sqlite_vec_license_evidence.py
```

For the extracted vec0.so, `readelf -d vec0.so`, `readelf -Ws vec0.so`, `readelf -SW vec0.so` and `readelf -p .comment vec0.so` inspected data only. Section 16 has matching address and offset 0x1a000. Parse the cited and tagged decimal array initializers into unsigned bytes, then compare with the 256 bytes at each symbol offset. All three copies matched for each table. Mutating the first byte broke both comparisons. SHA-256 values were `df7b43d5d94331aa558573f3c2532efb13d889f35db49fd0330b91e1618ebdb8` for Faiss and `da8d46c579fe4c9e0814b201df7ffd34fdc728de8f8f3f77b8dae92a35319297` for SQLite.

From this directory on Linux, use Bash to reproduce the offline staging check in a fresh temporary directory.

```bash
stage=$(mktemp -d) || exit 1
cp ../sqlite-notice-04/proposed-notices/{ATTRIBUTION.md,LICENSE-APACHE,LICENSE-MIT} LICENSE-FAISS-MIT "$stage/" || exit 1
(cd "$stage" && sha256sum --check --strict -) < SHA256SUMS
```

All four files passed against [SHA256SUMS](SHA256SUMS). In isolated copies, removing each file in turn and appending one byte to each in turn produced eight expected failures. Restoring the originals passed. This verifies the proposed files independently of the repository working directory. It does not verify installer delivery. No wheel code ran.
