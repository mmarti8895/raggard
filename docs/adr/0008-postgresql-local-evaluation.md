# 0008: Patched PostgreSQL candidate for local evaluation

Status: Proposed qualification baseline. The owner authorized local installation; production adoption and replacement of the existing pinned evaluation baseline are not approved by this record.

Requirements: CORE-009, CORE-011, CORE-012, HUB-024. Existing ADR 0007 and RG-GATE-IMPLEMENT remain authoritative.

The retained Ubuntu PostgreSQL 16.15 artifact has unresolved exact fix provenance for CVE-2026-6460. Repeated metadata checks have not changed that finding. The owner subsequently said, “feel free to install postgresql locally.”

For the authorized local evaluation, select official PGDG Noble amd64 PostgreSQL server, client and libpq packages at `16.16-1.pgdg24.04+1`. Keeping major version 16 limits migration scope. The official key authenticates InRelease, which authenticates both package indexes and their exact archive hashes. Extract package data into a private project-local prefix without maintainer scripts, system package registration or service changes.

Alternatives considered were the cached Ubuntu 16.15 candidate, a newer major release, and a source build. The cached candidate preserves the unresolved fix question. A newer major adds migration scope. A source build adds toolchain and build-provenance work. The authenticated PGDG 16.16 packages provide a bounded local candidate; Pop!_OS compatibility still requires observed execution.

[Installation evidence](../phase0/execution/postgres-local-01/REPORT.md) records authentication, archive checks, retained notices, exact installed files, host-library observations and private-socket smoke results. This is a direct-binary user-prefix installation, not complete Debian package management integration. JIT remains off. The present libllvm19 package, host libraries and optional extensions have not received complete dependency/advisory qualification.

The previous 16.15 evidence is immutable historical evidence. Its unresolved finding is neither waived nor cleared. Existing driver/pool qualification tools remain pinned to that baseline and must not have their guards bypassed. Adopting 16.16 for the complete qualification suite requires a reviewed manifest/contract change and affected behavioral regressions. No production requirement, security exception, reference benchmark or downstream gate is accepted here.

## December 17 security disposition

[Signed Ubuntu evidence](../phase0/execution/postgres-cve-22/REPORT.md) resolves the earlier uncertainty. The retained 16.15 server is affected by CVE-2026-6460 and rejected for live use. Preserve its historical provenance records. Only the existing PGDG 16.16 evaluation profile can start a server. Production adoption remains unapproved. Earlier status statements below describe the original decisions.

## Qualification preparation

On December 13, the owner selected preparation and independent review of the installed candidate's manifest and contract. The [separate manifest](../../eval/manifests/postgresql-pgdg16-candidate.json) and [evaluation contract](../../evaluation/dependencies/postgres_controls/PGDG16-CONTRACT.md) record that work. [Preparation evidence](../phase0/execution/postgres-candidate-02/REPORT.md) distinguishes input verification from future runtime qualification.

The proposed runner must select a pinned profile explicitly, verify independent native and wheel locations, prove exact libpq discovery, and preserve fail-closed provenance checks. The installed tree has no linker-name alias. The exact Python environment and wheels are absent. No executable guard changed and no candidate was promoted. Candidate-specific behavioral regressions and full dependency review remain required.

## Candidate profile continuation

The subsequently approved single-alias revision and trusted-interpreter work are recorded in [profile04](../phase0/execution/postgres-profile-04/REPORT.md). The alias now exists and the three-wheel environment is restored. Python-entry regressions pass, but independent review identifies native-loader exposure before verification. Candidate live execution remains blocked pending the proposed clean-loader contract correction. This does not clear the historical artifact or accept the production baseline.

## Clean-loader execution revision

The owner accepted the profile04 correction proposal. [Profile05 evidence](../phase0/execution/postgres-profile-05/REPORT.md) records the reviewed single-process verified absolute-load design, passing boundary regressions and independent review. Candidate Python startup now stays clean. The artifact manifest and versions are unchanged. Live qualification observes11 expected outcomes, then two stalled-child setup timeouts under the preserved3-second limit. Cleanup passes;signal and historical regressions remain pending. This closes the prior supported-entry loader finding within its trust assumptions, but does not accept the candidate or revise production controls.

## Verified startup work reduction

[Startup06](../phase0/execution/postgres-startup-06/REPORT.md) records invocation-local ancestor-check deduplication under the existing static-snapshot assumption. Every subsequent invocation rechecks inputs. No file-byte check, deadline or expected result changed. Independent review,37candidate tests,13oracles, all13 live classifications andSIGTERM/SIGINT cleanup pass. Broader candidate acceptance and the historical16.15 advisory remain open. [Historical source checks](../phase0/execution/postgres-history-07/REPORT.md) observeHEAD404 at allthree recordedarchiveURLs without substituting artifacts.
