# Phase 0 execution register

[ADR 0014](../../adr/0014-phase-zero-tracks.md) records the boundary. Each change has a spec-driven checklist under openspec/changes. Verify a component with its tests, independent review and strict OpenSpec validation before recording completion.

| Change | Task | Requirements | Proof |
|---|---|---|---|
| rg-p0-tracks | RG-DEV-TRACKS | CORE-031, HUB-027 | Planning graph and negative checks |
| rg-p0-foundation | RG-P0-FOUNDATION local | CORE-001, CORE-002, CORE-004, CORE-023, CORE-028, CORE-029, HUB-001, HUB-002, HUB-003, HUB-025 | Private typed input and evidence tests, no promotion |
| rg-p0-mixed-retrieval | RG-DEV-LOCAL 1.4 | FR-04, FR-08, FR-09 | Agent catalog ranking and CLI parity under separate grants |
| rg-p0-local | RG-DEV-LOCAL | FR-01 through FR-04, FR-08, FR-09, CW-06 through CW-08, CORE-017 | Local ranking, live review, private PostgreSQL and integrated journey |
| rg-p0-platform | RG-EVAL-PLATFORM | CORE-010, FR-15, GOV-02 | Matched raw measurements and gate decisions |
| rg-p0-runtime | RG-EVAL-RUNTIME | FR-10, FR-11, WF-01 through WF-03 | Paired approval, accounting and recovery |

## Component evidence

| Boundary | Verified behavior | Limits |
|---|---|---|
| [Retrieval and UI](../../../openspec/changes/archive/2026-12-20-rg-p0-local/ranking.md) · bcce8c5 | 242 Nexus tests and nine actual local journeys across three widths and three modes, checked citations, budget, follow-up, refresh and withdrawal | Session index only. Eleven [screenshots](../../../openspec/changes/archive/2026-12-20-rg-p0-local/evidence) |
| [Private storage](../local-storage/README.md) · 5424743 | PostgreSQL 16.16, pgvector 0.8.7, seven live groups, 26 SQL statements exercised, restore and rollback, both servers reaped | Disposable lab roles and synthetic records |
| [Local query](../../../openspec/changes/rg-p0-foundation/query.md) and [handoff](../../../openspec/changes/rg-p0-foundation/evidence.md) · e99766e, 43f1334 | 13 tests, 100% lines and branches, strict typed and scoped inputs, repeated evidence checks | Private subset, no endpoint |
| [Matched retrieval](../platform-results/README.md) · cb174b2 | 216 observations, 168 verified citations, no unauthorized result on the fixed input | Preliminary component. No platform score |
| [Workflow](../runtime-results/REPORT.md) · ca386fd | Two isolated real engine tests, 217 statements and 34 branches covered, three reads and seven receipts per engine | No durable or provider claims |

The [mixed-source parity run](../../../openspec/changes/archive/2026-12-20-rg-p0-local/parity.md) at 6ae43d2 passed 46 transport cases, including removal from independently configured grants. That run used a direct Node invocation. The subsequent [dedicated CLI and retrieval run](../../../openspec/changes/archive/2026-12-20-rg-p0-mixed-retrieval/verification.md) at 39ebdb9 passed 65 interface cases with separate agent grants. The 244-test Node suite passed with full coverage and the 24 Nexus Python tests passed. [Real Potion vectors in PostgreSQL](../local-storage/README.md#compare-pgvector-and-the-local-workspace) at 52cf82c matched all 12 cases and nine returned excerpts after applying the workspace similarity cutoff. The additional SQL operation brings total coverage to 27 top-level SQL statements. At 7beb6f9 the [private Python handoff](../../../openspec/changes/rg-p0-foundation/evidence.md#two-source-handoff) replayed the 168 citations, with 16 combined contract tests and 100% coverage. Those initial checks used independent stores.

The [schema check](../../../openspec/changes/rg-p0-foundation/export.md) at ce24a0f detects changes to either private contract artifact. The [component checks](../../../openspec/changes/rg-p0-foundation/export.md#repeatable-component-tests) at f5c38bd also detect request field changes and exercise both schemas against the private runtime. The 23 contract tests and four component tests passed with 100% statement and branch coverage. The [v1 qualification](../../../openspec/changes/rg-p0-foundation/qualification.md) at 48fc8ad adds 47 candidate operations, frozen build checks and a locally exercised CI workflow. The exact lock and CI on a submitted revision await review under foundation 1.3.

The [integrated local journey](../../../openspec/changes/archive/2026-12-20-rg-p0-local/journey.md) connects the private database to the browser and four agent clients. The lab covers synthetic records and separate reader grants only. Normal browser sessions continue to keep indexes in memory. Preserve the original production graph.

## Qualification boundary

[December 21 security evidence](security-checkpoint.md) and the [15 remaining prerequisites](qualification-followup.md) extend the baseline below. All production edges remain unchanged.

[ADR 0015](../../adr/0015-phase-zero-qualification.md) adds nine verified local checks. [Foundation](../../../openspec/changes/rg-p0-foundation/qualification.md) reached 5/6. [RG-P0-DEPS](../../../openspec/changes/rg-p0-deps/tasks.md) reached 13/23 including preparation. Keep the original ten pending dependency tasks open.

Independent Codex reviews checked the build, issuer and interfaces, the [Compose candidate](distribution/REPORT.md), [VM plan](distribution/worker.md), [layer evidence](layers/REPORT.md), [recovery](recovery/REPORT.md), [draft corpus](labels/README.md) and [protocol](labels/protocol.md). Fixes included invalid map keys, node pin requirements, cancellation replay, separate pipe directions, staging footprint and deleted evaluation IDs. Additional byte and count assertions cover the retained layer snapshots.

- 2.4 and 2.5 require exact build records including vendored inputs, final installer payload and source delivery, reviewed notices and vendor dispositions, and selected image and runtime identities. See [Native-37](native-37/REPORT.md) and [Assets-49B](assets-49b/REPORT.md). Compose supplies three pinned candidates with matching layer bytes. Image execution, full contents and distribution clearance remain pending.
- 3.1 and 3.2 retain the [recorded refusal and containment requirements](containment-scope-06/REPORT.md). No serialized-key retry, optional product cache, recursive execution or unrestricted worker. A PostgreSQL storage lab is insufficient to establish worker isolation.
- 3.4 and 4.2 need selected ingress, issuer lifecycle, importing parents, broader versioned mappings and recovery of multiple concurrent writes. One synthetic versioned recovery and local token verification passed. Do not infer authentication from a lab role or durable transfer from an in-memory interrupt.
- 5.1 and 5.2 retain the zero-dollar limit, prior billing hold on provider evaluation and reference hardware criteria. Offline workspace tests used the separately approved local assets. The 12 synthetic development cases cannot replace the frozen common corpus or human judgments. See the [alternative development protocol](local-protocol.md).
- 6.1 and 6.2 require complete independent review and reconciliation of those inputs. Keep all release and production statuses unchanged. No adoption, release, publication or archive.

## Verification

Run from the repository root with Python UTF-8 mode on Windows. `python -B -m unittest scripts.test_tracks scripts.test_sandbox` failed four graph tests before the local edges existed. Two further tests showed that direct release dependency edits and phase changes needed explicit rejection. Independent Codex review identified a way for both mirrors to skip foundation or leave parts of the chain outside acceptance. Two additional failing tests reproduced it. The checker now requires foundation ancestry and acceptance coverage for each local component. All 13 tests passed after the fix. Strict OpenSpec validation passed 24/24. `python -I -B scripts/sandbox.py` verified 178 requirements, 64 tasks, both graphs, preserved PRDs, exact RTM and nine negative cases in the read-only sandbox. The local graph has 26 entries. It ends before full acceptance and release.

`uvx --offline coverage run --branch -m unittest scripts.test_tracks scripts.test_sandbox` followed by `uvx --offline coverage report -m` showed no missing changed lines or branches. The complete pre-existing planning checker is at 62% in this targeted run. Ruff lint and mypy 1.18.2 passed on the checker and new tests. Ruff formatting was checked on the new function and test file.

First review separated early component tests from final candidate qualification. Second review retained production dependencies and kept authorization and technical prerequisites on each local path. Compare independent local work in separate worktrees. Serialize shared graph and traceability edits through the lead.
