# OpenSpec rg-p0-deps apply pause

Schema spec-driven. Progress **4/17 complete**, 13 pending. No checklist item completed in this run. Task 2.2 remains blocked. The recent review/UI fixes are retained and are not credited as dependency qualification.

## New evidence

The [Ubuntu CVE record](https://ubuntu.com/security/CVE-2026-6460), updated December 9, now lists Noble postgresql-16 fixed in **16.16-0ubuntu0.24.04.1**. [USN-9533-1](https://ubuntu.com/security/notices/USN-9533-1), published December 7, corroborates that package boundary. [Upstream](https://www.postgresql.org/support/security/CVE-2026-6460/) identifies 16.16 as fixed. These are current web observations recorded in [recheck.json](recheck.json), not downloaded/signed archive evidence.

This supersedes the old tracker-status observation of Needs evaluation. It does not establish official build equivalence or fix status for the exact retained Pop mirror artifact. The [frozen investigation](../resume-05/native-disposition-06/REPORT.md) records its hash, mirror origin and unexplained changelog differences. No retained binary was rehashed or executed here. Treat the candidate as unqualified; do not claim it safe or experimentally exploited.

## Independent prerequisite review

Native dependency specialist deps_resume_check read the task, current status, ADR 0008 and frozen evidence. It agrees that task 2.2 remains pending under the current exact-artifact criterion. No edits or experiments were delegated.

The owner already authorized the local PostgreSQL installation. Preparing and independently reviewing a 16.16 qualification manifest/contract change does not require another permission request. It also does not automatically replace the pinned baseline. [ADR 0008](../../../adr/0008-postgresql-local-evaluation.md) requires reviewed changes and affected regressions before using the new candidate in the full qualifier. The old evidence and guards must remain intact.

Independent static caller inventory under [containment scope](../containment-scope-06/REPORT.md) is also permitted. It cannot complete the behavioral containment tasks. No rejected experiment was retried. This pause follows the current user/OpenSpec apply instruction to pause on blockers; it does not claim all engineering work is blocked.

## Verification and next action

Status and apply JSON report spec-driven, ready artifacts and 4/17 completion. `isComplete` refers to document preparation only. The CLI emitted telemetry DNS errors after successful commands. Further calls set OPENSPEC_TELEMETRY=0 for that process without changing configuration.

Planning, strict OpenSpec and whitespace checks are recorded alongside this report. No product test was needed or claimed for this evidence-only update. No approved requirement, architecture contract or implementation gate changed.

Recommended next bounded engineering task is preparing and reviewing the already installed PGDG16.16 qualification manifest/contract change. Alternatively, continue exact retained-artifact provenance if that old candidate must remain the baseline. Neither path implies production approval, a security waiver, spending or a push.

Pstack Prove It Works shaped the decision to keep task 2.2 unchecked. A fixed-version notice cannot stand in for evidence about a retained binary whose provenance is unresolved.
