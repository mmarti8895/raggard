## Context

This change represents the existing RG-P0-DEPS task. It introduces no runtime architecture decision. The canonical task remains in [backlog.yaml](../../../tasks/backlog.yaml), with progress in [STATUS.md](../../../tasks/STATUS.md).

Read [AGENTS.md](../../../AGENTS.md), both [core](../../../PRD.md) and [companion](../../../docs/requirements/resource-integration/PRD.md) PRDs, [architecture](../../../ARCHITECTURE.md), [development plan](../../../DEVELOPMENT_PLAN.md), [definition of done](../../../DEFINITION_OF_DONE.md), [security policy](../../../SECURITY.md), [ADRs](../../../docs/adr/README.md), [contracts](../../../docs/contracts/README.md), [RTM](../../../docs/traceability/RTM.md) and [dependencies](../../../tasks/dependencies.yaml) before execution.

The [resume-05 report](../../../docs/phase0/execution/resume-05/REPORT.md), [handoff state](../../../docs/phase0/execution/resume-05/handoff-state.json) and [reproduction guide](../../../evaluation/dependencies/RESUME-05.md) contain the last observed evidence. Historical manifests are timestamped snapshots. Later documentation edits do not invalidate unchanged source receipts, and old test results cannot be relabeled as executions of new source.

## Goals / Non-Goals

The goal is a reproducible qualification dossier for CORE-009, CORE-011, CORE-012 and HUB-024. Preserve existing successful experiments and close the remaining acceptance gaps with actual evidence.

Production implementation, platform comparisons, runtime adoption, security waivers and dependency upgrades are outside this preparation. Paid model evaluation remains disabled. No source callback, credential or token belongs in evidence. No push, merge, deployment or publication is authorized.

## Decisions

### PostgreSQL-only storage selection, December 18, 2026

The owner selected PostgreSQL instead of SQLite. [ADR 0009](../../../docs/adr/0009-postgresql-only.md) supersedes 2.3's original objective of resolving sqlite-vec distribution obligations for a selected wheel. Verify exclusion of the SQLite adapter and its dependencies from the active lock and retain independent evidence. The historical redistribution hold remains in force. Keep the required DSPy comparison separate and retain its safety gates. The historical 71-component inventory is not the current profile.

### Asynchronous index selection, December 18, 2026

For task 3.3 prefer the direct async HNSW case under [ADR 0010](../../../docs/adr/0010-async-hnsw.md). Preserve all five cases and the direct flat failure. This selection grants no performance or production approval.

### Isolated native qualification

On December 18 the owner authorized isolated preparation and verification of replacement Ubuntu archives for task 2.4. Keep the installed versions and all active qualification inputs unchanged. [Native-33](../../../docs/phase0/execution/native-33/REPORT.md) records the approved scope.

The owner subsequently authorized PostgreSQL and regression tests in a separate temporary runtime using the verified replacements. Preserve the installed packages and WSL-29 inputs. Exclude superseded Pop binaries from the active Ubuntu profile and retain their unresolved provenance in the historical record. This decision grants no installation or distribution approval.

Review the owner's intended installer as a bundle of Python wheels, PostgreSQL, pgvector and supporting libraries. Account for redistribution of each component.

### Preserve the canonical task system

Use this OpenSpec checklist as a view of RG-P0-DEPS. Keep tasks/backlog.yaml, tasks/STATUS.md and the traceability ledger authoritative. A checked OpenSpec artifact means the document exists, not that dependency acceptance passed. Replacing the approved task graph would discard its gates and evidence links.

### Reuse the approved methodology

Pstack governs implementation. Installed gstack review and test-audit skills support independent verification. Use native Codex specialists with non-overlapping ownership. Separate concurrent writers into worktrees and keep lead integration. No new orchestration service is needed.

### Verify each bounded unit

For new evaluation code, define the data and contracts, assess affected components, write failing behavioral tests, implement the smallest correction, obtain independent review, resolve findings and run relevant regressions. Record exact commands, versions, hashes, outcomes and limitations before checking a task. Documentation-only preparation needs schema, link and consistency validation rather than new application tests.

### Preserve unresolved security decisions

The [initial disposition](../../../docs/phase0/execution/resume-05/native-disposition-06/REPORT.md) was unresolved. [CVE-22](../../../docs/phase0/execution/postgres-cve-22/REPORT.md) subsequently established that the retained Ubuntu PostgreSQL 16.15 server is affected by CVE-2026-6460. Keep it rejected. A shared source package does not prove the same vulnerability affects each binary. Require authoritative disposition or reviewed fix-to-artifact provenance before closure.

DiskCache reachability and production containment remain unqualified. The [serialized-key host rejection](../../../docs/phase0/execution/resume-05/cache-keys-host-block.json) prohibits treating that unexecuted experiment as passed. Do not route the rejected work through another tool. Keep optional recursion and product caching disabled until their existing gates pass.

### Separate owner prerequisites from engineering work

OAuth authorization and catalog discovery succeeded and cleanup completed. [Billing status](../../../docs/phase0/execution/resume-05/billing-status.json) remains unverified. Obtain actual Raggard billing confirmation before any new sign-in or model prompt, as required by the saved handoff. A free local model also needs exact artifact, license, policy and hardware qualification.

The development host has 14.93 GiB RAM. Its measurements are local development results, not the approved 32 GiB reference benchmark. The gaming PC's specifications and access are unknown. Record budget-UI and encryption requirements as existing owner intake pending reviewed contracts. Do not silently revise the PRDs.

## Risks / Trade-offs

- Duplicate status can drift. Update canonical task state and OpenSpec checkboxes together after verified completion.
- Temporary evaluation environments may be gone. Verify exact inputs before reuse and retain portable evidence. Missing inputs block execution rather than justify new unapproved versions.
- Security feeds can disagree. Retain dated primary records, binary applicability and uncertainty. An empty lookup is not clearance.
- Some work requires owner or external evidence. Leave affected checkboxes pending and state the precise missing prerequisite. Continue independent authorized work only where safe.

## Migration Plan

This preparation adds OpenSpec artifacts only. It does not deploy or migrate application data. The existing task graph and historical evidence remain intact. Any future runtime or dependency baseline change needs its own evaluated decision under the existing gates.

## Open Questions

The owner subsequently authorized installing PostgreSQL locally. [ADR 0008](../../../docs/adr/0008-postgresql-local-evaluation.md) and [local installation evidence](../../../docs/phase0/execution/postgres-local-01/REPORT.md) describe a separately authenticated PGDG 16.16 evaluation candidate. This authorization permits the bounded local installation; it does not clear the older artifact, accept a production dependency or authorize bypassing the old qualifier's exact-input guards.

Exact PostgreSQL patch applicability, complete native and runtime licensing, DiskCache containment, provider billing, permitted model and embedding artifacts, common fixtures and reference hardware remain unresolved. Consult current task state before acting on this snapshot.

## Verification and recovery

Run `OPENSPEC_TELEMETRY=0 openspec validate rg-p0-deps --strict` and `python3 -I -B scripts/verify_planning.py` for document consistency. These commands do not qualify dependencies. Use the exact bounded commands in the linked evaluation guides for engineering tasks, with verified artifact prerequisites and appropriate execution permission. Preserve failed attempts and review findings.

After RG-P0-DEPS is accepted, RG-P0-PLATFORM and RG-P0-RUNTIME are separate tasks. RG-GATE-IMPLEMENT still requires owner acceptance.
