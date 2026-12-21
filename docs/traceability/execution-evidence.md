# Execution evidence by requirement

## Private qualification follow-up

The [verification matrix](../phase0/VERIFICATION_MATRIX.md) binds CORE-009, CORE-011, CORE-012 and HUB-024 to RG-P0-DEPS 2.4 (archive correspondence), 2.5 (schema image and build-time omission), 3.1 (static exclusion), 3.4 (MCP authorization before output) and 4.2 (two-read PostgreSQL recovery). The installed-wheel runs extend RG-P0-FOUNDATION 1.3 under the [existing requirements](../phase0/execution/parallel-tracks.md). See [open gates by task](../phase0/PRODUCTION_READINESS.md) and [security findings](../phase0/SECURITY_REMEDIATION.md). No requirement, dependency edge, acceptance state or downstream authorization changed.

[Parallel Phase 0 register](../phase0/execution/parallel-tracks.md) maps local component checks to their original requirements. Production acceptance stays with the original owners. See also the [FR-04, FR-08 and FR-09 mixed-file proof](../../openspec/changes/archive/2026-12-20-rg-p0-mixed-retrieval/verification.md).

## December 21 security checks

The [security checkpoint](../phase0/execution/security-checkpoint.md) extends CORE-009, CORE-011, CORE-012 and HUB-024 with exact native build comparisons (2.4), offline image remediation and staging controls (2.5), signed MCP session checks (3.4) and offline checkpoint rollback (4.2). The [foundation evidence](../../openspec/changes/rg-p0-foundation/qualification.md#local-token-and-budget-boundaries) covers 1.3 under the existing foundation mapping. The approved graph and acceptance owners are unchanged.

## December 20 follow-up

The [qualification checkpoint](../phase0/execution/qualification-followup.md) maps each active checkbox to its remaining evidence. CORE-009, CORE-011, CORE-012 and HUB-024 have additional [native](../phase0/execution/native-38/REPORT.md), [image](../phase0/execution/image-inventory/REPORT.md), [tokenizer](../phase0/execution/assets-49a/signatures.md), [MCP](../phase0/execution/mcp-sessions/REPORT.md) and [recovery](../phase0/execution/recovery-multi/CONTENTION.md) results. The [v1 regressions and locked builds](../../openspec/changes/rg-p0-foundation/qualification.md#reviewed-local-build-and-immutability) extend the foundation mapping below. All contribute partial evidence only.

## ADR 0015 qualification, December 20

- RG-P0-FOUNDATION 2.1 through 2.3 contribute to CORE-001, CORE-002, CORE-004, CORE-023, CORE-028, CORE-029, HUB-001 through HUB-003 and HUB-025. [Frozen local verification](../../openspec/changes/rg-p0-foundation/qualification.md) covers request normalization, v1 schemas and issuer-bound identity. Live service parity remains open.
- RG-P0-DEPS 7.1 through 7.6 contribute to CORE-009, CORE-011, CORE-012 and HUB-024. [Compose inputs and browser](../phase0/execution/distribution/REPORT.md), [static layers](../phase0/execution/layers/REPORT.md), [worker plan](../phase0/execution/distribution/worker.md) and [workflow recovery](../phase0/execution/recovery/REPORT.md) retain exact scope limits. The [draft labels](../phase0/execution/labels/README.md) and [measurement protocol](../phase0/execution/labels/protocol.md) also support FR-15 and GOV-02. No candidate score, worker admission or release decision.

## Local journey and schema checks, December 20

- RG-DEV-LOCAL 1.4 contributes to FR-01 through FR-04, FR-08, FR-09, CW-06 through CW-08 and CORE-017. See the [18-step journey](../../openspec/changes/archive/2026-12-20-rg-p0-local/journey.md) for source checks, private database access, original citations, separate grants and live browser evidence.
- RG-P0-FOUNDATION 1.3 contributes [private schema drift and disclosure checks](../../openspec/changes/rg-p0-foundation/export.md#repeatable-component-tests) for CORE-001, CORE-002, CORE-004, CORE-023, CORE-028, CORE-029 and HUB-001 through HUB-003 and HUB-025. This is partial local evidence only.

## Dependency evidence 55 through 57, December 20

CORE-009, CORE-011, CORE-012 and HUB-024. [Task 4.2](../../openspec/changes/rg-p0-deps/tasks.md) remains partial. [Handoff-55](../phase0/execution/postgres-handoff-55/REPORT.md) bound the reviewer to a SCRAM connection and checked decision replay, usage, audit failure and rollback. [Cutover-56](../phase0/execution/postgres-cutover-56/REPORT.md) joined the locked graph with the PostgreSQL saver and an independent SQL reader. [Switch-57](../phase0/execution/postgres-switch-57/REPORT.md) records two observed waits and the combined reproduction commands. The 36 affected offline tests covered 154 statements and 16 branches in three changed Python files with no misses. Scoped mypy, Ruff and formatting passed. Independent review added the unmatched dispatch check, strict receipt types and a separate inventory for three graph wheels. See the [decision trail](../phase0/execution/qualification-55-57.tsv) for the remaining limits.

Strict change and repository validation passed. On Windows the direct planning command encountered the system code page, then CRLF-sensitive PRD hashes in UTF-8 mode. The documented `python -I -B scripts/sandbox.py` used the canonical LF representation and passed all nine negative controls and the 178-requirement, 60-task mapping. Neither PRD changed.

## Dependency evidence 48 through 54, December 20

CORE-009, CORE-011, CORE-012 and HUB-024. The [decision trail](../phase0/execution/qualification-48-54.tsv) and [execution state](../../tasks/STATUS.md) record partial evidence under RG-P0-DEPS. No production gate changed.

| OpenSpec | Verified behavior and evidence |
| --- | --- |
| 2.5, 5.2 | [Inventory](../phase0/execution/assets-49/REPORT.md), [attribution](../phase0/execution/assets-49a/REPORT.md) and [host](../phase0/execution/assets-49b/REPORT.md) establish local identities. Reference memory is insufficient. |
| 3.4 | [MCP](../phase0/execution/mcp-48/REPORT.md) passed two in-process SDK tests. Independent review narrowed successful-read claims to the checked text item and dispatch identity. |
| 4.2 | [Recovery](../phase0/execution/postgres-recovery-50/REPORT.md) and [overlaps](../phase0/execution/postgres-contention-51/REPORT.md) preserved both records and only the replacement publication. Independent review identified three false passes. Regression checks now reject those mutations. The corrected controller returns success to both identical requests. |
| 4.2 | [Schema](../phase0/execution/schema-52/REPORT.md) checked two canonical documents and 26 variants. [Selected routes](../phase0/execution/migration-53/REPORT.md) map 115 edges. Independent review confirmed the [workflow](../phase0/execution/workflow-54/REPORT.md) selected exactly the 42 reachable wheels. |

Integrated offline rerun from the repository root, 60 tests passed with 366 statements and 42 branches covered in seven changed Python files. Ruff, formatting and scoped mypy passed. Isolated coverage separately measured 97 statements and 12 branches for MCP and 77 statements and eight branches for Workflow, both 100%. The broader upstream rpds stub diagnostics in MCP-48 remain unresolved. These figures exclude SQL and documented manual procedures.

~~~powershell
$env:PYTHONDONTWRITEBYTECODE='1'
$env:COVERAGE_FILE="$env:TEMP/rg50.coverage"
$files=@('evaluation/dependencies/postgres_controls/test_recovery.py','evaluation/dependencies/postgres_controls/test_contention.py','evaluation/dependencies/test_assets49.py','evaluation/dependencies/test_assets49a.py','evaluation/dependencies/test_assets49b.py','evaluation/dependencies/test_migration_routes.py','evaluation/dependencies/test_schema52.py')
uvx --offline ruff check @files
uvx --offline ruff format --check @files
uvx --offline --python 3.13 mypy==1.18.2 --cache-dir "$env:TEMP/rg50-mypy" --explicit-package-bases --check-untyped-defs @files
uvx --offline coverage run --branch -m unittest evaluation.dependencies.postgres_controls.test_recovery evaluation.dependencies.postgres_controls.test_contention evaluation.dependencies.postgres_controls.test_portability_profile evaluation.dependencies.postgres_controls.test_portability_cases evaluation.dependencies.postgres_controls.test_wsl_profile evaluation.dependencies.test_assets49 evaluation.dependencies.test_assets49a evaluation.dependencies.test_assets49b evaluation.dependencies.test_migration_routes evaluation.dependencies.test_schema52 evaluation.dependencies.test_mcp_closure evaluation.dependencies.test_document_portability
uvx --offline coverage report --include='*test_recovery.py,*test_contention.py,*test_assets49*.py,*test_migration_routes.py,*test_schema52.py' -m --fail-under=100
~~~

## Dependency checks, December 20

For CORE-009, CORE-011, CORE-012 and HUB-024, [Portability-45](../phase0/execution/postgres-portability-45/REPORT.md) and [Document-47](../phase0/execution/document-portability-47/REPORT.md) add live adapter and independent JSON replay evidence under 4.2. Both owners retained separate scope, source revision and byte spans. [MCP-46](../phase0/execution/mcp-closure-46/REPORT.md) joins 28 locked wheels to the historical package list for 3.4. The old receipt identifies only the SDK by digest. Live identity validation and complete replacement qualification remain pending.

## Joint local workspace, December 20

[RG-EVAL-CW-JOURNEY](../../openspec/changes/archive/2026-12-20-nexus-cw-journey/verification.md) records local component evidence for CW-01 through CW-08 at 215363e. The operator reviewed one Git file and one folder file in a shared budget. Offline Qwen returned checked quotations. Three browser layouts demonstrated follow-up, Stop, model loss, withdrawal, stale citation rejection and retry. The common Git grant agreed across Chromium and the three agent interfaces. Folder chat remains local to the browser. Production requirement ownership and release gates are unchanged.

## Checkpoint portability, December 20

[Portability-44](../phase0/execution/postgres-portability-44/REPORT.md) records partial RG-P0-DEPS 4.2 evidence for CORE-009, CORE-011, CORE-012 and HUB-024. At 24fa844, 38 offline tests passed, including scope, budget, pending review and evidence transfer into a JSON reader. The host failed the required identity check before live execution. The prior PostgreSQL observations remain historical. No dependency was accepted.

## Single-file local chat

[RG-EVAL-CW-CHAT](../../openspec/changes/archive/2026-12-20-nexus-cw-chat/verification.md) provides CW-03, CW-05, CW-06, CW-07 and CW-08 component evidence at 6bbf3f7. The actual offline generator received the reviewed request, returned file-linked answers and reported usage. The connected browser checked Stop, explicit retry, withdrawal and offline recovery at three sizes. The combined first-use journey and full production acceptance remain separate.

## Local model test

[RG-EVAL-CW-MODELS](../../openspec/changes/archive/2026-12-20-nexus-cw-models/verification.md) verifies local CW-03, CW-04 and CW-08 behavior on e8ea143. The offline Qwen generator answered a fixed synthetic question while the workspace retained separate search access. Independent review, three viewport checks, timeout, disconnect and real shutdown are recorded. Hosted, production, credentials and distribution gates remain separate.

## Local checkout and folder search

[RG-EVAL-CW-SOURCES](../../openspec/changes/archive/2026-12-20-nexus-cw-sources/verification.md) adds CW-01, CW-04, CW-06 and CW-08 component evidence on b32d365. A pinned 150-file Git tree and separate folder passed last-batch and final-line citations, withdrawal, cancellation, version drift and recovery in Chromium. This is a local, single-session keyword index. Generation and full production acceptance remain separate.

## Connected repository workspace

[RG-EVAL-CW-BRIDGE](../../openspec/changes/archive/2026-12-20-nexus-cw-bridge/verification.md) verifies local CW-04, CW-06 and CW-08 controls on a single approved Git snapshot. The browser can check a citation without agent credentials. Expiry, withdrawal, close, interruption, keyboard and pointer recovery passed on the recorded Chromium fixture. Full policy, retrieval, provider and journey acceptance remain with the RTM owners.

## PostgreSQL dependency verification, December 19

RG-P0-DEPS 3.3 covers CORE-009, CORE-011, CORE-012 and HUB-024 for the pinned evaluation stack. The owner authorized only disposable isolated authentication and TLS checks. The [TLS-43 report](../phase0/execution/postgres-tls-43/REPORT.md) records the synthetic fixture, commands, negative controls, release of resources and unchanged input hashes.

| Obligation | Evidence and disposition |
| --- | --- |
| Namespace, pool, preparation | [WSL-29](../phase0/execution/postgres-wsl-29/REPORT.md) passed 128 namespace cases. [Dispositions-30](../phase0/execution/postgres-dispositions-30/REPORT.md) classified all 13 observations. Disable preparation for empty and failing SQL, reset on return and explicitly close stalled pools within Budget20. Retain all four adverse cases. |
| Five index paths | Sync flat, sync HNSW and async HNSW passed. Keep direct async flat excluded and sync bootstrap experimental under [ADR 0010](../adr/0010-async-hnsw.md). |
| Scoped access | [Roles-38](../phase0/execution/postgres-roles-38/REPORT.md), [Callers-40](../phase0/execution/postgres-callers-40/REPORT.md) and [Cancel-42](../phase0/execution/postgres-cancel-42/REPORT.md) cover missing identity, role reuse, withdrawal and cancellation on a shared backend. |
| Recovery | [Checkpoint-39](../phase0/execution/postgres-checkpoint-39/REPORT.md) covers rollback and reconnect under scoped ownership with [Closure-41](../phase0/execution/postgres-closure-41/REPORT.md) pins. |
| Transport | TLS-43 on PostgreSQL 16.16 verified SCRAM with channel binding, TLS 1.3, certificate name and issuer, four denials and reconnect. Independent review checked the HBA digest and 20 guide tests plus five TLS tests. The lead repeated all 25 successfully. |

This closes the bounded dependency cases. SEC-C13 remains open for RG-P0-DATABASE and RG-P0-ACCEPTANCE integration tests covering real identity, cross-tenant joins, views and partitions. Deployment PKI, full restore, leases and revocation recovery still need product evidence. Native distribution, adapter compatibility and replacement replay remain separate. Version 16.15 stays rejected.

## PostgreSQL connection reuse after cancellation

CORE-009, CORE-011, CORE-012 and HUB-024 gain [Cancel-42](../phase0/execution/postgres-cancel-42/REPORT.md). Cancelling an active read by the first synthetic caller cleared the transaction-local role before reuse. The next unscoped read returned zero rows and the second caller saw only its own row. Authentication and encrypted transport remain open under RG-P0-DEPS 3.3.

## PostgreSQL checkpoint profile

CORE-009, CORE-011, CORE-012 and HUB-024 gain [Closure-41](../phase0/execution/postgres-closure-41/REPORT.md). The active graph and 38 archived wheels match the retained checkpoint selection. This is partial compatibility evidence for RG-P0-DEPS 3.4.

## Synthetic caller grants on PostgreSQL 16.16

CORE-009, CORE-011, CORE-012 and HUB-024 gain [Callers-40](../phase0/execution/postgres-callers-40/REPORT.md). Eight cases on one backend distinguish denial before checkout, withdrawal before role selection and withholding results after grant replacement. The trusted synthetic identities leave authentication and transport open under RG-P0-DEPS 3.3.

## Local turn budget at 8c5d154

CW-05, CW-02 and CW-08 have [offline and arithmetic evidence](../../openspec/changes/archive/2026-12-19-nexus-cw-budget/verification.md). The unit suite passed 127 tests with 100% reported coverage. A real browser imported the pinned workspace PRD, searched 266 passages and opened the expected exact citation on all three viewports. Token arithmetic used a labelled test counter. Model usage and connected delivery remain unverified.

## Local evaluation at f7e1260

CW-02, CW-04, CW-06 and CW-08 have component evidence for [import](../../openspec/changes/archive/2026-12-19-nexus-cw-import/verification.md), [privacy](../../openspec/changes/archive/2026-12-19-nexus-cw-privacy/verification.md), [packing](../../openspec/changes/archive/2026-12-19-nexus-cw-packing/verification.md) and [retrieval](../../openspec/changes/archive/2026-12-19-nexus-cw-retrieval/verification.md). The combined suite passed 119 JavaScript tests with full reported coverage and three live browser sizes. The shared engine passed 58 adapter comparisons and 18 Python tests. The original production backlog and acceptance gates remain unchanged.

## Local workspace planning, 19 December 2026

Compared the [local plan](../requirements/context-workspace/ROADMAP.md) against 7b048eb. All 50 existing task records and their dependency lists matched. Each original RG-CW task still reaches RG-P0-RELEASE. All ten added tasks use evaluation phase and component acceptance. Their only external ancestors are RG-GATE-ARCH and RG-P0-PLAN. All eight CW requirements retain their full verification owners. Independent review corrected file ownership, moved live in-flight policy testing to the connected surface and assigned byte-range checks to the engine.

The sandbox verified 178 requirements and 60 tasks and rejected nine mutations. Three sandbox tests passed. Strict OpenSpec validation passed 20 changes. Each new change returned four completed planning artifacts and four unchecked tasks from status and apply instructions. All 143 local links in the roadmap, ADR and new OpenSpec documents resolved.

The unchanged Nexus baseline passed 94 tests with 100% reported lines, branches and functions, lint, 43 HTTP/MCP/Python parity cases and the desktop, tablet and phone browser suite. These tests establish prerequisites only. No new workflow, live generator or production approval was verified.

## Earlier evidence

CW-02, CW-05 and CW-08 have [local design evidence](../requirements/context-workspace/evidence/README.md) from the Nexus UI at cdd3c1a. The current dialog included deselected passages in the import check. The browser-only trial added 600 passages with another 600 deselected, ignored whitespace in the display count and verified a citation. All three preview sizes passed layout checks. The workspace PRD, dependency graph and acceptance register are planning artifacts. No provider connection, token usage, production import fix or full usability acceptance is claimed.

CORE-011 and RG-P0-DEPS 3.1. [Dependabot #1](https://github.com/mmarti8895/raggard/security/dependabot/1) references the historical resume-05 lock. The [PostgreSQL staging check](../../evaluation/dependencies/README.md#active-postgresql-profile) verifies six roots and 60 wheel pins against the digest-bound Native-33 inventory before emitting install input. On 2026-12-19, eight profile and disposition tests passed with 100% statement and branch coverage on the new files. A uv 0.11.2 dry run for Linux CPython 3.12 resolved exactly those 60 pins. Independent review confirmed the DiskCache and DSPy exclusions. This verifies the documented staging path only. The alert, historical evidence and unresolved DSPy containment gate remain in place.

FR-03, FR-04, FR-05, FR-08 and FR-09 gain [Nexus local hybrid search evidence](../../openspec/changes/archive/2026-12-19-nexus-semantic-retrieval/verification.md). Approved Git passages are ranked by keyword and local vector similarity, then combined by reciprocal rank fusion before the evidence cap. The pinned model found a paraphrase across all three clients. Production qualification, automatic routing and comparative retrieval benchmarks remain open.

FR-03, FR-04, FR-05, FR-08 and FR-09 gain [explicit repository keyword search evidence](../../openspec/changes/archive/2026-12-19-nexus-repository-search/verification.md). The shared reader verifies granted Git identities before ranking all indexed passages and checks winning evidence against the originals. This local lexical evaluation leaves production authorization, vector blending and production routing open.

FR-02, FR-03, FR-04, FR-08 and FR-09 gain [local incremental indexing evidence](../../openspec/changes/archive/2026-12-19-nexus-incremental-indexing/verification.md). The operator can reuse verified per-file keyword counts across Git pins and omit withdrawn paths. Active catalog checks apply before source loading and before evidence release. This covers the local Git evaluation. Production sync, tenant authorization, vector retrieval and automated deletion remain open.

FR-01, FR-07, FR-08 and RIH-01 gain [local repository onboarding evidence](../../openspec/changes/archive/2026-12-19-nexus-repository-onboarding/verification.md). An operator previews an explicit scope and creates a private pinned catalog. MCP, HTTP and Python agree on the original evidence and reject excluded IDs after branch movement. Production registration and tenant authorization remain separate requirements.

FR-07, FR-08, FR-09 and CORE-101 gain [local syntax navigation evidence](../../openspec/changes/archive/2026-12-19-nexus-code-navigation/verification.md). JavaScript and Python name roles returned commit-pinned source lines through MCP, HTTP and Python. Cross-scope binding resolution and production authorization remain unverified.

FR-01, FR-07, FR-08, FR-09 and CORE-101 gain [local Git evidence](../../openspec/changes/archive/2026-12-19-nexus-repository-lookup/verification.md). The same pin returned the original symbol and bytes after the branch advanced. This evaluation covers explicitly approved files and lexical matches. Production connector and code navigation acceptance remain open.

FR-04, FR-05, FR-08 and FR-09 gain [local exact lookup evidence](../../openspec/changes/archive/2026-12-19-nexus-exact-lookup/verification.md). The prototype chooses whole-symbol, literal phrase or BM25 search within selected files. Production routing, hybrid search and authorization acceptance remain open.

FR-09 and SCN-07 gain [local Nexus query evidence](../../openspec/changes/archive/2026-12-19-nexus-agent-eval/verification.md). One tool returned equivalent extracts and denials over MCP, HTTP and Python. Production identity, catalog and acceptance checks remain open.

CORE-009, CORE-011, CORE-012 and HUB-024 gain [Checkpoint-39](../phase0/execution/postgres-checkpoint-39/REPORT.md). Task 3.3 has live reconnect and rollback evidence for synthetic owners. Broader recovery and transport guarantees remain unverified.

CORE-009, CORE-011, CORE-012 and HUB-024 gain [Roles-38](../phase0/execution/postgres-roles-38/REPORT.md). The synthetic read policy and transaction-local role checks provide partial task 3.3 evidence under trusted role selection.

CORE-009, CORE-011, CORE-012 and HUB-024 gain [Native-37](../phase0/execution/native-37/REPORT.md). The offline replay verifies 16 publication signatures and rejects 32 altered inputs. Linked build provenance remains open.

CORE-009, CORE-011, CORE-012 and HUB-024 gain [Native-36](../phase0/execution/native-36/REPORT.md). Signed indexes and verified source files cover the Ubuntu and PGDG packages in the isolated profile. Distribution acceptance remains pending.

CORE-009, CORE-011, CORE-012 and HUB-024 gain [Native-35](../phase0/execution/native-35/REPORT.md). The source notice supplement and rejection tests provide partial evidence for task 2.4.

CORE-009, CORE-011, CORE-012 and HUB-024 gain [Native-34](../phase0/execution/native-34/REPORT.md). Task 2.4 has isolated PostgreSQL regression results and a bundled notice manifest. Retain the direct async-flat finding and the distribution hold.

CORE-009, CORE-011, CORE-012 and HUB-024 gain [Native-33](../phase0/execution/native-33/REPORT.md). The corrected SBOM, current host inventory, published source dispositions and isolated archive verification are static evidence for task 2.4.

CORE-009, CORE-011, CORE-012 and HUB-024 gain [Inventory-32](../phase0/execution/postgres-inventory-32/REPORT.md). The current CycloneDX graph covers Python wheels. Embedded inventory gaps remain under RG-P0-DEPS 2.4 and 2.5.

[Nexus local evaluation](../../openspec/changes/archive/2026-12-19-nexus-workspace/verification.md) covers the local source, workflow, evidence and trace interactions for future RG-P0-UI integration. It grants no product acceptance.

This ledger supplements the generated RTM and canonical requirements records. No product acceptance status changes from `specified_not_implemented`. Partial upstream experiments do not fulfill integrated product requirements.

| Requirement | Task | Evidence contributed | Acceptance remaining |
|---|---|---|---|
| CORE-009 | RG-P0-DEPS | Exact Python resolution; 71 selected wheel hashes/WHEEL/RECORD; 86 embedded license/notice files; exact sqlite-vec source-license correspondence; maintenance records | Distribution/license approval, native/vendored/model/image closure and complete maintenance/replacement review |
| CORE-011 | RG-P0-DEPS | Corrected store candidates; SQLite and PostgreSQL paired 128-case matrices; MCP audience controls; seven DSPy cache/serializer scenarios; 71-package install and consistency check | Full SBOM/scans, remaining DiskCache paths, PostgreSQL pool/index/integration, OS sandbox and deployed authorization qualification |
| CORE-012 | RG-P0-DEPS | Unapproved licenses and graph/backend choices remain explicit; no product license or graph adoption inferred | Owner product-license decision, graph-off/default behavior and separately approved backend license/deployment tests |
| HUB-024 | RG-P0-DEPS | Primary source comparisons and unresolved security/license/compatibility findings explicitly retained | Evidence accepted for every selected connector/runtime/platform artifact; no weak-scope adapter approval |
| CORE-010, FR-15, GOV-02 | RG-P0-PLATFORM (prerequisite research only) | RAGFlow and TrustGraph immutable image/source identities; TrustGraph historical templates recovered and EOL recorded | Frozen common fixtures, qualified host/provider, actual comparative measurements and gated adoption decision |
| FR-10, CORE-015, CORE-016, CORE-017 | RG-P0-OAUTH-03 (prerequisite readiness only) | Owner-selected subscription OAuth route; public OIDC discovery HTTP 200; two independent designs and fresh review; current-session browser failures | Reviewed evaluator and security tests, real consent/identity/grants, subscription-only billing, exact model and usage evidence; provider output-cap test deferred for evaluation only |

Primary evidence: [execution report](../phase0/dependency-results/REPORT.md), [SQLite results](../phase0/dependency-results/store-tests/evidence.json), [MCP results](../phase0/dependency-results/mcp-tests/evidence.json), [declared Python inventory](../phase0/dependency-results/resolution/resolved-inventory.json). Follow [task status](../../tasks/STATUS.md) for the next executable gate. No FR/WF runtime behavior is credited from dependency-only tests.

The [continuation report](../phase0/execution/resume-02/REPORT.md), [PostgreSQL results](../phase0/dependency-results/postgres-tests/evidence.json), [cache results](../phase0/dependency-results/dspy-cache/run-05/evidence.json) and [wheel inventory](../phase0/dependency-results/wheel-artifacts/python-artifact-inventory.json) extend this ledger. Review fixes strengthen evidence tooling only; they do not change upstream dependencies or approved requirements.

The [owner-decision intake](../phase0/execution/resume-02/owner-decisions.md) records OpenAI API access, the $0 evaluation cap, admin-configurable spending and data encryption at rest/in transit. The last two directions require explicit contract/ADR and acceptance specification before production; they are not silently inserted into the preserved PRDs or counted as implemented requirements.

The subsequent [OAuth readiness report](../phase0/execution/oauth-03/REPORT.md) preserves the owner's ChatGPT Pro direction. No credential, account-model or inference test has run. This supplemental task record leaves the approved 42-task graph and all 170 product acceptance states unchanged.

[RG-P0-OAUTH-04](../phase0/execution/oauth-04/REPORT.md) adds the reviewed evaluation CLI and memory guard, with 41 OAuth behavioral cases, seven memory cases and three independently reproduced/repaired defects. These controls qualify the bounded local evaluator only. Live owner consent, account grants/catalog, billing and inference remain pending; no production acceptance status changes.

The [RESUME-05 unit records](../phase0/execution/resume-05/units.json) extend CORE-009, CORE-011, CORE-012 and HUB-024 with a reviewed native/notice collector and a Python-only CycloneDX export. [Native integration](../phase0/execution/resume-05/native/integration.json) records 24 passing repository-path tests. Independent collection observes 74 archives, 134 ELF members, 119 notices and 13 unresolved records. The [independent dependency review](../phase0/execution/resume-05/dependency-review/review.md) verifies the 71-component SBOM, exact wheel hashes and 132 package edges. It also records two PostgreSQL verifier defects requiring repair. The scoped inventory does not close legal, advisory, static/vendored, model, runtime or image acceptance.

For FR-10, CORE-015, CORE-016 and CORE-017, the [diagnostic integration](../phase0/execution/resume-05/oauth-diagnostics/integration.json) adds fixed-category callback diagnostics with 48 OAuth and seven memory tests passing. The [actual live receipt](../phase0/execution/resume-05/oauth-diagnostic-attempt-outcome.json) records an unknown-parameter rejection, expiry and zero token/catalog/response attempts. The owner identified `iss`; the [compatibility contract](../phase0/execution/resume-05/oauth-issuer-contract.md) requires exact expected-issuer validation before another reviewed retry. No callback values are retained in this ledger. Live authorization, billing, model availability, usage and production acceptance remain unverified.

The corrected [PostgreSQL integration](../phase0/execution/resume-05/postgres/integration.json) and [cache integration](../phase0/execution/resume-05/cache/integration.json) add 19 and 18 passing repository-path tests respectively. Independent review closes three PostgreSQL verifier findings and one cache exit-code finding. Retained live cases separately show prepared-statement growth, a stalled unclosed pool, named-cache serializer fallback and limited namespace containment. These are dependency findings and bounded controls. They do not satisfy production tenant authorization, OS syscall policy, runtime acceptance or the implementation gate.

The [issuer correction](../phase0/execution/resume-05/oauth-issuer/integration.json) supersedes the earlier callback incompatibility, with 54 OAuth and seven memory tests passing from repository paths and clean independent review. Its [live receipt](../phase0/execution/resume-05/oauth-authorized-outcome.json) observes verified authorization/grants, HTTP 200 catalog access, selected `gpt-6.2-sol`, confirmed revocation cleanup and zero response requests. [Owner billing status](../phase0/execution/resume-05/billing-status.json) explicitly leaves plan-only/disabled-overage verification pending. Inference, usage, provider output-cap and production budget acceptance are not credited.

## RG-P0-DEPS native advisory evidence, resume-05

CORE-009/011/012 and HUB-024 receive additional partial evidence in [the native advisory report](../phase0/execution/resume-05/native-advisories/REPORT.md), [independent review](../phase0/execution/resume-05/native-advisory-review.json) and [integration map](../phase0/execution/resume-05/native-advisory-integration.json). The reviewer verified 65 manifest entries, eight literal version controls, 60 exact Debian-version comparisons and six byte-identical derived outputs. These are package-predicate observations, not full OVAL truth, confirmed runtime vulnerabilities or security/license acceptance. No requirement status changes.

The serialized-key extension remains unexecuted after a native host safety-filter rejection. OAuth authorization/catalog succeeded with confirmed revocation and zero model requests; the owner's explicitly unverified billing setting continues to block inference at the $0 limit. The downstream platform/runtime and implementation gates remain closed.

The separate [PostgreSQL disposition evidence](../phase0/execution/resume-05/native-disposition-06/REPORT.md) rehashes three retained archives and anchors exact source packaging to its descriptor. Independent review checks five public responses, six archive records and 14 listed patches. Ubuntu disposition and fix-to-retained-binary provenance remain unresolved. No dependency adoption, benchmark acceptance, security waiver or product requirement completion is credited.

The [final native trail audit](../phase0/execution/resume-05/trail-review/final/REPORT.md) found no unresolved evidence or semantic-status flags. It grants no dependency, phase or production acceptance. Post-audit link and hash finalization is retained in [final verification](../phase0/execution/resume-05/final-verification.json).

## RG-P0-DEPS OpenSpec application

The [current application report](../phase0/execution/openspec-apply-01/REPORT.md) adds reviewed baseline reconciliation and asset coverage mapping for CORE-009, CORE-011, CORE-012 and HUB-024. Tasks 1.1, 2.1 and 5.3 are complete (3/17). The mapping preserves partial SBOM scope and explicit gaps. Task 2.2 remains blocked; all 74 disposable payloads and four evaluation paths are absent. No historical test result is relabeled as a new run.

The [reviewed owner intake](../phase0/execution/openspec-apply-01/owner-intake.md) maps budget controls to FR-10, CORE-015, CORE-016 and RIH-01, and encryption to GOV-01, RIH-02, CORE-017 and CORE-024. Contract/approval work remains pending. No PRD, RTM product acceptance, security control or architecture gate changed.

The [authorized PostgreSQL local installation](../phase0/execution/postgres-local-01/REPORT.md) adds partial evidence for CORE-009, CORE-011, CORE-012 and HUB-024. Exact PGDG 16.16 packages authenticate through signed metadata and pass separate SQL, peer-denial, restart and cleanup smoke checks. No older-artifact finding, production requirement, complete dependency coverage or acceptance gate is closed. ADR 0008 proposes subsequent qualification-baseline work.

## Dated maintenance update

CORE-009/011/012 and HUB-024 receive [maintenance-02](../phase0/execution/maintenance-02/REPORT.md): all71 selected Python pins,62 upstream groups,81 sampled issues, separate6native/2vendored identities and qualitative migration analysis. Independent review reproduced activity/response calculations and verified457 source hashes plus71 PyPI and4native compressed/raw responses. Task4.1 is complete as an evidence update (OpenSpec4/17); per-record adoption gaps, replacement rehearsals, native closure and all phase gates remain unresolved. No product requirement status changes.

The [sqlite-vec notice proposal](../phase0/execution/sqlite-notice-04/REPORT.md) adds exact-wheel/source verification and12 passing verifier cases for CORE-009/011/012 and HUB-024. Independent review confirms the proposed two-text supplement; task2.3 remains pending because scope/provenance/native obligations, recipient delivery and owner distribution intent are unresolved. Missing embedded notices are not suppressed.

[Compatibility reconciliation](../phase0/execution/compatibility-04/REPORT.md) adds fresh integrity checks of51 inputs,three fixture bindings and six historical logs for the same dependency requirements. MCP audience configuration and checkpoint namespace results remain historical bounded evidence; generated/vendor provenance, ingress, optional connectors and remaining runtime cases stay open. Task3.4 is not complete.

## Generated wrapper source correspondence

CORE-009/011/012 and HUB-024 receive [sqlite-provenance-05](../phase0/execution/sqlite-provenance-05/REPORT.md). Nine source-file and17 tree checks bind exact template correspondence to the selected wheel. The source config explicitly declares alternative MIT/Apache intent. Historical generator executable identity and output licensing remain separate unverified gates. Normal/optimized comparisons pass; changed-source rejection is observed. No product requirement or task2.3 completion is claimed. The [containment scope review](../phase0/execution/containment-scope-06/REPORT.md) preserves the host restriction without new runtime execution or acceptance.

## RG-REVIEW-UI-01 — December 13, 2026

[Evidence](../phase0/execution/review-ui-01/REPORT.md): CORE-009/CORE-011 evaluation guardrails hardened (bounded/pinned wheel inspection and bounded OAuth worker cancellation). RIH-01/SCN-01/WF-03 are illustrated only in a disposable synthetic UI; no production acceptance. 19 wheel + 62 OAuth + seven memory tests pass; planning retains all 170 requirements. Independent review and desktop/mobile browser evidence retained. OpenSpec 4/17 and RG-GATE-IMPLEMENT unchanged.

## RG-OPSX-DEPS-RECHECK-03

[Current advisory evidence](../phase0/execution/openspec-apply-03/REPORT.md) updates CORE-009/011/012 and HUB-024 qualification context. Noble fixed-version boundary is now known; exact retained-binary applicability remains unresolved. No requirement or OpenSpec task is completed. 4/17 unchanged.

## RG-P0-PG-CANDIDATE-02

CORE-009, CORE-011, CORE-012 and HUB-024 receive bounded candidate-preparation evidence in [the report](../phase0/execution/postgres-candidate-02/REPORT.md). Exact retained PGDG16.16 archives and installed inventory verify;13 existing oracle regressions pass. Separate manifest and evaluation contract preserve historical guards and require explicit profiles, missing exact Python inputs and affected behavioral regressions. No runtime qualification, requirement completion or OpenSpec checkbox is credited.

## RG-P0-PG-PROFILE-03

CORE-009, CORE-011, CORE-012 and HUB-024 receive partial [input restoration evidence](../phase0/execution/postgres-profile-03/REPORT.md). Three locked wheels verify and install offline;113 substantive members match. The exact loader lookup returns null, so a proposed linker-alias amendment and independent review precede further implementation. No OpenSpec item or dependency acceptance completed.

## RG-P0-PG-PROFILE-04

CORE-009, CORE-011, CORE-012 and HUB-024 receive partial [candidate-profile and trusted-entry evidence](../phase0/execution/postgres-profile-04/REPORT.md).25 candidate tests and13 observation oracles pass after a retained failing-before run. Six historical provenance cases error on missing inputs. Independent security review identifies an unresolved native-loader startup boundary;live database and signal checks remain unexecuted. No requirement or OpenSpec acceptance is credited.

## RG-P0-PG-PROFILE-05

CORE-009, CORE-011, CORE-012 and HUB-024 receive partial [clean-loader and live evidence](../phase0/execution/postgres-profile-05/REPORT.md). Independent31 candidate and13 oracle tests pass. Live11/13 expected observations match and owned shutdown passes;both stalled children time out without events at3s. Signal regressions and six historical provenance cases remain pending. No requirement, dependency or OpenSpec acceptance is credited.

## RG-P0-PG-STARTUP-06 and RG-P0-PG-HISTORY-07

CORE-009, CORE-011, CORE-012 and HUB-024 receive [startup correction and candidate execution evidence](../phase0/execution/postgres-startup-06/REPORT.md).37candidate tests,13oracles,13 live classifications and both signal cleanup checks pass. Independent review preserves all gates. Historical sixcase regression coverage remains blocked after [three observedHEAD404 responses](../phase0/execution/postgres-history-07/REPORT.md). No requirement or OpenSpec checkbox is promoted;4/17 remains.

## RG-P0-PG-RECOVERY-08

CORE-009, CORE-011, CORE-012 and HUB-024 receive [exact historical archive recovery evidence](../phase0/execution/postgres-recovery-08/REPORT.md). All three original hashes and lengths match official snapshot downloads. This resolves source availability recorded in History07, but restoration failed on an overstrict internal-symlink guard. Correction and clean historical launcher designs are reviewed, not implemented. Historical six-case coverage remains pending; no CVE clearance, requirement acceptance or OpenSpec checkbox promotion. Progress remains 4/17.

## RG-P0-PG-RESTORE-09 and RG-P0-PG-HISTORY-10

CORE-009, CORE-011, CORE-012 and HUB-024 receive [verified restoration](../phase0/execution/postgres-restore-09/REPORT.md) and [clean historical provenance regression](../phase0/execution/postgres-history-10/REPORT.md) evidence. Twenty restoration tests, eleven launcher tests and six unchanged historical cases pass. Independent source review, actual restoration verification and receipt audit pass. No broader requirement acceptance or CVE clearance; OpenSpec remains 4/17.

## RG-P0-PG-NAMESPACE-11

CORE-009/011/012 and HUB-024 receive [authenticated namespace closure and installed-member evidence](../phase0/execution/postgres-namespace-11/REPORT.md). All38 wheels and1992 environment members pass independent data verification. Generated-file policy is reviewed for implementation; runtime/native namespace behavior remains unexecuted. No acceptance checkbox or requirement is promoted.

## RG-P0-PG-NAMESPACE-12 — verified namespace execution

CORE-009, CORE-011, CORE-012 and HUB-024 receive additional partial qualification evidence: 18 synthetic controls, 128 unchanged sync/async namespace cases and128 matching schemas, exact 160016 server/client identities, and both startup signal cleanup checks. Independent review and actual receipt/fixture/host-state audit pass. [Report](../phase0/execution/postgres-namespace-12/REPORT.md). Signals were sent before matrix output; mutation-phase interruption remains unverified. No index/RLS/encryption/replacement, advisory or whole-dependency acceptance. OpenSpec task3.3 remains pending and total 4/17 unchanged.

## RG-P0-PG-INDEX-13 — index artifact and contract preparation

CORE-009, CORE-011, CORE-012, HUB-024, FR-04 and FR-08 receive partial preparation evidence. The exact recorded-version pgvector archive matches fresh verified signed-index provenance; independent static review matches all 94 members, notices and selected adapter source correspondence. The concrete four-case design resolves schema, adverse-classification and catalog-oracle findings; its acyclic source trust graph makes launcher trust explicit. [Report](../phase0/execution/postgres-index-13/REPORT.md). No extension/runtime or functional index acceptance is claimed. Index14 owns implementation and actual verification. OpenSpec remains 4/17.

## RG-P0-PG-INDEX-14 and RG-P0-PG-CREDENTIALS-15 — partial, blocked

CORE-009/011/012, HUB-024, FR-04 and FR-08 receive [index implementation and failed-run evidence](../phase0/execution/postgres-index-14/REPORT.md); CORE-009/011/012 and HUB-024 also receive [reviewed credential correction evidence](../phase0/execution/postgres-credentials-15/REPORT.md). All 73 final synthetic tests, independent source/pin review and both preflights pass. Native index execution fails on sticky socket.bind detection; all six cleanup checks pass. Four case observations do not qualify as acceptance. Index signals and revised namespace matrix/signals are pending. Earlier Namespace12 results bind preserved earlier source. Legacy qualifier live use remains excluded pending its credential correction. No requirement or OpenSpec checkbox completes; progress remains 4/17.

## RG-P0-PG-BIND-16 and Credentials15 native completion

CORE-009/011/012 and HUB-024 receive [reviewed bind diagnostic evidence](../phase0/execution/postgres-bind-16/REPORT.md) and [corrected namespace execution evidence](../phase0/execution/postgres-credentials-15/native-review.json). Bind16 has40 passing synthetic checks and actual source-correlated denied probe provenance; qualification still fails with clean teardown. Credentials15 has128 passing namespace cases and both startup signal cleanup checks against its revised source. No credential-file tracing, mutation-phase signal, whole-process/no-egress, dependency or requirement acceptance is inferred. [Probe17](../phase0/execution/postgres-probe-17/PROPOSED-CONTRACT.md) awaits owner approval for a classification change while retaining unconditional bind denial. OpenSpec stays4/17.

## RG-P0-PG-PROBE-17: approved classification and bounded index observations

CORE-009/011/012 and HUB-024 receive [approved implementation and verification evidence](../phase0/execution/postgres-probe-17/REPORT.md). All actual binds remain denied; raw events and the narrow expected-denied disposition persist. The57-test suite and independent mutation audit pass after three coverage gaps are resolved. Normal execution records three positive cases and the exact async-flat finding; both post-extension-load signal checks pass with clean teardown. Independent live/source review passes. Index14 and Probe17 bounded scopes complete, but functional async-flat/dependency acceptance and OpenSpec3.3 remain withheld. Credentials18 is the separate next security-preserving correction. Progress stays4/17.

## RG-P0-PG-CREDENTIALS-18: source correction verified; qualification blocked

CORE-009/011/012 and HUB-024 receive [reviewed two-site credential correction and pin evidence](../phase0/execution/postgres-credentials-18/REPORT.md). All167 affected tests, three preflights and six unchanged historical provenance cases pass. New normal candidate run matches12/13 expected classifications, then fails managed stalled close at unchanged3s; clean shutdown and SIGTERM143 pass. SIGINT is pending and causation remains unverified. No lookup-prevention, full dependency or requirement acceptance is inferred. OpenSpec remains4/17.

## RG-P0-PG-TIMING-19: stage diagnostic complete, acceptance unchanged

CORE-009/011/012 and HUB-024 receive [reviewed stage-timing evidence](../phase0/execution/postgres-timing-19/REPORT.md): 18 tests, seven independent recorder-failure checks, three killed mutations and one exact-source diagnostic under unchanged bounds. Close began 2.671705s after the first child marker and did not finish before the three-second supervisor terminated the child. This does not qualify managed close or prove prior failure causation. Canonical source and prior receipts remain unchanged. Owner decision on the proposed managed-candidate-only timing amendment is pending; OpenSpec remains 4/17.

## RG-P0-PG-BUDGET-20: approved allowance and fresh qualification evidence

CORE-009/011/012 and HUB-024 receive [approved implementation and verification evidence](../phase0/execution/postgres-budget-20/REPORT.md). All 173 affected regressions, three preflights, six historical provenance cases, 13 expected candidate observations and both signal-cleanup checks pass. Actual managed allowance is five seconds; other profile/mode child budgets remain three. Timeout false passes are rejected at the caller with the original classifier preserved. Current credential-correction qualification succeeds under the approved amendment; original failed/diagnostic receipts remain preserved. This does not close full requirements, async-flat or OpenSpec3.3; progress remains4/17.

## RG-P0-PG-ASYNCFLAT-21 — implementation with verification pending

CORE-009, CORE-011, CORE-012 and HUB-024 gain an additive fifth public-API qualification fixture and synthetic handoff/cleanup evidence. It targets FR-04/FR-08 evaluation only, without implementing production requirements. Independent review corrected a silent no-op connection-close false pass. Native compatibility, final full-suite and interruption verification remain blocked by managed terminal process-launch failure. Original direct async-flat finding and all acceptance gates remain. [Report](../phase0/execution/postgres-asyncflat-21/REPORT.md). No OpenSpec checkbox changed.

## RG-P0-DEPS-SQLITE-INSTALLABLE-07

CORE-009, CORE-011, CORE-012 and HUB-024 gain [installable software scope and checkout evidence](../phase0/execution/sqlite-installable-07/REPORT.md) for OpenSpec 2.3. The proposed notices survive Git checkout. Actual installer delivery and license coverage remain unverified. No product acceptance or OpenSpec task completion follows.

## RG-P0-DEPS-SINGER-08, December 17

CORE-009, CORE-011, CORE-012 and HUB-024 gain [a new resolver receipt](../phase0/execution/singer-resolution-08/REPORT.md) for OpenSpec 3.4. It establishes two independent resolution failures. Runtime compatibility, connector qualification and dependency acceptance remain open.

## RG-P0-DEPS-DSPY-METADATA-09 and RG-P0-DEPS-LM15-09, December 17

CORE-009, CORE-011, CORE-012 and HUB-024 gain [static DSPy vendor evidence](../phase0/execution/dspy-metadata-09/REPORT.md) for OpenSpec 3.4. Independent reviews verified the metadata and code comparisons. Runtime isolation, dependency acceptance and downstream gates remain open.

## RG-P0-PG-CVE-22

CORE-009, CORE-011, CORE-012 and HUB-024 gain [exact signed package evidence and server admission checks](../phase0/execution/postgres-cve-22/REPORT.md). OpenSpec 2.2 resolves CVE-2026-6460 for the retained server by rejecting it. The 16.16 evaluation candidate remains subject to Linux regression and dependency acceptance.

## RG-P0-LLVM-23

CORE-009, CORE-011, CORE-012 and HUB-024 gain [LLVM archive and JIT module evidence](../phase0/execution/llvm-23/REPORT.md) for 2.4. The archive matches the recorded version and PGDG module request. Host linkage and license and advisory acceptance remain open.

## RG-P0-DEPS-CACHE-24

CORE-009, CORE-011, CORE-012 and HUB-024 gain a [DSPy cache caller inventory](../phase0/execution/cache-24/REPORT.md) for 3.1. Static source checks distinguish the historical LM controls from untested callers. The host rejection and containment gates remain in effect.

## RG-P0-DEPS-SQLITE-INSTALLABLE-25

CORE-009, CORE-011, CORE-012 and HUB-024 gain [native table comparisons and notice checks](../phase0/execution/sqlite-installable-25/REPORT.md). Independent review recommends holding redistribution. The offline staging check leaves OpenSpec 2.3 and actual installer acceptance open.

## RG-P0-DEPS-SQLITE-PROVENANCE-26

CORE-009, CORE-011, CORE-012 and HUB-024 gain [generator licensing and signed sibling package evidence](../phase0/execution/sqlite-provenance-26/REPORT.md). Task 2.3 still requires generated-output scope, native closure, build records, owner review and recipient verification.

## RG-P0-DEPS-PG-ONLY-27

CORE-009, CORE-011, CORE-012 and HUB-024 gain [PostgreSQL-only selection evidence](../phase0/execution/postgres-only-27/REPORT.md). This supersedes the preceding 2.3 distribution objective. All 60 selected wheels exclude SQLite storage dependencies. The historical wheel remains on hold.

## RG-P0-PG-WSL-28

CORE-009, CORE-011, CORE-012, HUB-024, FR-04 and FR-08 gain [offline regression and preflight evidence](../phase0/execution/postgres-wsl-28/REPORT.md). The synthetic index suite passed. The native profile rejected the interpreter. No live behavior is credited toward 3.3.

## RG-P0-PG-WSL-29

[RG-P0-PG-HNSW-31](../adr/0010-async-hnsw.md) records the preferred async case for task 3.3 and its regression checks against this profile.

Follow-up [RG-P0-PG-DISPOSITIONS-30](../phase0/execution/postgres-dispositions-30/REPORT.md) maps the driver controls and separates direct and experimental index results with offline regression coverage. No additional live run or dependency acceptance.

CORE-009, CORE-011, CORE-012, HUB-024, FR-04 and FR-08 gain [separate WSL2 profile and live observations](../phase0/execution/postgres-wsl-29/REPORT.md). The five-case index suite reproduced the direct async-flat finding. The alternate lifecycle passed locally. All six interruption checks passed. Task 3.3 remains open.
