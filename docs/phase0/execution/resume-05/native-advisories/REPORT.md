# RG-P0-DEPS-NATIVE-ADVISORIES-05

**Evidence collection: PASS. Findings: ISSUES. Dependency qualification: BLOCKED, not accepted.**

Requirements: CORE-009, CORE-011, CORE-012, HUB-024. Depends on the integrated native inventory and independent replay from resume-05. This unit performs read-only advisory qualification of three retained Debian archives and the observed direct-library host candidates. It changes no repository source, installed package, service, or security gate. No candidate binary, import, exploit, or provider call was executed.

## Frozen scope and evidence

The two input inventories agree on all 30 host binary/architecture identities; live `dpkg-query` agrees with that metadata. These represent 43 library candidate paths, not observed runtime linkage. The host is Pop!_OS 24.04 with Ubuntu codename `noble`. The explicit Pop systemd build remains unsupported by the Ubuntu mapping. Other Ubuntu version identities are compared conditionally; a version string is not proof of official binary provenance or a supported Ubuntu host.

| Input | SHA-256 |
|---|---|
| `docs/phase0/execution/resume-05/native/run-03/inventory.json` | `a6c424ac86994f37b6cd9d3adbe50009b0d881f7d711d34fcf0bc59b47963205` |
| `docs/phase0/execution/resume-05/dependency-review/native-replay-01/inventory.json` | `2331ccaaa1ded900adac9e6d706cb2004070cf1d21a34dbc3102ca3e71e7c3e4` |

All three retained amd64 archives use source `postgresql-16`, version **`16.15-0ubuntu0.24.04.1`**. The source identity comes from retained Debian control fields, including the same-name source default for `postgresql-16`.

| Archive binary | SHA-256 |
|---|---|
| `libpq5` | `3f96dd36bcd7841172c1ead4965da20a193bb9ccf9a93a3f5a3ac7f56369dbb1` |
| `postgresql-16` | `d60ae76fb862cd4cca7bfdcdcdcc271c5e1d75f6b7915305ce2d962735a4b666` |
| `postgresql-client-16` | `4796f72e1a7270ad8c17b1ecb025cd453f692b42c10aaf89f6b476da61761eac` |

`inventory-scope.json` retains each host library hash and exact source/binary versions. `identity-anchors.json` retains Debian control fields and the 30 existing host copyright record hashes; these are provenance anchors, not license approval. Previous native/wheel notice and vendored component findings are not superseded.

## Advisory method and limits

The exact [Canonical Noble CVE OVAL feed](https://security-metadata.canonical.com/oval/com.ubuntu.noble.cve.oval.xml.bz2) was retrieved by static GET at **2026-12-05T05:35:06Z**. Its generator timestamp is **2026-12-03T17:25:26**; HTTP Last-Modified is 2026-12-03T17:31:23Z. The compressed file is 13,095,455 bytes with SHA-256 **`05989918204ee19d8d2805c56078003f668ea172386b1716e901238089da908d`**. Decompression reconstructs 308,359,039 bytes with SHA-256 `614dd4f13014649af93e31204468cce2c1abac964d0a0611f434fce1287dd899` under a 512 MiB expansion bound.

Extraction retained 288 selected predicate records from 287 definitions and 69 selected tests. The source-package constant variables enumerate several binaries; this can over-approximate actual affected functionality. Full criteria XML, test/object/state IDs and package lists remain in `selected-predicates.json`.

This is **package predicate matching, not a full OVAL execution**: no whole-definition truth, OS applicability, architecture constraints, runtime reachability, recursive dependency closure, or scanning of installed files is asserted. The [Ubuntu OVAL documentation](https://documentation.ubuntu.com/security/security-updates/oval/) distinguishes CVE vulnerability information from USN patch information. Full Debian versions, including epoch and revision, are compared locally with `dpkg --compare-versions`, consistent with the retained [OVAL Debian EVR schema](https://github.com/OVALProject/Language/blob/master/schemas/oval-common-schema.xsd). Upstream version ordering alone cannot establish distribution backport status; see [Ubuntu's distribution-specific SBOM/VEX guidance](https://documentation.ubuntu.com/security/security-features/vex-sbom/).

The 33 package rows expand to **663 binary/CVE predicate rows: 59 below a fixed boundary, 393 satisfying a fixed boundary, 211 with no fixed-version predicate**. Deduplicated across binary architectures, 30 CVEs have a below-boundary match. These are not 30 confirmed runtime vulnerabilities. The 82 distinct no-fixed CVEs remain unresolved, not automatically vulnerable or safe. Zero matches and satisfied thresholds are not security clearance.

## Exact source summary

Counts below are distinct CVE/disposition pairs within each source group; the machine table also lists every binary and architecture. B = below fixed; F = fixed boundary satisfied; U = no fixed predicate. Counts across source groups must not be added as globally distinct CVEs.

| Source | Exact observed source version | B / F / U | Disposition |
|---|---|---:|---|
| gcc-14 | `14.2.0-4ubuntu2~24.04.1` | 0 / 0 / 0 | No selected binary predicate in snapshot |
| glibc | `2.39-0ubuntu8.9` | 6 / 28 / 7 | Notice names `libc6`; runtime/architecture limits below |
| icu | `74.2-1ubuntu3.1` | 1 / 0 / 1 | Notice targets `genrb`, not selected `libicu74` |
| krb5 | `1.20.1-6ubuntu2.10` | 18 / 11 / 0 | Source candidate; selected GSSAPI library not named by notice |
| libselinux | `3.5-2ubuntu2.1` | 0 / 0 / 0 | No selected binary predicate in snapshot |
| libxml2 | `2.9.14+dfsg-1.3ubuntu3.10` | 0 / 25 / 9 | Unresolved predicates remain |
| libxslt | `1.1.39-0exp1ubuntu0.24.04.3` | 0 / 3 / 3 | Unresolved predicates remain |
| libzstd | `1.5.5+dfsg2-2build1.1` | 0 / 0 / 1 | Unresolved predicate remains |
| lz4 | `1.9.4-1build1.1` | 0 / 0 / 0 | No selected binary predicate in snapshot |
| openldap | `2.6.10+dfsg-0ubuntu0.24.04.1` | 0 / 0 / 0 | No selected binary predicate in snapshot |
| openssl | `3.0.13-0ubuntu3.17` | 4 / 43 / 7 | Notice names selected `libssl3t64`; runtime unproven |
| pam | `1.5.3-5ubuntu5.7` | 0 / 3 / 1 | Unresolved predicate remains |
| postgresql-16 | `16.15-0ubuntu0.24.04.1` | 0 / 54 / 52 | Retained archives; patch applicability unresolved |
| readline | `8.2-4build1` | 0 / 0 / 0 | No selected binary predicate in snapshot |
| systemd | `255.4-1ubuntu8.15pop0~1778766128~24.04~85b5073` | Not compared | Unsupported Pop build mapping |
| util-linux | `2.39.3-9ubuntu6.6` | 1 / 7 / 1 | Notice targets mount functionality, not selected `libuuid1` |
| zlib | `1:1.3.dfsg-3.1ubuntu2.3` | 0 / 2 / 0 | Satisfies selected boundaries only |

## Primary-source cross-checks

Every linked page is retained as raw HTML with URL, retrieval time and hash in `retrievals.jsonl`; `advisory-summary.json` contains dispositions and all 30 below-boundary CVE IDs. Public cross-checks were retrieved 2026-12-05 05:39–05:42 UTC.

| Source / selected binary | Fixed boundary in feed | Notice and bounded interpretation |
|---|---|---|
| glibc / `libc6` | `2.39-0ubuntu8.12` | [USN-9065-1](https://ubuntu.com/security/notices/USN-9065-1), 2026-11-12, names libc6. Of six matched CVEs, CVE-2026-97399 concerns Power8-optimized code, unlike the observed amd64/i386 architectures. Other feature reachability remains unproven. |
| openssl / `libssl3t64` | `3.0.13-0ubuntu3.18` | [USN-9466-1](https://ubuntu.com/security/notices/USN-9466-1), 2026-12-03, names libssl3t64. Four Noble predicates match; actual linkage and affected TLS/CMS feature paths were not exercised. |
| krb5 / `libgssapi-krb5-2` | `1.20.1-6ubuntu2.12` | [USN-9202-1](https://ubuntu.com/security/notices/USN-9202-1), 2026-11-25, lists KDC/admin/PKINIT and other Kerberos libraries, including libkrb5-3 and GSS-RPC. It does not name the selected GSSAPI binary. All 18 matches remain source-level candidates. |
| icu / `libicu74` | `74.2-1ubuntu3.2` | [USN-9210-1](https://ubuntu.com/security/notices/USN-9210-1), 2026-12-01, concerns genrb and names icu-devtools. This does not establish applicability to the selected library. |
| util-linux / `libuuid1` | `2.39.3-9ubuntu6.7` | [USN-9444-1](https://ubuntu.com/security/notices/USN-9444-1), 2026-12-02, concerns libmount/mount helpers and names util-linux. This does not establish applicability to libuuid1. |

Two source discrepancies remain explicit: the [CVE-2026-84786 page](https://ubuntu.com/security/CVE-2026-84786), last updated November 25, reports Noble needing evaluation, while the December 3 OpenSSL notice and feed identify a fixed boundary. The [CVE-2026-76642 page](https://ubuntu.com/security/CVE-2026-76642), last updated December 2, reports Noble vulnerable, while the notice/feed provide a fixed boundary. The raw [CVE-2025-5222 page](https://ubuntu.com/security/CVE-2025-5222) obtained here agrees with ICU's fixed version; an earlier browser search rendering did not, and is not used as the frozen status.

For the retained server archive, [CVE-2026-6460](https://ubuntu.com/security/CVE-2026-6460) remains a concrete unresolved gate. Ubuntu lists Noble `postgresql-16` as needing evaluation and describes upstream releases before 16.16 as affected. The retained version is 16.15. Ubuntu priority is Medium; the separate CVSS score is 8.8 High. Neither the feed nor this unit establishes whether the exact Ubuntu archive has an equivalent backport. The server functionality must not be imputed to libpq/client solely from their shared source identity.

## Verification and reproduction

Acceptance for this evidence unit: anchored identities, retained primary snapshot and timestamps, exact-version comparisons, source/binary distinctions, positive/negative controls, and explicit unresolved scope. These passed. Independent review is still required.

From this evidence directory, with the compressed feed and frozen derived JSON present:

```sh
python3 version_controls.py
python3 replay.py
python3 summarize.py
sha256sum -c MANIFEST.sha256
```

`replay.py` verifies the compressed hash, reconstructs the expanded XML if absent under the size bound, verifies its literal size/hash, reruns extraction and 60 distinct `dpkg` comparisons, and checks all three derived outputs against their pre-run hashes. Actual result: exit 0, **3/3 identical outputs**. `version_controls.py`: exit 0, **8/8 controls passed**. Literal controls include older/equal/newer OpenSSL revisions (expected comparison exits 0/1/1), numeric revision ordering, epoch significance, omitted epoch zero, tilde ordering and an exact PostgreSQL boundary. These verify version semantics, not vulnerability status. Actual command logs, exits and hashes are in `completion-commands.json`, `replay-result.json`, `version-comparisons.json`, and `version-controls.json`.

Retain the exact compressed feed, relevant selected records and public HTML. **Exclude `raw/noble.cve.oval.xml` from durable integration**: it is a reproducible 308 MB intermediate. `MANIFEST.sha256` lists the intended durable files and excludes the expanded XML and Python caches. No package-manager refresh was run; local `apt-cache policy` is an observation of the existing cache only.

## Remaining gate

The qualification gate remains blocked by unresolved artifact applicability, source discrepancies, unsupported derivative builds, missing optional LLVM version identity, and unqueried transitive/static/vendor/model/image assets. Missing `libLLVM-17.so.1` is a loader-cache observation, not evidence that a particular vulnerable LLVM package is installed. This unit did not revisit all 71 wheel advisories or establish a complete SBOM, source availability, legal compatibility, or security acceptance.

**Next bounded engineering gate: RG-P0-DEPS-NATIVE-DISPOSITION-06 — resolve CVE-2026-6460 for the exact retained PostgreSQL server archive.** Inputs are the three archive hashes above, retained Debian control fields, the CVE page and OVAL definition. Acceptance requires an authoritative distribution disposition or an independently reviewed exact-source/patch-to-binary provenance chain explaining whether this archive contains the fix. Keep the result unresolved if that evidence is unavailable. No upgrade, replacement baseline or risk acceptance follows automatically. The owner decides dependency acceptance and deployment baseline after engineering evidence and independent review; existing CORE/HUB gates remain open.

Automatic approval review rejected the proposed retry of a third-party OSV inventory POST because it would export exact host package/version metadata. The preceding sandbox attempt failed DNS before connecting; no inventory upload occurred. The work continued with approved static Canonical GETs and local comparisons. `osv-query-rejection.json` and the failed retrieval record preserve this history; the final retrieval helper is GET-only.
