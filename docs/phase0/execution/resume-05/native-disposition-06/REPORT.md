# RG-P0-DEPS-NATIVE-DISPOSITION-06

**Evidence collection: PASS. Exact-artifact fix disposition: UNRESOLVED. Adoption/security qualification: BLOCKED.** No evidence collected here supports claiming the retained server archive contains the CVE-2026-6460 fix. This is not a claim of demonstrated exploitation or a definitive unpatched-binary verdict.

Requirements: CORE-009/011/012 and HUB-024. Scope and acceptance are in `CONTRACT.md`. This unit changes only its own temporary evidence directory. The prior advisory unit remains frozen; repository source and installed packages were not changed. Retrieved archives and patches were read as inert data. No candidate, SQL payload, build rule, patch application, installation, service or provider was executed.

## Exact retained identities

All three retained amd64 archives report version `16.15-0ubuntu0.24.04.1`, source `postgresql-16`. Their bytes were rehashed locally before reading any archive members.

| Binary | Verified archive SHA-256 |
|---|---|
| postgresql-16 | `d60ae76fb862cd4cca7bfdcdcdcc271c5e1d75f6b7915305ce2d962735a4b666` |
| postgresql-client-16 | `4796f72e1a7270ad8c17b1ecb025cd453f692b42c10aaf89f6b476da61761eac` |
| libpq5 | `3f96dd36bcd7841172c1ead4965da20a193bb9ccf9a93a3f5a3ac7f56369dbb1` |

`retained-inspection.json` anchors the prior artifact ledger, candidate metadata and reviewed native inventory, plus each control/changelog member and decompressor input/output hash. The archives were originally retained from the Pop Ubuntu mirror. Their version strings and metadata do not independently prove official Ubuntu build provenance.

The server changelog is a symlink to the client changelog; the client changelog is a symlink to libpq5's changelog. Neither link was followed on the host filesystem. The actual text was read from the independently hash-verified libpq5 archive. The server-specific advisory is not automatically applicable to libpq/client functionality merely because these binaries share a source package.

## Primary evidence collected

Five static public GETs were performed, all HTTP 200, at 2026-12-05 05:51–05:52 UTC. Exact request start times, response headers, URLs, bytes and hashes are in `retrievals.jsonl`. No host inventory was transmitted.

| Primary record | Observation | SHA-256 of retained response |
|---|---|---|
| [Ubuntu CVE-2026-6460](https://ubuntu.com/security/CVE-2026-6460) | Noble `postgresql-16`: **Needs evaluation**; page last updated 2026-11-18. Ubuntu priority Medium, separate CVSS score 8.8 High. | `d54a6ebeb2dbfa407add36f3044ceb91a38c4d939090cc49ca26388706a1620a` |
| [PostgreSQL advisory](https://www.postgresql.org/support/security/CVE-2026-6460/) | Core server issue; upstream 16 branch fixed in **16.16**, published 2026-11-12. This does not establish distribution backport status. | `e4de1f38f738e110a2844fe9dc2ed2c9efc7c04b8e2d1ecd9be6dd8b3937e358` |
| [Ubuntu exact-version source publication](https://launchpad.net/ubuntu/+source/postgresql-16/16.15-0ubuntu0.24.04.1) | Publication page for the exact source version; retains source archive and build links. No verified fix-to-retained-binary statement was established. | `78246c253bd8497a301db257be58ad64a113d85a99c916a87c4f8e610a726197` |
| [Ubuntu source descriptor](https://archive.ubuntu.com/ubuntu/pool/main/p/postgresql-16/postgresql-16_16.15-0ubuntu0.24.04.1.dsc) | Exact source version, checksums of original source and Debian packaging; HTTP Last-Modified 2026-08-20. Signature text retained but not cryptographically verified. | `b0efc56f3d6530672eef604e4b0fc4637892b563d319e571d70de5e49d254ffd` |
| [Ubuntu Debian packaging archive](https://archive.ubuntu.com/ubuntu/pool/main/p/postgresql-16/postgresql-16_16.15-0ubuntu0.24.04.1.debian.tar.xz) | **43,720 bytes**, matches the descriptor's exact size and SHA-256. Fourteen listed patches retained, alongside changelog, rules and source format as text. | `8a7e856540a2722259d1c43948e8d810fba8ce9bfe161fb686b537adce9be652` |

The packaging changelog's current entry is `noble-security`, dated 2026-08-13. No selected packaging text mentions `CVE-2026-6460`, `type confusion` or `16.16`; the literal search and all selected texts are retained in `packaging-inspection.json`. Absence of these strings is **not semantic proof that a fix is absent**. None of the collected records supplies a reviewed backport or an exact patch-to-binary provenance chain.

The source changelog and retained libpq5 changelog are not byte-identical: 45,711 versus 36,427 bytes. The retained file omits older history; its current entry also lacks three backslashes present in the source text. `changelog-first-entry.diff` records precisely those differences. Their cause was not established. Neither tampering nor trustworthy byte equivalence is inferred from them.

`prior-OVAL-record.json` preserves the one relevant selected definition from the frozen Canonical feed (compressed feed SHA-256 `05989918204ee19d8d2805c56078003f668ea172386b1716e901238089da908d`). It has no fixed-version predicate. This remains consistent with unresolved distribution disposition; no full OVAL evaluation was performed.

## Reproduction and observed results

```sh
sha256sum -c MANIFEST.sha256
python3 inspect_retained.py
python3 inspect_packaging.py
```

The scripts require the three original retained archives at the explicit paths in `retained-inspection.json`, plus the prior repository metadata and frozen advisory extraction. All outputs are written under this unit's directory. Actual argv, script hashes, exit codes, stdout/stderr hashes and replay checks are in `completion-commands.json`.

Final observed results: 3/3 retained archive hashes verified; six control/changelog records; six successful bounded invocations of the installed `zstd` decompressor; one prior OVAL record; packaging size/hash matches its source descriptor; all 14 listed patch files present; zero named-fix search hits; changelog byte equivalence **false**. A second offline run reproduced the three derived JSON evidence files byte for byte. Exploratory failures are recorded in `inspection-attempts.json`; they were unsupported zstd handling and deliberate refusal to treat archive symlinks as ordinary files, not package execution failures.

No 33 MB upstream source tree or replacement binary was downloaded. The investigation stops at the bounded provenance limit instead of interpreting version age, missing strings or matching version labels as patch proof.

## Concrete stopping gate

**Do not accept an assertion that this retained server archive fixes CVE-2026-6460.** The blocker is missing authoritative exact-artifact fix evidence: Ubuntu's current status is unresolved, the packaging records identify no relevant backport, and signed source/build-to-binary provenance has not been verified. Independent security/adoption review remains required; CORE/HUB qualification is not closed.

The next authorized action is lead/independent review of this frozen evidence. To change the disposition, require either an authoritative Ubuntu exact-version release/backport determination, or a reviewed relevant fix patch with verified source and build provenance tying it to the retained binary hash. A future public tracker/notice update can trigger a bounded metadata recheck. If the owner chooses a different baseline, its artifact and dependency closure require separate qualification; this unit neither selects nor installs one. No repeated unchanged metadata polling, large-source download, or exploitation proof is necessary to preserve the blocker.
