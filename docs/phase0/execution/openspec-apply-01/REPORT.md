# RG-P0-DEPS OpenSpec application

The `rg-p0-deps` change uses the `spec-driven` schema. This run pauses at the unresolved exact PostgreSQL security disposition. RG-P0-DEPS remains blocked. Platform/runtime qualification cannot start, and RG-GATE-IMPLEMENT remains closed. The completed checklist items are bounded evidence work, not product acceptance.

Progress is **3/17**. Tasks 1.1, 2.1 and 5.3 completed this session; 14 remain.

## Observed work

- Task 1.1 passed independent recovery review. The architecture snapshot and 15 prerequisite hashes match. The historical handoff has 2729 of 2731 matching entries; the two differences are explained later additions to the decision log and STATUS. All 336 integrated source/evidence hashes match. [Recovery review](recovery-review.json) preserves the baseline-commit explanation.
- Task 2.1 passed [independent matrix review](asset-matrix-review.json). The [frozen coverage matrix](asset-matrix/REPORT.md) maps 74 archives, 30 historical host package rows, two vendored declarations, five unknown asset families and 11 follow-up gaps. Independent checks verified 21 source hashes, 181 source pointers and the preserved 71-component/132-edge Python SBOM. No dependency is cleared by this inventory.
- Task 5.3 passed independent review. The [owner intake](owner-intake.md) maps admin spending controls and stored/transmitted-data encryption to eight existing requirement IDs. Nine local links resolve. Contract and approval work remains explicit; no control was implemented or approved.
- Task 2.2 remains unchecked. The [primary-source check](postgres-disposition-check.json) observes Ubuntu Noble PostgreSQL 16 as “Needs evaluation” for CVE-2026-6460. Upstream 16.16 is a fix boundary, but does not establish the exact Ubuntu artifact's backport status. No authoritative fix disposition or reviewed fix-to-binary chain was established for `16.15-0ubuntu0.24.04.1`.

## Execution limits and resume point

All 74 selected disposable payloads and four evaluation environment paths are absent. Historical test receipts remain evidence of the prior runs; this run did not execute those candidate tests again. Restore exact inputs and verify their recorded hashes before dependent experiments. Restoration alone does not resolve the PostgreSQL security disposition. A different candidate requires a separately reviewed baseline change; none was selected here.

The apply instruction says to pause on a blocker. This handoff does not claim every independent engineering task is finished. The remaining checklist retains native/vendored/runtime/model/image qualification, licensing, containment, compatibility, governance, reference-host and acceptance work.

Paid evaluation remains capped at $0. Actual Raggard billing confirmation is required before a new sign-in or model prompt. The previous OAuth attempt is stopped and revoked; no login, credential access or provider call occurred in this run. Current-host measurements remain local development evidence. No reference benchmark or new architectural decision is claimed.

## Verification and ownership

Pstack remains the engineering methodology. Native Codex specialists performed bounded mapping and independent read-only review. The lead owns all repository integration. Gstack review guidance was used for independent verification; this was not full product QA or a performance benchmark.

Prove It Works guided direct checks of preserved bytes and inputs. Unchanged historical test suites were not rerun or reported as new passes. No application code, dependency version, approved requirement, security contract or production acceptance state changed. No push, merge, deployment or publication occurred.

The [task state](task.json), [canonical status](../../../../tasks/STATUS.md), [OpenSpec checklist](../../../../openspec/changes/rg-p0-deps/tasks.md) and append-only [decision trail](../../decisions.tsv) are the recovery entry points. Task 6.2 remains pending because whole-task acceptance is incomplete, even though this partial run is persisted.

Final [consistency checks](final-checks.json) exited 0: strict OpenSpec validation, OpenSpec apply progress (3/17), planning verification (170 requirements, 42 tasks, preserved PRDs and exact RTM), and `git diff --check`. These checks do not execute product tests or empirical acceptance gates.
