# Raggard execution status

## Optional stdio client

2026-12-21. Codex lead verified RG-EVAL-HERMES-STDIO [tasks 1.1 through 1.3 and 2.1 through 2.3](../openspec/changes/rg-eval-hermes-stdio/tasks.md) including the [Windows and WSL SDK checks](../openspec/changes/rg-eval-hermes-stdio/evidence/2.3/verification.md). Task 3.1 [native Windows and WSL discovery](../openspec/changes/rg-eval-hermes-stdio/evidence/3.1/windows/verification.md) passed. Task 3.2 [offline checks](../openspec/changes/rg-eval-hermes-stdio/evidence/3.2/verification.md) passed. Live testing remains blocked on an isolated tool-capable runtime and explicit approval. See [results and resume conditions](../openspec/changes/rg-eval-hermes-stdio/evidence/results.md). No profile or grant retained. No model approval. All production holds remain.

## Local evidence journey

2026-12-21. Codex lead claimed RG-EVAL-EVIDENCE-JOURNEY at 17:35 UTC and verified the [local checklist](../openspec/changes/rg-eval-evidence-journey/tasks.md) across the launcher, HTTP, Python, MCP and Chromium. See the [independent review](../openspec/changes/rg-eval-evidence-journey/evidence/results.md) and [candidate revision and limits](../openspec/changes/rg-eval-evidence-journey/evidence/3.1/verification.md). All 15 production parent holds remain.

## Current Phase 0 checkpoint

December 21, 2026, after `8020d3a`. [Resume by task and prerequisite](../docs/phase0/PRODUCTION_READINESS.md). Read [security holds](../docs/phase0/SECURITY_REMEDIATION.md) before the [verification matrix](../docs/phase0/VERIFICATION_MATRIX.md). 20/35 active and 29/44 overall (65.9%). All 15 parent tasks remain open. No production acceptance, push, hosted CI, merge, archive or deployment.

- 2.4 and 2.5. Native-40 explains zstandard timestamps. Three build pairs remain unavailable. A new staging mode verifies the schemas at build time and omits the held checker. Both Python images remain on hold for Debian OpenSSL.
- 3.1, 3.4 and 4.2. Preserve the static cache exclusion and rejected experiment. MCP calls with signed tokens rechecked access before tool return. The isolated database recovered two outstanding reads and serialized settlement with source writes. Remaining adapter contracts, identity and worker gates are in the register.
- Foundation 1.3. Windows and WSL produced identical wheels. Both ran the installed package tests. Require accepted inputs and green hosted CI on the reviewed revision.

## Earlier December 21 checkpoint

December 21, 2026. [Security fixes and next prerequisites](../docs/phase0/execution/security-checkpoint.md) extend the [15-item register](../docs/phase0/execution/qualification-followup.md). Four active changes have 20/35 checks verified. Including the archived rg-p0 work gives 29/44 (65.9%). No production gate moved.

- 2.4 and 2.5. [Native-39](../docs/phase0/execution/native-39/REPORT.md) matched eight upstream wheel and source pairs. Keep both zstandard differences, three missing pairs, Ubuntu advisories and delivery review open. [The private pip-free layout](../docs/phase0/execution/image-inventory/without-pip.md) passed static inspection. Compose still references the held original.
- 3.4 and 4.2. [Issuer checks](../docs/phase0/execution/mcp-sessions/times.md) denied 12 requests before dispatch. Offline imports validate before writing. Require reviewed ingress and durable dispatch mapping for further integration.
- Foundation 1.3. Local issuer and CLI fixes passed 102 tests and 41 subtests per OS. The next proof requires reviewed build inputs and successful hosted CI for the submitted revision.

## December 20 baseline

The prior results below are historical. Use the December 21 checkpoint for resumption.

- Start with 2.4 when vendor dispositions, exact wheel build inputs or the reviewed delivery manifest arrive. [Native-38](../docs/phase0/execution/native-38/REPORT.md) corrects the review ZIP. [Image inventory](../docs/phase0/execution/image-inventory/REPORT.md) includes a Requests advisory hold. Keep the historical server, optional extensions and rejected cache case excluded.
- [MCP session ownership](../docs/phase0/execution/mcp-sessions/REPORT.md) and [PostgreSQL contention](../docs/phase0/execution/recovery-multi/CONTENTION.md) passed within synthetic limits. Retain separate grants and unresolved imported reservations. Live ingress and durable multi-dispatch mapping remain open.
- [Foundation 1.3](../openspec/changes/rg-p0-foundation/qualification.md#reviewed-local-build-and-immutability) passed 89 tests and 41 subtests per OS. Exact input acceptance and hosted CI are outstanding. The planning launcher now supports native Windows Codex. Preserve the reference machine, billing, review and owner gates.

## Local CLI

On 20 December 2026 RG-DEV-CLI passed local component verification on Windows and Ubuntu 24.04 under WSL. [Start with the menu](../README.md#start-here) or review [terminal results, screenshots and the recorded session](../openspec/changes/archive/2026-12-20-rg-local-cli/verification.md#live-evidence). The local validator checks format and budget ceilings without executing the request. The CLI change was synced and archived. Production interface acceptance, release and merge remain separate.

## Parallel Phase 0 work

On 20 December 2026 the owner selected the eight visible A choices. [ADR 0015](../docs/adr/0015-phase-zero-qualification.md) extends local engineering. The nine new preparation checks below are verified. All worktree claims are released.

The [execution register](../docs/phase0/execution/parallel-tracks.md) and [ADR 0014](../docs/adr/0014-phase-zero-tracks.md) govern local scheduling. The older entries below are historical checkpoints. Their stop instructions for independent local engineering and preliminary measurements were superseded by owner approval. All production gates remain closed.

| OpenSpec change | Verified | Next boundary |
|---|---:|---|
| rg-p0-tracks | 2/2 | Local graph checked. Keep all production edges. |
| rg-p0-foundation | 5/6 | V1 types and local CI stages passed. Pending review of exact lock and CI result on submitted revision. |
| rg-p0-mixed-retrieval | 3/3 | Explicit ID retrieval and CLI verified with separate grants |
| rg-p0-local | 4/4 | Disposable synthetic journey verified. Browser and agent grants stay separate. |
| rg-p0-platform | 1/3 | Qualify candidates, frozen labels and reference inputs before scoring |
| rg-p0-runtime | 1/3 | Durable transfer and controlled provider comparison |
| rg-p0-deps | 13/23 | All six section 7 checks passed. Original ten acceptance items remain open. |

The verified preliminary RG-EVAL-PLATFORM and RG-EVAL-RUNTIME rows cover only task 1.1. The final comparison tasks remain with RG-P0-PLATFORM and RG-P0-RUNTIME. Component checks cannot promote the production foundation.

On 20 December 2026 the approved private PostgreSQL profile completed [RG-DEV-LOCAL 1.4](../openspec/changes/archive/2026-12-20-rg-p0-local/journey.md). The five full runs covered three modes and three layouts. Three additional live denials stopped disclosure before model dispatch and cleared stale results. At f5c38bd, [private schema tests](../openspec/changes/rg-p0-foundation/export.md#repeatable-component-tests) passed 23 contract and four component cases with full statement and branch coverage. The exporter now detects changes to request field names. Foundation 1.3 remains partial. The local graph and all production dependencies are unchanged.

**Earlier archive checkpoint**. Four completed changes were synced and archived on 20 December 2026, covering 23 tasks. The four active changes have 20 of 35 tasks verified. Start with [rg-p0-deps 2.4](../openspec/changes/rg-p0-deps/tasks.md) and follow its [execution guide](../openspec/changes/rg-p0-deps/execution.md). The nine preparation checks do not grant production acceptance.

- [Foundation](../openspec/changes/rg-p0-foundation/qualification.md) passed local CI commands on Windows and Ubuntu, including 79 tests. The 47 HTTP contract entries and ten tool schemas are proposed operations. Retain 1.3 pending accepted build inputs and CI on the submitted revision. Live backend integration belongs to later tasks. No hosted workflow was triggered.
- [Compose and live staged browser](../docs/phase0/execution/distribution/REPORT.md) and [25 verified layers](../docs/phase0/execution/layers/REPORT.md) advance 2.4 and 2.5. Finalize the exact installer contents, including non-package artifacts, publisher evidence, source delivery and reviewed notices. No approved engine or container run.
- [Worker readiness](../docs/phase0/execution/distribution/worker.md) records the signed guest preflight and missing host prerequisites. Keep production workers, caching and recursion off. The access-token verifier still needs approved issuer configuration and ingress integration.
- [Recovery](../docs/phase0/execution/recovery/REPORT.md) verified a scoped one-way transfer and crash. Preserve unresolved reservations. General joins, multiple ledgers and other version mappings need qualified targets.
- [Draft labels](../docs/phase0/execution/labels/README.md) need independent human review and fresh private families before scoring. The [alternative protocol](../docs/phase0/execution/labels/protocol.md) preserves reference hardware and thresholds. Hosted inference and sign-in remain on hold. Paid spend remains $0.

Consult the [qualification boundary](../docs/phase0/execution/parallel-tracks.md#qualification-boundary) before resuming. Retain the previous UI and database evidence. Entries below are historical.

## December 20, 2026. Paused workflow transfer

[rg-p0-deps](../openspec/changes/rg-p0-deps/tasks.md) remains at **7/17**. New partial evidence for 4.2 is in the [decision trail](../docs/phase0/execution/qualification-55-57.tsv). Preserve all three observations and the previous 38-wheel proof. The extra three wheels came from the existing locked evaluation cache.

- [Handoff-55](../docs/phase0/execution/postgres-handoff-55/REPORT.md) authenticated the synthetic reviewer, replayed one receipt and rolled back two failed completions. Preserve the seven imported reserved units per owner because they have no dispatch IDs.
- [Cutover-56](../docs/phase0/execution/postgres-cutover-56/REPORT.md) recovered two paused LangGraph threads through the PostgreSQL saver after restart. One transfer committed. The other rolled back and resumed in the original graph.
- [Switch-57](../docs/phase0/execution/postgres-switch-57/REPORT.md) observed both lock orders. A waiting worker lost access after transfer. A waiting mover rejected a changed checkpoint after resume. All 36 affected offline checks passed.

The next 4.2 acceptance decision needs actual versioned replacement targets and a contract for pending writes, policy replay and recovery across controller failures. The experiment used a known portable document, one outstanding dispatch and cooperating controllers. It leaves arbitrary graph conversion, same-ID edits, multi-level ledgers and other parents unqualified. The remaining external prerequisites below still apply. No local UI work was eligible. No downstream gate changed.

## December 20, 2026. Runtime inventory, recovery and interrupted workflows

Resume [rg-p0-deps](../openspec/changes/rg-p0-deps/tasks.md) at **7/17**. Of 60 backlog tasks, 12 are done or verified and 48 are blocked. Only RG-P0-DEPS has no blocked predecessor. The [decision trail](../docs/phase0/execution/qualification-48-54.tsv) and [test evidence](../docs/traceability/execution-evidence.md) distinguish the verified experiments from acceptance. Preserve the completed 40/40 local workspace tasks. No UI, application API or deployment changed.

- [MCP-48](../docs/phase0/execution/mcp-48/REPORT.md) tested signed local requests and withdrawal. [Assets-49](../docs/phase0/execution/assets-49/REPORT.md), [49A](../docs/phase0/execution/assets-49a/REPORT.md) and [49B](../docs/phase0/execution/assets-49b/REPORT.md) bind eight assets, embedding metadata, Node and 32 Linux files to development inputs.
- [Recovery-50](../docs/phase0/execution/postgres-recovery-50/REPORT.md) verified WAL recovery of two saved exports. [Contention-51](../docs/phase0/execution/postgres-contention-51/REPORT.md) reproduced an identical approval losing its receipt. Acquire the owner's row lock in a separate statement inside the same transaction. The controller passed all seven overlaps. The original single statement alone remains insufficient.
- [Schema-52](../docs/phase0/execution/schema-52/REPORT.md) preserved both UTF-8 exports. [Migration-53](../docs/phase0/execution/migration-53/REPORT.md) identifies all 60 current parents and dependencies. [Workflow-54](../docs/phase0/execution/workflow-54/REPORT.md) tested FastAPI with the real in-memory LangGraph saver. Only one of five interrupted runs released a result. The database fixture and graph are separate experiments.

### Inputs needed to advance

1. For 2.4 and 2.5, reconcile exact build records, distribution payload, corresponding sources, notices and advisory decisions against [Native-37](../docs/phase0/execution/native-37/REPORT.md). Select exact image layers before 49C. Keep package and historical profile pins intact.
2. For 3.1 and 3.2 preserve the [host rejection](../docs/phase0/execution/containment-scope-06/REPORT.md). Require a permitted test scope and an accepted worker environment. Keep product caching and recursion disabled.
3. For 3.4 and 4.2 obtain selected ingress, issuer lifecycle and replacement inputs for the actual importing parents. Next useful integration needs a reviewed durable replacement contract with authenticated decisions, idempotency receipts, rollback and budget reconciliation. Do not equate sequential resume, a local SQL experiment or archived wheel availability with this integration.
4. For 5.1 keep spending at $0. No account sign-in or model prompt before asset qualification, reconciliation of the previous attempt and actual billing confirmation. For 5.2 the guest has 15.58 GiB. Obtain a qualifying reference Linux host and connection or a reviewed protocol revision.
5. Keep 6.1 and 6.2 pending complete independent acceptance. Do not start platform or runtime trials or open the implementation gate. No release, sync, archive or publication.

## December 20, 2026. PostgreSQL and document portability

[Portability-45](../docs/phase0/execution/postgres-portability-45/REPORT.md) resolves the local host discrepancy for this experiment only. The owner approved a separate reviewed WSL profile. The actual adapter transferred both scoped checkpoints, 128 namespace cases passed and all six shutdown checks passed. Preserve WSL-29 and the Portability-44 rejection. [MCP-46](../docs/phase0/execution/mcp-closure-46/REPORT.md) matched 28 active wheels to their lock entries. [Document-47](../docs/phase0/execution/document-portability-47/REPORT.md) replayed two immutable documents in a separate reader. All 56 combined offline tests passed.

RG-P0-DEPS remains blocked at 7/17. Do not rerun these observations for counts. For 4.2, identify the durable replacement and its recovery, lease and approval semantics before claiming workflow migration. For 3.4 the MCP verifier and ingress contract remain unresolved. The other pending checks still need artifact, containment, platform and owner inputs in [the execution guide](../openspec/changes/rg-p0-deps/execution.md). No new local UI work or production acceptance follows.

## December 20, 2026. Local workspace verified

[RG-EVAL-CW-JOURNEY](../openspec/changes/archive/2026-12-20-nexus-cw-journey/verification.md) completes L1 through L10, 40/40 local tasks. At 215363e, offline Qwen quoted both selected files and the connected browser checked their original locations. Independent first use passed on three layouts. All 239 Nexus tests passed with full coverage. Common Git evidence and exclusions agreed across Chromium, HTTP, MCP and Python. See the [operator guide](../nexus/README.md#first-session-with-two-sources).

No approved local workspace tasks remain. Next is the blocked RG-P0-DEPS checkpoint below. Keep production gates closed. Broader provider and platform support, hosted credentials, privacy qualification, physical device usability and release approval remain separate.

## December 20, 2026. Checkpoint portability

[Portability-44](../docs/phase0/execution/postgres-portability-44/REPORT.md) reached 100% coverage in 38 offline checks on 24fa844. Independent review caught a generated script import error. The corrected harness passed the binding-read regression. The actual PostgreSQL transfer remains unverified. Of 49 host libraries, 23 retain their original hashes and 26 now match the staged replacements. Python also differs from the pinned executable. The approved preflight stopped before mounting or starting PostgreSQL.

RG-P0-DEPS remains 7/17. Resume 4.2 only with matching isolated inputs or an independently reviewed and owner-approved new profile. Preserve the old manifest, lab and prior test evidence. Native build records, installer content, model and runtime qualification, containment, compatibility, replacement and reference-host evidence remain outstanding.

## December 20, 2026. Joint workspace evaluation

RG-EVAL-CW-JOURNEY starts from a7b0eef with L6 and L9 verified. Owner approval covers combining one explicitly selected Git file and one folder file in a single reviewed local Qwen turn. Codex owns authorization, retrieval, live verification and integration. The UI and parity probes have separate worktrees. Keep production gates and agent contracts unchanged. Independent work on RG-P0-DEPS 4.2 is limited to synthetic checkpoint portability in the approved disposable environment.

## December 19, 2026. Resume after local chat verification

[RG-EVAL-CW-CHAT](../openspec/changes/archive/2026-12-20-nexus-cw-chat/verification.md) passed all four tasks at 6bbf3f7. Local progress is 36/40. [Run a README chat](../README.md#ask-about-a-readme). The monitored session used a single selected source with pinned offline Qwen. All 230 tests and 43 agent parity cases passed.

Next is [RG-EVAL-CW-JOURNEY 1.1](../openspec/changes/archive/2026-12-20-nexus-cw-journey/tasks.md). L6 and L9 are verified. The [design](../openspec/changes/archive/2026-12-20-nexus-cw-journey/design.md) awaits owner approval to select a Git and folder file together for a reviewed turn and test first use and common Git parity. No hosted disclosure or production gate changed. RG-P0-DEPS remains at 7/17 with the TLS-43 checkpoint.

## December 19, 2026. RG-EVAL-CW-CHAT

Started at ff9fc07 after verified import, retrieval, budget and model tasks. Owner approval covers local Qwen and the session-only chat API. Codex owns integration and source authorization. Separate worktrees cover the UI, turn planning and live probe. Keep the offline tab separate. Verify disclosure, revocation, budget, citation checks, explicit retry and offline recovery.

## December 19, 2026. Resume after local model verification

[RG-EVAL-CW-MODELS](../openspec/changes/archive/2026-12-20-nexus-cw-models/verification.md) passed all four tasks at e8ea143. Local progress is 32/40. The owner separately approved RG-EVAL-CW-CHAT for a fresh import, evidence links, bounded session history, Stop and Retry using only local Qwen. No hosted requests, persistent chat storage or production acceptance. The independent journey review remains downstream.

## December 19, 2026. Local generator evaluation

Started RG-EVAL-CW-MODELS at b02f3ca. Approved portable llama.cpp CPU with Qwen2.5-0.5B-Instruct Q4_K_M for local synthetic connection tests. The bridge is verified. Codex owns session, adapter, evidence and live checks, with a separate rg7-ui worktree for controls. No grant for sending project content.

## December 19, 2026. Resume after local source verification

[RG-EVAL-CW-SOURCES](../openspec/changes/archive/2026-12-20-nexus-cw-sources/verification.md) passed all four tasks on b32d365. Local workspace progress is 28/40. [Run the folder and checkout example](../README.md#search-a-folder-or-a-whole-git-checkout). Keep the local revision in memory and the existing indexed agent catalog separate.

Next is [RG-EVAL-CW-MODELS 1.1](../openspec/changes/archive/2026-12-20-nexus-cw-models/tasks.md). The bridge prerequisite passed. Wait for explicit runtime, model, license, adapter and download approval before implementation. Chat and the complete journey depend on it. The production gates and Phase 0 inputs below are unchanged.

## December 19, 2026. RG-EVAL-CW-SOURCES

Started 21:13 EST at 5830cfe after the verified bridge. The owner approved local read-only Git and folder connectors, the workspace API, versioned grants and a private batched index. Codex owns integration, session and index state, browser probes, documentation, traceability and OpenSpec. Separate Codex worktrees cover workspace UI and UI tests (rg6-ui), discovery and exclusions (rg6-scan), and section ranking and evidence (rg6-rank). Verify last-batch access, safe refresh, withdrawal, large files and CW-08 before completion. Preserve existing query limits and production gates.

## December 19, 2026. Resume after bridge and TLS verification

[RG-EVAL-CW-BRIDGE](../openspec/changes/archive/2026-12-20-nexus-cw-bridge/verification.md) passed all four component tasks at 3272c62 with e8b848a keyboard and pointer checks. Local workspace progress is 24/40. Use the [launch guide](../README.md#search-a-git-snapshot-in-the-browser). The next independent decisions are L6 local Git/folder connector, API and index approval and L7 specific local generator, license and adapter approval. Neither follows automatically from the single-catalog approval. Chat and the complete journey remain downstream.

[RG-P0-DEPS 3.3](../docs/traceability/execution-evidence.md#postgresql-dependency-verification-december-19) passed the approved dependency cases with [TLS-43](../docs/phase0/execution/postgres-tls-43/REPORT.md), reaching 7/17. Retain the adverse findings and all production gates. The next dependency work needs exact bundled artifact provenance and notices, frozen asset selections, approved containment and framework inputs, replacement fixtures, model authorization or the reference host. No existing WSL profile or installed package changed. Do not replay verified cases to substitute for missing inputs.

## December 19, 2026. Connected workspace and isolated database checks

At 18:11 EST on 749a11c the owner approved RG-EVAL-CW-BRIDGE for a separate loopback API with exact Host and Origin, expiring sessions and one read-only Git grant. Codex owns nexus, the bridge OpenSpec change, docs and shared task records. RG-EVAL-CW-PRIVACY is verified. Check denial, close and revoke, live citation access and the unchanged offline and agent surfaces.

At 18:13 EST the frontend worker owns nexus/workspace.html, workspace.mjs, workspace.css and tests/workspace.test.mjs in a separate worktree for the same bridge claim.

Separately approved RG-P0-PG-TLS-43 under RG-P0-DEPS 3.3 for disposable network-isolated loopback authentication and TLS checks using synthetic material only. The Codex database worker owns evaluation/dependencies/postgres_controls and docs/phase0/execution/postgres-tls-43 in a separate worktree. Preserve installed packages, existing WSL profile and production gates.

## December 19, 2026. Scoped cancellation on a pooled backend

RG-P0-PG-CANCEL-42 started at 18:02 EST on 3ed9c5a. Codex owns the cancellation checks in evaluation/dependencies/postgres_controls, docs/phase0/execution/postgres-cancel-42 and related evidence links. This bounded part of RG-P0-DEPS 3.3 follows 1.1, Native-34, Roles-38 and Callers-40 for CORE-009, CORE-011, CORE-012 and HUB-024. Observe the scoped read blocked on the test table, cancel and require a clean unscoped checkout and a permitted sibling read on the same backend. Keep the private socket, pinned libraries and authorization design unchanged.

[Cancel-42](../docs/phase0/execution/postgres-cancel-42/REPORT.md) passed live on PostgreSQL 16.16 and passed 28 offline checks and independent review. The original lab and host hashes matched after shutdown. Task 3.3 remains open at 6/17 pending a separately authorized authentication and encrypted transport fixture. The workspace remains at 20/40 pending [bridge approval](../openspec/changes/archive/2026-12-20-nexus-cw-bridge/design.md). Do not rerun these completed checks as a substitute for either approval.

## December 19, 2026. PostgreSQL checkpoint dependency reconciliation

RG-P0-PG-CLOSURE-41 started at 17:26 EST on 35f12bf. Codex owns evaluation/dependencies/postgres_controls/test_checkpoint_profile.py, docs/phase0/execution/postgres-closure-41 and linked tracking entries. Under RG-P0-DEPS 3.4 after 1.1, compare the Checkpoint-39 selection and all reachable adapter wheels against the verified Native-33 profile for CORE-009, CORE-011, CORE-012 and HUB-024. Check negative cases without installing or loading any candidate.

[Closure-41](../docs/phase0/execution/postgres-closure-41/REPORT.md) matched all 38 archived wheels, the active dependency graph and four client versions. All 23 offline tests and independent review passed. Task 3.4 stays open for unresolved compatibility checks. No production gate changed. The [workspace bridge](../openspec/changes/archive/2026-12-20-nexus-cw-bridge/tasks.md) still needs explicit authorization for its API and session design.

## December 19, 2026. PostgreSQL caller authorization

RG-P0-PG-CALLERS-40 started at 17:20 EST on 3dec264. Codex owns the new caller fixture and tests in evaluation/dependencies/postgres_controls, docs/phase0/execution/postgres-callers-40 and the matching traceability entries. This bounded part of RG-P0-DEPS 3.3 follows 1.1, Native-34 and Roles-38 for CORE-009, CORE-011, CORE-012 and HUB-024. Check synthetic caller grants before checkout, dispatch and release on the disposable private socket. Require scoped results and cleared roles after commit and rollback. Preserve the pinned driver, installed packages and all authentication and transport gates.

[Callers-40](../docs/phase0/execution/postgres-callers-40/REPORT.md) passed eight live cases, 33 offline tests and independent receipt review. Approval for an authenticated transport fixture is still needed before changing authentication or network boundaries. Task 3.3 stays open at 6/17. The local workspace remains at 20/40 pending bridge approval.

## December 19, 2026. Local implementation

Verified import, privacy, packing and retrieval at f7e1260 and the [turn budget](../openspec/changes/archive/2026-12-19-nexus-cw-budget/verification.md) at 8c5d154. Five local components have independent review and live evidence. OpenSpec progress is 20 of 40 tasks. Production gates remain unchanged.

Resume with `$poteto-mode $openspec-apply-change nexus-cw-bridge` after explicit approval of the [connected interface and session](../openspec/changes/archive/2026-12-20-nexus-cw-bridge/design.md). Keep the static UI offline. Sources require connector and format approval. Models require a runtime and generator decision. Chat waits for the model and the integrated journey waits for chat and sources. No connected or hosted calls were enabled.

Started from 0a6b2b6. Codex owns RG-EVAL-CW-IMPORT and integration. Isolated worktrees own PRIVACY, PACKING and RETRIEVAL for their listed Nexus modules and tests. The execution request approves the local roadmap within existing boundaries. API, model, credential and schema decisions remain separate.

## December 19, 2026. Local workspace scheduling

The [roadmap](../docs/requirements/context-workspace/ROADMAP.md) adds ten proposed evaluation changes with 40 unchecked OpenSpec tasks. Import, privacy, packing and retrieval have their architecture prerequisite satisfied. They remain planned pending scope confirmation. The other six depend on local results. Start with `nexus-cw-import`. Keep the existing production tasks and gates in force. This is a planning handoff, with no new runtime or production approval.

## December 19, 2026. Proposed context workspace

The [workspace PRD](../docs/requirements/context-workspace/PRD.md) adds eight proposed P1 requirements and eight blocked delivery tasks, starting with RG-CW-REVIEW. The two baseline PRDs remain unchanged. The [local browser trial](../docs/requirements/context-workspace/evidence/README.md) reproduces the deselected-source import error and tests an isolated preview. It changes no application code. CW-01 through CW-08 remain open.

## December 19, 2026. Nexus local semantic retrieval

RG-EVAL-NEXUS-SEMANTIC adds [optional local hybrid search](../README.md#search-by-meaning) over private indexed Git catalogs. Operators opt into vectors and callers opt into hybrid ranking. The [verification record](../openspec/changes/archive/2026-12-19-nexus-semantic-retrieval/verification.md) covers model integrity, grant checks, keyword fallback and evidence parity. Retrieval quality across languages and representative workloads remains unmeasured.

## December 19, 2026. Nexus repository search

RG-EVAL-NEXUS-SEARCH adds [explicit repository-wide keyword search](../README.md#search-without-picking-files). MCP, HTTP and Python accept `scope: "repository"` on an approved indexed Git catalog. The [verification record](../openspec/changes/archive/2026-12-19-nexus-repository-search/verification.md) covers the 21st source, Git integrity, revocation and a 40-file checkout. Exact matches and syntax navigation still require file IDs. Production prerequisites remain open.

## December 19, 2026. Nexus incremental indexing

RG-EVAL-NEXUS-INDEX adds [persistent keyword counts for pinned Git files](../openspec/changes/archive/2026-12-19-nexus-incremental-indexing/verification.md). The [operator walkthrough](../README.md#index-a-larger-git-project) built 40 entries, queried one source and reused all 40 on a repeat run. Indexed catalogs allow up to 128 Git files. Queries still require 1–20 explicit IDs. Withdraw active grants before refreshing revoked sources. Release prerequisites remain open.

## December 19, 2026. Nexus repository onboarding

RG-EVAL-NEXUS-ONBOARD adds [operator-reviewed Git catalogs](../openspec/changes/archive/2026-12-19-nexus-repository-onboarding/verification.md). An explicit checkout and path selection produce a preview. A full commit and new output path create a grant for MCP, HTTP and Python. All three rejected excluded sources after branch movement.

The owner opened the approval gate for production work and authorized pushes to this repository's working branch for the rest of the project. Release still depends on [empirical prerequisites](../openspec/changes/rg-p0-deps/tasks.md), including native notices, worker isolation and PostgreSQL qualification, and the [release checks](../DEFINITION_OF_DONE.md). No deployment or publication was performed.

## December 19, 2026. Nexus code navigation

RG-EVAL-NEXUS-NAV verified [local syntax navigation](../openspec/changes/archive/2026-12-19-nexus-code-navigation/verification.md) for named declarations, direct calls and other bare-name reads in pinned JavaScript and Python files. The three clients agreed on 25 scenarios. Production gates remain unchanged.

## December 19, 2026. Nexus repository lookup

RG-EVAL-NEXUS-GIT verified [commit-pinned lookup](../openspec/changes/archive/2026-12-19-nexus-repository-lookup/verification.md) through MCP, HTTP and Python. An approved file retained its original bytes after the branch advanced and the checkout changed. A mixed selection with a missing commit returned no partial results. Production gates remain closed.

## December 18, 2026. Nexus exact lookup

RG-EVAL-NEXUS-EXACT verified [local exact search](../openspec/changes/archive/2026-12-19-nexus-exact-lookup/verification.md) through MCP, HTTP, Python and the browser. The sample query `missing_ids` now returns no evidence. Ordinary RAGFlow keyword results are unchanged. Production gate states are unchanged.

## December 18, 2026. Nexus agent evaluation

RG-EVAL-NEXUS-AGENTS verified [local query parity](../openspec/changes/archive/2026-12-19-nexus-agent-eval/verification.md) over MCP stdio, HTTP and Python. The read-only prototype uses the existing lexical engine and operator-selected files. No production or Phase 0 gate changes.

## December 18, 2026. PostgreSQL checkpoint recovery

[Checkpoint-39](../docs/phase0/execution/postgres-checkpoint-39/REPORT.md) verified two owners recovered committed state after reconnect. Rolled-back and foreign rows were absent from all three tables for each reader. Task 3.3 remains open for caller authorization, authentication and encrypted transport. Progress remains 6/17.

## December 18, 2026. Pooled role visibility

[Roles-38](../docs/phase0/execution/postgres-roles-38/REPORT.md) observed five checkouts on one backend. Both scoped reads returned the intended row. Unscoped reads returned none before role selection and after commit and rollback. Task 3.3 remains open for authorization, authentication, encrypted transport and checkpoint recovery. Progress remains 6/17.

## December 18, 2026. Native wheel publication signatures

[Native-37](../docs/phase0/execution/native-37/REPORT.md) verifies eight wheel and source publication pairs. Four pairs returned HTTP 404. Task 2.4 remains open for linked build evidence, advisory dispositions and bundle delivery. Progress remains 6/17.

## December 18, 2026. Native source correspondence

[Native-36](../docs/phase0/execution/native-36/REPORT.md) matches 44 Ubuntu and PGDG package records to 36 source versions and 120 verified files. Task 2.4 remains open for wheel build evidence, advisory applicability and final bundle delivery checks. Progress remains 6/17.

## December 18, 2026. Bundled source notices

[Native-35](../docs/phase0/execution/native-35/REPORT.md) reproduces 414 source notice paths with 128 distinct contents. Task 2.4 awaits exact linked build records, final payload and corresponding-source review, and advisory dispositions. Progress remains 6/17.

## December 18, 2026. Isolated native runtime

[Native-34](../docs/phase0/execution/native-34/REPORT.md) verified 49 library loads, including 26 temporary replacements. PostgreSQL mapped 41 inventoried libraries. The bundled notice review covers 104 component records. Pop is historical only. Task 2.4 remains open for advisory applicability, linked build evidence and redistribution obligations. Progress remains 6/17.

## December 18, 2026. Native dependency review

[Native-33](../docs/phase0/execution/native-33/REPORT.md) verifies the current static native inventory and stages 18 replacement archives separately from historical LLVM 17. The corrected wheel notice count is 74 files. No installation or activation occurred. Task 2.4 remains pending on derivative provenance, binary applicability, distribution obligations and runtime evidence. Progress remains 6/17.

## December 18, 2026. Active Python inventory

[Inventory-32](../docs/phase0/execution/postgres-inventory-32/REPORT.md) verifies 60 wheels and 121 dependency edges. Native and vendored review and exact runtime, image and model inputs remain open. OpenSpec rg-p0-deps stays at 6/17.

## December 18, 2026. Runnable local Nexus evaluation

Run `node nexus/start.mjs`. The [verification record](../openspec/changes/archive/2026-12-19-nexus-workspace/verification.md) covers client-side extraction, Studio, knowledge exploration and execution history. [Remaining dependency tasks](../openspec/changes/rg-p0-deps/execution.md) retain their production gates. RG-P0-UI and RG-GATE-IMPLEMENT remain pending.

## December 18, 2026. Async index selection

[ADR 0010](../docs/adr/0010-async-hnsw.md) selects direct async HNSW for evaluation. The full matrix remains in place. Task 3.3 stays open at 6/17 pending the remaining PostgreSQL contracts.

## December 18, 2026. PostgreSQL case review

[Dispositions-30](../docs/phase0/execution/postgres-dispositions-30/REPORT.md) maps four driver failures to tested controls. Three direct index cases passed. Direct async flat remains excluded and the separate handoff is experimental. Task 3.3 remains open at 6/17.

## December 18, 2026. Dedicated WSL2 profile

[WSL-29](../docs/phase0/execution/postgres-wsl-29/REPORT.md) supersedes the local preflight blocker below with a separate verified profile. All three preflights passed. Live observations matched 13 driver cases, 128 namespace cases and six interruption checks. Four index cases passed. Direct async flat setup still fails. OpenSpec 3.3 remains pending at 6/17.

## December 18, 2026. PostgreSQL Linux preflight

[WSL-28](../docs/phase0/execution/postgres-wsl-28/REPORT.md) passed 116 offline tests including the 62-test index suite. Both native preflights rejected WSL's interpreter digest. The live matrix and signal checks remain blocked. OpenSpec 3.3 stays pending at 6/17.

## December 18, 2026. PostgreSQL-only storage

[ADR 0009](../docs/adr/0009-postgresql-only.md) supersedes the sqlite-vec distribution work below. [Verification](../docs/phase0/execution/postgres-only-27/REPORT.md) confirmed 60 retained pins and 20 offline PostgreSQL tests. Task 2.3 closed by exclusion, with no license clearance. Progress is 6/17. Keep DSPy evaluation separate. Live PostgreSQL qualification and overall dependency acceptance remain pending.

## December 18, 2026. sqlite-vec provenance

[RG-P0-DEPS-SQLITE-PROVENANCE-26](../docs/phase0/execution/sqlite-provenance-26/REPORT.md) records the generator owner's licensing statement and a verified npm attestation for an archive containing identical native bytes. The Python wheel remains outside the signed subject. The distribution hold and task 2.3 remain open at 5/17.

## December 18, 2026. sqlite-vec installable software

[RG-P0-DEPS-SQLITE-INSTALLABLE-25](../docs/phase0/execution/sqlite-installable-25/REPORT.md) records an independent recommendation to hold redistribution. Two native tables matched cited sources. The four proposed notice files passed offline staging. Generated-output rights, native inventory, build provenance, licensing and packaging decisions and actual installer verification remain open. Task 2.3 stays unchecked at 5/17 overall.

## December 18, 2026. DSPy cache coverage

[RG-P0-DEPS-CACHE-24](../docs/phase0/execution/cache-24/REPORT.md) binds all 268 DSPy Python members to historical LM test evidence. Embedding and ColBERT decorators, memory file operations and interpreter storage remain unqualified. Task 3.1 stays open. Product caching and recursion remain disabled. Progress remains 5/17.

## December 17, 2026. Optional PostgreSQL JIT

[RG-P0-LLVM-23](../docs/phase0/execution/llvm-23/REPORT.md) verifies a signed LLVM 19 archive matching the PGDG 16.16 module's declared dependency. Historical LLVM 17 remains unidentified. JIT stays off. Task 2.4 remains open pending native notice, advisory and host evidence. Progress remains 5/17.

## December 17, 2026. PostgreSQL server disposition

[RG-P0-PG-CVE-22](../docs/phase0/execution/postgres-cve-22/REPORT.md) supersedes earlier advisory notes. The signed Ubuntu index identifies the exact historical 16.15 server as affected by CVE-2026-6460. Live evaluation now rejects it and requires the existing PGDG 16.16 profile. OpenSpec 2.2 is resolved by rejection. Progress is 5/17. The Linux native suites, task 3.3, overall dependency acceptance and downstream gates remain pending.

## Historical execution notes

Updated 2026-12-05 America/New_York / UTC. Current phase: **Phase 0 empirical qualification — blocked, not complete.** Architecture approval remains recorded in [the approval record](../docs/phase0/execution/architecture-approval.json). RG-P0-DEPS has additional partial observed evidence. RG-P0-PLATFORM and RG-P0-RUNTIME are dependency-blocked; RG-GATE-IMPLEMENT remains closed.

## Current owner decisions

OpenAI API access is available, with **$0 evaluation spending**. Paid model and embedding calls remain disabled. The lead selected the development host for local checks as delegated; no gaming-PC access is assumed. This host has 12 CPUs and 14.93 GiB RAM, below the approved 8 vCPU / 32 GiB reference benchmark. No reference target changed.

The owner selected **ChatGPT Pro OAuth for local evaluation** and deferred provider `max_output_tokens` testing on that route. Paid spending stays at $0. The issuer-compatible evaluator passes 54 OAuth tests and seven memory tests from repository paths. The fresh live run completed authorization and catalog checks, selected `gpt-6.2-sol`, and confirmed revocation cleanup. Token, catalog and revocation returned HTTP 200. It made zero model requests. [The receipt](../docs/phase0/execution/resume-05/oauth-authorized-outcome.json) records this bounded success. The owner explicitly has not verified plan-only billing or disabled paid-credit overage, so inference remains blocked. Follow [current task state](../docs/phase0/execution/oauth-04/task.json).

The owner also requires an admin-configurable spending limit and data encryption at rest and in transit. [Owner decisions](../docs/phase0/execution/resume-02/owner-decisions.md) records these directions and affected requirements. Contract/ADR and acceptance details must be made explicit before production; the PRD snapshots remain preserved.

## Completed bounded work

- Recovered approved architecture, task graph, manifests and both PRDs. Planning checks preserve all 170 requirement records and 42 tasks and reject eight negative mutations.
- Installed the unchanged hash-locked 71-package candidate environment into a disposable directory; consistency check passed. All 71 selected wheels pass byte, identity, WHEEL and RECORD checks. Embedded licenses/notices were collected, with sqlite-vec's missing wheel notices still unresolved. Exact source-license correspondence is supplemental evidence, not adoption approval.
- Ran actual PostgreSQL namespace controls: 128 tests, 62 assertion failures on adapter 3.1.1 and all 128 passing on 3.1.3. No errors/skips. Independent samples reproduced the defect and fix. The owned Unix-socket-only test server is stopped.
- Ran seven actual DSPy cache/serializer scenarios with synthetic engines and no provider calls. Default and late-disable controls demonstrate real cache activity; disabled sync/async/concurrent paths and serializer controls pass. Independent rerun reproduced the expected outcomes. DiskCache and OS containment gates remain unresolved.
- Integrated behavioral evidence helpers and corrected three independently found defects. Wheel tests pass 13 cases; cache guard checks pass 15; trace checker passes 16; 20 safeguard mutations are detected; license verifier passes 12. Existing SQLite 128-case and MCP nine-subcase controls retain expected outcomes in the full environment.
- Secret scans retained eight worktree and three local-history candidates. Independent triage verified all as hashes or a public example, with no reported real credential or rule suppression.

The lead owns all repository integration. Native specialists used non-overlapping temporary directories, with at most four concurrent agents including the lead. Pstack drove the work and installed gstack skills supplied independent engineering-plan review and test audit. [The continuation report](../docs/phase0/execution/resume-02/REPORT.md) records scope, actual evidence, corrections and limits. [The reproduction guide](../evaluation/dependencies/RESUME-02.md), [traceability ledger](../docs/traceability/execution-evidence.md) and [decision trail](../docs/phase0/decisions.tsv) are repository-owned recovery artifacts.

## Blockers and remaining work

1. DiskCache advisory reachability outside the measured response-cache paths, real worker OS containment and runtime assets remain unqualified. No waiver is granted; optional recursion and product caching remain disabled.
2. Complete native/vendored/model/image licenses, notices, SBOM and security scans remain open. The artifact inventory is not a complete product SBOM or legal approval.
3. Remaining exact PostgreSQL driver/pool/index and broader integration/replacement checks are engineering work, not completed by the namespace matrix.
4. A common frozen model/embedding/corpus configuration is needed for real platform/runtime trials. It must respect the $0 evaluation cap; no-cost local choices still require exact artifact/license/hardware qualification.
5. The current host cannot meet the reference memory requirement. A qualifying host or explicitly approved protocol revision is needed for reference acceptance. The gaming PC's specifications and connection method are unknown.

These are incomplete qualification/security gates. No production requirement is marked implemented and no benchmark score is claimed. Further production work cannot proceed through RG-GATE-IMPLEMENT.

## Recovery order

1. Read AGENTS.md, both PRDs, architecture/plan/DoD/security, RTM, current backlog/dependencies and this status. Inspect Git state without discarding existing changes. This continuation most recently observed external HEAD `8037ca7`; the lead did not create that commit. Earlier recovery HEAD and untracked-file notes describe historical starting states.
2. Read the [continuation report](../docs/phase0/execution/resume-02/REPORT.md), [owner decisions](../docs/phase0/execution/resume-02/owner-decisions.md) and [integration map](../docs/phase0/execution/resume-02/integration-map.json). Verify the final handoff manifest. Historical manifests are immutable snapshots, not assertions that later edited files still match.
3. Resume RG-P0-DEPS with exact runtime-asset/containment qualification and remaining dependency closure. Preserve the zero-spend decision and security gates. Use the durable test sources, not undocumented temporary state.
   The scoped OAuth continuation is [RG-P0-OAUTH-04](../docs/phase0/execution/oauth-04/task.json). Reconcile the latest successful receipt before another browser handoff. The latest attempt is stopped and revoked. Live identity/grants/catalog are observed; billing, inference, dependency and production acceptance remain open.
4. Once RG-P0-DEPS is actually accepted, run RG-P0-PLATFORM and RG-P0-RUNTIME against identical frozen fixtures on a suitable host. Record measured results and independent review.
5. Stop at RG-GATE-IMPLEMENT for explicit acceptance of the empirical decisions. Then incorporate the budget-UI and encryption intake through reviewed contracts/requirements before implementation.

Historical runs used disposable environments under `/tmp/raggard-execution` and `/tmp/raggard-resume-02`. The current OpenSpec recovery found all 74 selected payload paths and four environment paths absent; earlier retention statements are historical. No real credential, application implementation, automatic framework upgrade, remote push, merge, deployment or publication occurred.

## Latest continuation RG-P0-DEPS-RESUME-05

The lead owns repository integration. Pstack poteto-mode invocation is confirmed by the host-delivered skill block, separately from installed files and the enabled plugin setting. The approved architecture and 15 ADR/contract hashes match. Planning verification passes all 170 requirements, 42 tasks and eight negative controls. No product requirement is marked implemented.

The independently replayed native inventory collector is integrated. Its 24 repository-path tests pass. The collection covers three native archives and 71 wheels, with 134 ELF records and 119 notices. Thirteen unresolved inventory records remain. The Python-only CycloneDX export validates, and independent review verifies all 71 identities, wheel hashes and 132 package dependency edges. Complete native, vendored, model, runtime and image closure remains open.

PostgreSQL qualification tools are integrated. Independent review reproduced and closed three verifier defects in manifest trust, SIGTERM cleanup and nonregular loader-file inventory. All 19 repository-path tests pass. The retained actual driver/pool observations remain partial evidence, including reproduced upstream defects. Owned servers are stopped.

Cache qualification tools are integrated. Ten harmless real-cache cases and namespace controls were independently replayed. A named-cache serializer fallback executes the fixed print canary. No selected DSPy caller is established. Actual workers report Seccomp=0, so no syscall-policy or production containment acceptance is claimed. Review closed a setup-failure exit-code mismatch. All 18 repository-path tests pass.

RG-P0-OAUTH-ISSUER-05 is integrated after clean independent review and 54 OAuth plus seven memory repository-path tests. Its fresh live authorization/catalog attempt completed with cleanup confirmed. No listener remains active. Billing confirmation blocks the next inference test. No callback values belong in repository evidence.

Current evidence and ownership are in [the run plan](../docs/phase0/execution/resume-05/plan.md), [unit states](../docs/phase0/execution/resume-05/units.json), [dependency review](../docs/phase0/execution/resume-05/dependency-review/review.md) and [OAuth diagnosis](../docs/phase0/execution/resume-05/oauth-diagnosis.md). The run began at HEAD eeee78b. HEAD later advanced externally to 4e725ba and then 8037ca7; the lead preserved both and made no commit. Historical manifests remain immutable snapshots.

Native advisory evidence is now retained under [resume-05/native-advisories](../docs/phase0/execution/resume-05/native-advisories/REPORT.md). Independent review verified 65 manifest entries and six reproduced outputs. The 30 distinct below-boundary CVEs are package-predicate candidates, not confirmed runtime vulnerabilities. Binary/architecture caveats, public-source conflicts and PostgreSQL patch applicability remain unresolved. A scoped scan of the 66 retained files including the manifest found zero secret candidates.

The serialized-key follow-up was blocked by the native host safety filter before any implementation or experiment. [The host rejection record](../docs/phase0/execution/resume-05/cache-keys-host-block.json) preserves that boundary. No alternate-tool retry occurred. The [exact PostgreSQL patch check](../docs/phase0/execution/resume-05/native-disposition-06/REPORT.md) also remains unresolved after independent evidence review. No fix-to-retained-binary provenance was established. This continuation stops at that security/dependency gate and the existing human/environment prerequisites; unfinished engineering remains explicit. The [final independent audit](../docs/phase0/execution/resume-05/trail-review/final/REPORT.md) has no unresolved evidence/status finding; security and owner prerequisites remain blocked. Follow [the persisted handoff state](../docs/phase0/execution/resume-05/handoff-state.json).

## OpenSpec representation of RG-P0-DEPS

The owner selected preparation of the `rg-p0-deps` change. Its [proposal](../openspec/changes/rg-p0-deps/proposal.md), [design](../openspec/changes/rg-p0-deps/design.md), [specification](../openspec/changes/rg-p0-deps/specs/dependency-qualification/spec.md) and [checklist](../openspec/changes/rg-p0-deps/tasks.md) passed strict OpenSpec validation and independent preparation review. At preparation, OpenSpec reported 0 of 17 qualification tasks complete. Artifact readiness does not change the canonical blocked state or grant any approval. Pstack remains the implementation methodology. The existing billing prerequisite applies before both another sign-in and a model prompt. [Preparation evidence](../docs/phase0/execution/openspec-rg-p0-deps-01.json) records exact results.

## Latest OpenSpec application

The lead owns `openspec/changes/rg-p0-deps/tasks.md`, `docs/phase0/execution/openspec-apply-01/` and the canonical evidence/status updates for task 1.1. Work began 2026-12-06T03:02:09.212289+00:00. Native reviewers are read-only. RG-P0-DEPS remains blocked pending qualification; no approval gate changes.

The application is paused at task 2.2, with **3/17 tasks complete**. Tasks 1.1 (baseline), 2.1 (asset coverage) and 5.3 (budget/encryption intake) passed independent review. The [current report](../docs/phase0/execution/openspec-apply-01/REPORT.md) and [task state](../docs/phase0/execution/openspec-apply-01/task.json) supersede earlier active-work notes. Current HEAD is `5e4d48d796abc7f96cec3a1c38da986b523edd7f`; the lead created no commit.

All 336 integrated hashes match. The missing 74 payloads and four environments must be restored with exact hash verification before dependent experiments. Ubuntu still lists the retained PostgreSQL branch as Needs evaluation for CVE-2026-6460; exact-artifact fix applicability remains unresolved. No replacement, upgrade or waiver is approved. Other checklist work remains pending; this pause does not claim all independent engineering is finished. Paid calls and new sign-in remain blocked pending billing confirmation. RG-P0-DEPS, downstream qualification and implementation gates remain blocked.

The [renewed task 2.2 recheck](../docs/phase0/execution/openspec-apply-02/REPORT.md) observes unchanged primary-source disposition and preserves 3/17 progress. No further task completed. Resume this inquiry when authoritative fix evidence changes or a separate baseline decision is approved; repeated unchanged metadata polling is not useful.

## Authorized local PostgreSQL evaluation

The owner authorized a local PostgreSQL installation. Lead-owned [RG-P0-PG-LOCAL-01](../docs/phase0/execution/postgres-local-01/task.json) evaluates a patched official candidate in an isolated local prefix. Existing16.15 evidence and blocked disposition are preserved. No production adoption or task2.2 completion is inferred.

The local PostgreSQL 16.16 direct-binary installation now passes its [final smoke run](../docs/phase0/execution/postgres-local-01/smoke-03/result.json), including peer denial, restart persistence and owned shutdown. It remains installed in ignored `.local/postgresql-16.16/`; no server remains running. The full [installation report](../docs/phase0/execution/postgres-local-01/REPORT.md) preserves package authentication and limits. OpenSpec remains 3/17; old 16.15 task 2.2 disposition, full 16.16 qualification and downstream gates are still pending. [ADR 0008](../docs/adr/0008-postgresql-local-evaluation.md) is proposed for the evaluation baseline, not production acceptance.

## Active independent maintenance work

The lead resumes OpenSpec task4.1 under [RG-OPSX-DEPS-MAINT-02](../docs/phase0/execution/maintenance-02/task.json). Native research specialists are read-only; lead owns repository integration. The checklist permits this independent research while2.2 remains pending. No new approval or acceptance is inferred.

## Current maintenance update and notice work

Task4.1 passed independent substantive review in [maintenance-02](../docs/phase0/execution/maintenance-02/REPORT.md). OpenSpec now reports **4/17 complete** (1.1,2.1,4.1,5.3). All71 Python pins have dated release/upstream observations;40/62 upstream groups have located policy text. Six inactivity indicators require replacement review or an evidenced exemption; none was granted. Migration costs are estimates and task4.2 rehearsals remain unexecuted. Native/vendor gaps and dependency adoption remain blocked.

The lead continues independent task2.3 in [sqlite-notice-04](../docs/phase0/execution/sqlite-notice-04/task.json). A single exact wheel was restored under a new temporary verification directory; this does not restore the historical74-payload environment. Its source/release byte verification and12 verifier cases pass. Missing embedded notices and owner distribution decisions remain unresolved. No package is installed or executed.

The [sqlite-vec notice proposal](../docs/phase0/execution/sqlite-notice-04/REPORT.md) now passes independent technical and final proposal review. Task2.3 remains blocked: embedded notices are absent; generated/native licensing scope, recipient delivery and the owner distribution decision remain unresolved. Both exact source license texts are preserved without an inferred OR/AND election. The owner has been asked for distribution intent; no publication or dependency adoption is authorized.

The [compatibility reconciliation](../docs/phase0/execution/compatibility-04/REPORT.md) preserves historical MCP/DSPy/LangGraph evidence and separates optional Singer/Graphiti paths. Three fixture hashes and six historical log hashes match; both selected store matrices already include24 passing NUL-label cases. Task3.4 remains pending for missing real-adapter cases and exact execution inputs. No historical behavior was rerun or relabeled new.

Final independent review passed the partial compatibility reconciliation with no material findings. [The handoff](../docs/phase0/execution/maintenance-02/handoff.json) records4/17 progress, completed4.1, pending2.3/3.4 and concrete next actions. Strict OpenSpec and planning validation pass. This pause at the distribution decision does not claim all independent engineering is exhausted.

## Active generated-wrapper provenance investigation

The lead resumes independent task2.3 evidence work in [sqlite-provenance-05](../docs/phase0/execution/sqlite-provenance-05/task.json). Distribution intent remains unanswered. A native specialist traces the generated initializer without executing upstream code; the lead owns repository integration. OpenSpec remains4/17 and no acceptance gate changes.

## Current wrapper provenance result

[sqlite-provenance-05](../docs/phase0/execution/sqlite-provenance-05/REPORT.md) establishes exact template correspondence for the generated501-byte prefix and complete1905-byte initializer. The exact sqlite-vec configuration declares `MIT OR Apache`, which resolves the prior source-level choice uncertainty. Generator/output licensing scope and historical executable identity remain unverified. Missing wheel notices, native closure, recipient delivery and owner distribution intent remain open. Task2.3 stays pending and OpenSpec remains4/17. Source retrievals date to December6; offline hardening continued December13.

[containment-scope-06](../docs/phase0/execution/containment-scope-06/REPORT.md) defines permitted static follow-up and preserves the host rejection. No rejected experiment was retried, and no behavioral test ran for that review. Tasks3.1 and3.2 remain pending. The existing Phase0 authorization still permits separate safe work within its scope.

Final independent review passed the new provenance and containment-scope evidence with no material findings. [The current handoff](../docs/phase0/execution/sqlite-provenance-05/handoff.json) records4/17 progress, no new completed OpenSpec task, resolved source-correspondence questions and precise remaining gates. Normal/optimized byte comparisons and altered-source rejection passed. Planning, strict OpenSpec and whitespace checks passed. Other independent engineering remains; no dependency or phase acceptance is implied.

## Active owner-requested review and UI preview

RG-REVIEW-UI-01 reviews existing evaluation tools and prepares a disposable synthetic interface preview. [The task](../docs/phase0/execution/review-ui-01/task.json) records scope and ownership. Lead owns repository integration; independent code/security reviewers are read-only, and UI/OAuth workers own separate temporary directories. No production frontend exists in this checkout. This work does not complete OpenSpec tasks, change the $0 evaluation cap, or open RG-GATE-IMPLEMENT.

RG-REVIEW-UI-01 is complete within its bounded scope. [Review and demonstration evidence](../docs/phase0/execution/review-ui-01/REPORT.md) records three evaluation-tool fixes, a prototype focus fix, 19 wheel tests, 62 OAuth tests, seven memory tests and verified desktop/mobile interactions. Independent review found no remaining scoped blocker. The synthetic preview is retained for design discussion; no production UI acceptance, OpenSpec progress or phase gate changed.

## OpenSpec apply recheck, December 13

[Apply-03](../docs/phase0/execution/openspec-apply-03/REPORT.md) observes Ubuntu's December9 update to a fixed Noble16.16 boundary. It supersedes the old Needs evaluation tracker observation, but the retained Pop mirror16.15 artifact still lacks official build/fix provenance. Task2.2 stays pending; progress stays4/17. Apply pauses at this blocker under the current instruction. Preparing/reviewing the separately installed16.16 qualification manifest remains authorized independent engineering; no additional installation approval is needed and no baseline is automatically promoted.

## PostgreSQL 16.16 candidate preparation, December 13

RG-P0-PG-CANDIDATE-02 is complete for preparation only after independent review. It supplies the separate PGDG16.16 manifest and evaluation contract. Lead owned all edits; native specialists inventoried and independently reviewed the preparation. Three authenticated archives, 1,942 regular files and two symlinks match retained records. Thirteen existing oracle tests pass. The exact Python environment and wheel directory remain missing. The contract also requires locked LangGraph dependencies and an owned-socket path adaptation for namespace checks. No executable guard changed, candidate profile ran or baseline was promoted. OpenSpec remains4/17 and RG-P0-DEPS remains blocked. [Evidence](../docs/phase0/execution/postgres-candidate-02/REPORT.md) records checks, limitations and the next implementation unit.

## PostgreSQL candidate profile execution, December 13

RG-P0-PG-PROFILE-03 restored three exact locked wheels and an isolated Python3.12 environment. Offline installation, pip check and113 substantive installed-member comparisons pass. Exact psycopg source uses ctypes library discovery, which returns null with the candidate library directory. The reviewed contract requires an explicit amendment before adding a linker-name alias. [Proposal and evidence](../docs/phase0/execution/postgres-profile-03/REPORT.md) are persisted. Implementation paused under the OpenSpec design-issue rule;no alias, driver import, server startup or candidate-profile code change occurred. OpenSpec remains4/17. Namespace closure still needs35 additional exact wheels.

## Approved PostgreSQL alias and profile, December 13

RG-P0-PG-PROFILE-04 is blocked after independent security review. The approved alias exists and the candidate Python entry now enforces the pinned host interpreter with -I -B -S before verified path activation.25 candidate tests and13 observation oracles pass. Six historical provenance tests cannot run with missing inputs. The documented candidate LD_LIBRARY_PATH reaches the host dynamic loader before native verification. Live database and signal runs were not started. [Evidence and proposed clean-loader correction](../docs/phase0/execution/postgres-profile-04/REPORT.md) record this critical finding. No security waiver, OpenSpec completion or baseline promotion occurred. Progress remains4/17.

## Approved clean-loader continuation, December 13

RG-P0-PG-PROFILE-05 applies the owner-approved native-loader correction. The lead records the contract before one worker changes the coupled runner and tests. Independent reviewers remain read-only. No live candidate run proceeds before the startup boundary passes review. [Task state](../docs/phase0/execution/postgres-profile-05/task.json) retains authorization and acceptance criteria. OpenSpec remains4/17.

## Clean-loader correction and live result, December 13

RG-P0-PG-PROFILE-05 implements the approved clean-loader boundary.31 candidate tests and13 oracles pass in both worker and independent security runs. The normal sandbox denied the private socket; the same bounded command then used granted execution permission. Eleven live outcomes match expectations. Both stalled children time out at the unchanged3-second deadline without events, so the suite remains setup_failure. Owned shutdown passes. Signal tests were not run after the error pause. Six historical provenance cases still lack inputs. [Evidence and next investigation](../docs/phase0/execution/postgres-profile-05/REPORT.md) are persisted. No OpenSpec item completed;4/17 remains.

## Active startup diagnosis, December 13

RG-P0-PG-STARTUP-06 resumes task3.3 with a throwaway, verification-only stage diagnostic under the unchanged3-second deadline. Production/evaluation runner source remains frozen initially. Lead owns evidence; native worker owns temporary instrumentation; static review is read-only. [Task](../docs/phase0/execution/postgres-startup-06/task.json). OpenSpec remains4/17.

## Startup correction verified and historical source blocker, December 13

RG-P0-PG-STARTUP-06 completes its bounded correction and candidate execution scope.37candidate tests and13oracles pass;fresh independent review passes six added regressions plus eight synthetic checks. All13 live expected classifications and both143/130 signal-cleanup cases pass with original limits and no fallback. [Evidence](../docs/phase0/execution/postgres-startup-06/REPORT.md). Task3.3 remains broader and incomplete.

The next restoration task RG-P0-PG-HISTORY-07 observesHTTP404 to HEAD for allthree pinned16.15 archiveURLs. No alternate bytes were substituted. The historical positive sentinel test also requires reviewed clean verification-before-libpq loading. [Source receipts and handoff](../docs/phase0/execution/postgres-history-07/REPORT.md). Apply pauses at this external-source blocker. Namespace preparation remains independent;no claim that all engineering is exhausted. OpenSpec stays4/17.

## Active exact historical recovery, December 13

RG-P0-PG-RECOVERY-08 resumes task3.3 after the recorded-source404s. Lead checks local caches and integrates evidence. Native specialists research archival sources and a safe historical test entry in parallel, read-only. Only hash-identical artifacts are eligible. [Task](../docs/phase0/execution/postgres-recovery-08/task.json). OpenSpec remains4/17.

## Exact archive recovery and extraction pause, December 13

RG-P0-PG-RECOVERY-08 recovered all three original 16.15 archives from the official Ubuntu snapshot; exact original lengths and hashes pass. This resolves the current archive-availability blocker. Data-only extraction stopped on an overstrict rejection of internal parent-relative documentation links. Partial restoration is preserved. Native read-only review supports the recorded containment correction and separate clean historical test launcher; neither is implemented. No historical library/server executed and no historical regression reran. [Evidence and next steps](../docs/phase0/execution/postgres-recovery-08/REPORT.md). Apply pauses on this error as instructed. OpenSpec remains 4/17; no broader task or phase acceptance.

## Active historical archive restoration, December 13

RG-P0-PG-RESTORE-09 implements the reviewed Recovery08 extraction correction. A single native worker owns new restore_history.py and test_restore_history.py plus the task/plan; lead remains read-only until code freeze. Independent review precedes real archive extraction. No historical library/server execution is included. [Task](../docs/phase0/execution/postgres-restore-09/task.json). OpenSpec remains 4/17.

## Historical restoration verified; clean test entry in review

RG-P0-PG-RESTORE-09 completed its data-only scope. Twenty synthetic tests and independent actual-tree verification pass. All original archives, 1,579 members plus alias and two wheels are restored; partial recovery preserved. [Evidence](../docs/phase0/execution/postgres-restore-09/REPORT.md). RG-P0-PG-HISTORY-10 now owns the separate historical test launcher. Lead integrates scratch-only worker code; native security review precedes actual library loading. No historical regression has run in this unit yet. OpenSpec remains 4/17.

RG-P0-PG-NAMESPACE-11 begins exact metadata/closure preparation while the successful History10 raw receipts undergo independent audit. Lead owns repository evidence; specialist analysis is read-only with temporary receipts. The existing three-wheel environment and all historical pins remain unchanged. No namespace server or selected dependency execution is authorized by this prerequisite check.

## Historical provenance verified, December 13

RG-P0-PG-HISTORY-10 completes its bounded scope. Eleven synthetic guard tests and all six unchanged historical cases pass. Independent code/security review and actual receipt audit pass. The positive case loads exact historical libpq160015 and reuses its SONAME handle; no PostgreSQL executable starts. All 4,028 input entries and empty process/socket inventories remain unchanged. [Evidence](../docs/phase0/execution/postgres-history-10/REPORT.md). Original qualifier/test sources and manifests remain frozen. Namespace11 continues metadata and retained-artifact preparation; no OpenSpec checkbox completes, and progress remains 4/17.

RG-P0-PG-NAMESPACE-12 begins scratch-only implementation of the independently selected separate namespace entry and boundary tests. Lead remains sole repository writer. Namespace11 prerequisite review and code/security review must pass before any selected dependency/native/server execution. Original qualifier, historical launcher, namespace test bodies and existing manifests remain unchanged.

Namespace11 completes its bounded data and design preparation after independent review. All38 retained wheel identities and1992 installed members match, including1566 original payload files. The separate namespace profile and inert generated-file policy are prepared; enforcement is Namespace12 work. [Evidence](../docs/phase0/execution/postgres-namespace-11/REPORT.md). No installation, dependency import or server run occurred during preparation. OpenSpec remains4/17.

RG-P0-PG-INDEX-13 begins read-only source, artifact and bounded contract preparation while Namespace12 actual receipts undergo independent audit. The existing native/Python profiles remain frozen. No index execution, extension installation or production implementation is included.

## Namespace qualification verified, December 13

RG-P0-PG-NAMESPACE-12 completes its bounded scope after independent code/security and actual receipt review. Eighteen synthetic tests and all 128 unchanged namespace cases pass, with128 matching schemas. SIGTERM143 andSIGINT130 startup-interruption checks pass with no forced kill or fallback; both signal runs occurred before matrix output, so mutation-phase interruption is unverified. Exact sources, 38 wheels and 1,992 snapshot members remain unchanged; an independent host scan finds no owned process/socket/PID file. [Evidence](../docs/phase0/execution/postgres-namespace-12/REPORT.md). OpenSpec remains 4/17; task 3.3, dependency acceptance and downstream gates remain open. Index13 continues separate read-only contract/artifact preparation.

## Index artifact and design preparation, December 13

Index13 completes bounded preparation: exact pgvector0.8.7 archive authentication, static member/native/notice checks, scoped advisory evidence and concrete four-case design pass independent review. No extension code has run. [Evidence](../docs/phase0/execution/postgres-index-13/REPORT.md). Index14 starts two disjoint scratch-only implementation tasks; lead owns final integration and pins. Concrete code/profile review must precede native execution. OpenSpec remains4/17.

## Credential lookup correction, December 13

RG-P0-PG-CREDENTIALS-15 addresses a source-confirmed libpq default password-file lookup gap before further live execution. Lead owns the newly introduced namespace wrapper/tests; runtime worker owns scratch-only index connection/tests. Original qualifier/history/128-case fixture stay unchanged. No user credential file was inspected and earlier runs did not instrument this lookup; no exposure or absence claim is made. Index14 native execution waits for the correction and propagated-pin review. [Task](../docs/phase0/execution/postgres-credentials-15/task.json).

## Index execution paused; credential correction reviewed, December 13

[Index14](../docs/phase0/execution/postgres-index-14/REPORT.md) implements the reviewed separate verifier/builder and four-case fixture. Final [Credentials15](../docs/phase0/execution/postgres-credentials-15/REPORT.md) source/pin review and all 73 synthetic tests pass; both preflights pass. Actual index execution exits 2/setup_failure after a sticky `socket.bind` violation. Four expected case observations were emitted but are not accepted qualification. All six cleanup checks pass; 25 raw receipts and exact final sources are retained. Cause is unverified because the event receipt lacks arguments/stack. No guard widening or native retry occurred.

Apply pauses on this actual error. Index signal runs and fresh corrected namespace matrix/signals remain pending. Earlier Namespace12 receipts bind earlier source; no credential-file lookup/exposure claim is made. The unchanged legacy qualifier remains excluded from live reruns pending its own credential correction. OpenSpec remains 4/17, task 3.3 and all downstream gates remain open. Next: bounded deny-preserving event diagnosis and independent review. Paid spending stays $0.

## Denied-bind diagnosis resumed, December 13

RG-P0-PG-BIND-16 resumes OpenSpec task 3.3. Two read-only specialists favor a bounded recorder within the existing denying guard and failure-path receipt persistence. One scratch-only worker owns the coupled guard/tests; lead owns repository integration and pins. No bind allowance or dependency change is authorized. Independent review precedes a fresh diagnostic native run. [Task](../docs/phase0/execution/postgres-bind-16/task.json). Progress remains 4/17.

Credentials15 completes its bounded correction scope after fresh128-case namespace success and SIGTERM143/SIGINT130 startup cleanup, independently audited against exact reviewed sources. No forced kill or fallback occurred. [Native evidence](../docs/phase0/execution/postgres-credentials-15/native-review.json). Index diagnostics and broader OpenSpec3.3 remain pending; no new OpenSpec checkbox completes.

## Bind origin verified; classification decision pending, December 13

[Bind16](../docs/phase0/execution/postgres-bind-16/REPORT.md) completes diagnostic scope after40 passing synthetic tests, independent source/pin review and one reviewed exact-input diagnostic run. The current denied AF_INET6 ::1 port0 bind is observed in urllib32.8.0 _has_ipv6 line127 during module import. Sticky failure remains enforced; index qualification exits2/setup_failure and all six cleanup checks pass. All26 raw receipts are preserved. The prior uninstrumented Index14 origin is not retroactively asserted.

[Probe17's proposed contract](../docs/phase0/execution/postgres-probe-17/PROPOSED-CONTRACT.md) keeps all binds denied and proposes a sealed initializer with exactly one explicitly recorded expected denial. It changes acceptance classification and requires owner approval under AGENTS.md before implementation. Missing, extra, different or late attempts and diagnostic/import failures remain fatal. No current security rule was relaxed. Credentials15's corrected namespace128 and both startup signal checks now pass; the legacy qualifier gap remains separate. OpenSpec stays4/17, task3.3 and downstream acceptance remain open.

## Probe17 classification approved, December 13

The owner approved the reviewed expected-denied initialization contract with “Approved, apply.” [Approval](../docs/phase0/execution/postgres-probe-17/approval.json) binds the exact proposal digest. Implementation begins with behavioral tests and independent review; every bind remains denied. Lead owns integration and execution. OpenSpec remains4/17 until whole-task criteria pass.

## Approved probe qualification verified; legacy correction begins

[Probe17](../docs/phase0/execution/postgres-probe-17/REPORT.md) completes its approved scope with57 tests, independent code/test review, three positive and one exact dependency-finding observation, plus SIGTERM143/SIGINT130 post-extension-load cleanup. Raw bind denial remains retained. Independent live review passes and exact sources are frozen. Index14 bounded scope completes; async-flat functional and whole-dependency acceptance remain withheld.

[Credentials18](../docs/phase0/execution/postgres-credentials-18/task.json) now owns the previously documented normal/stalled legacy qualifier credential correction and explicit pin cascade. One scratch worker owns the two DSN edits/new tests; lead owns integration and pins. No extra owner gate is introduced. OpenSpec remains4/17.

## Legacy correction integrated; live regression blocked, December 13

[Credentials18](../docs/phase0/execution/postgres-credentials-18/REPORT.md) integrates the two synthetic-password additions and eight reviewed pin updates. All167 affected tests, three preflights and six historical provenance cases pass. Actual candidate12/13 classifications match, but the managed stalled child times out at unchanged3s and the overall run exits2/setup_failure. Owned cleanup passes. SIGTERM143 passes; SIGINT remains unrun after the actual failure. Timing/root cause is unverified; no timeout/guard/classification change or retry was made. Next: bounded timing diagnosis and reviewed correction. OpenSpec stays4/17, task3.3 and downstream acceptance open; paid spending$0.

## Managed-child timing diagnosis resumed, December 13

[Timing19](../docs/phase0/execution/postgres-timing-19/task.json) resumes task3.3 after the user invokes OpenSpec apply. Two read-only specialist designs favor sparse source-bound stage markers over profiling or vendor hooks. One scratch worker owns observer/tests; lead owns integration and reviewed execution. The qualifier, source pins, three-second deadline and acceptance rules stay unchanged. Credentials18 failure remains preserved; OpenSpec4/17.

## Timing diagnosis complete; budget amendment proposed, December 13

[Timing19](../docs/phase0/execution/postgres-timing-19/REPORT.md) passes 18 tests, seven independent late-recorder failure checks and three behavioral mutations. Its single native diagnostic records verification 2.194672s, activation 0.351857s and close begin 2.671705s after the first child marker, then termination under the unchanged three-second limit. No close-end was observed; no matching live kernel socket remained. Instrumentation overhead and original failure causation remain unverified. Canonical qualifier/pins are unchanged.

The [proposed candidate managed-only five-second allowance](../docs/phase0/execution/postgres-timing-19/PROPOSED-CONTRACT.md) requires owner approval under AGENTS.md; unclosed and historical modes would retain three seconds. No budget change or retry was performed. Credentials18, task 3.3 and downstream acceptance remain pending; OpenSpec stays 4/17 and paid spending $0.

## Managed-candidate timing amendment approved, December 13

The owner approved [Timing19's exact proposal](../docs/phase0/execution/postgres-timing-19/PROPOSED-CONTRACT.md). [Budget20](../docs/phase0/execution/postgres-budget-20/approval.json) records approval and begins behavioral implementation: candidate managed five seconds, all other child modes three. One scratch worker owns source/tests, lead owns the full pin chain and execution, and an independent specialist reviews. Explicit per-case evidence replaces the ambiguous scalar budget. A caller-level check will reject timed-out managed receipts even if exit0 and complete events appear, preserving the original classifier and unclosed control. No local user command is currently needed.

## Approved budget amendment verified, December 13

[Budget20](../docs/phase0/execution/postgres-budget-20/REPORT.md) applies the owner-approved candidate managed-only five-second allowance and propagates all eight source pins. Unclosed and historical child modes remain three seconds. A caller check prevents a timed-out managed false pass while preserving original classifiers and existing failure outcomes. All 173 regressions, three preflights and six historical provenance cases pass. The fresh candidate suite matches all 13 expected observations; managed closes and propagates the synthetic error, exits0 untimed in3.153s. SIGTERM143/SIGINT130 cleanup passes without forced kill or fallback.

This supplies the successful normal and SIGINT evidence previously missing for the credential correction under the approved budget. Credentials18 and Timing19 frozen files remain historical snapshots, not current blockers requiring repeat approval. Current state is Budget20; broader task3.3, async-flat and dependency acceptance remain pending. OpenSpec4/17; paid spending$0. No user-local commands were required.

## Supplemental async-flat evaluation resumed, December 13

[AsyncFlat21](../docs/phase0/execution/postgres-asyncflat-21/task.json) begins an additive fifth public-API experiment after independent source and scope review. It will test synchronous schema bootstrap followed by native asynchronous writes/search in the same owned schema. The original four cases, exact direct async-flat finding, selected versions and all controls remain. A compatibility result will not establish upstream endorsement or adoption. One scratch worker owns code/tests; lead integrates; independent security review precedes execution. OpenSpec remains4/17; paid spending$0.

## AsyncFlat21 implementation reviewed; native verification blocked, December 13

The additive fifth fixture is integrated. Independent review reproduced a silent no-op close false pass and prompted public closed-state checks before handoff and positive classification. Synthetic tests pass within the non-socket subset; final full-suite and native qualification remain unverified. The managed terminal now fails before process creation, including pwd. This is an execution-service error, not an approval denial. Only repository persistence and inert synthetic checks used the secondary tool; no selected dependency/native/server execution occurred. [Resume instructions](../docs/phase0/execution/postgres-asyncflat-21/RESUME.md) preserve exact revisions, review and pending commands. OpenSpec remains4/17; no downstream gate opened; paid spending$0.

## RG-P0-PLAN-WIN-01 Windows planning sandbox, December 17

Supports RG-P0-PLAN traceability checks using local Python and Codex CLI. Run `python -I -B scripts/sandbox.py` from Windows PowerShell as described in [README](../README.md). The read-only sandbox ran the planning checker with Python 3.10.11 against disposable LF copies. All 170 requirements and 42 tasks passed validation, and all eight negative cases were rejected. The original checkout remains unchanged by the checker.

Both launcher tests passed. Coverage.py 7.18.0 reported 100% statement and branch coverage with `coverage run --branch --include="scripts/*sandbox.py" -m unittest scripts.test_sandbox` and `coverage report -m --fail-under=100`. This verifies the launcher and planning workflow only. Worker containment, Phase 0 acceptance and AsyncFlat21 remain open.

## RG-P0-DEPS-SQLITE-INSTALLABLE-07, December 17

The owner selected installable software for task 2.3. The [notice checkout checks](../docs/phase0/execution/sqlite-installable-07/REPORT.md) passed under both Git line-ending modes and caught missing and changed files. Generated-output rights, generator identity, native content, license selection and recipient delivery still need evidence. No distribution approval was granted. Task 2.2 lacks an updated Ubuntu disposition. For 3.3 the four AsyncFlat21 Git blobs match the receipt, but Windows lacks the pinned Linux environment. OpenSpec remains 4/17. Paid spending remains $0.

## RG-P0-DEPS-SINGER-08, December 17

The [five resolver checks](../docs/phase0/execution/singer-resolution-08/REPORT.md) confirmed separate Singer 6.9.0 wheel availability and jsonschema compatibility blockers. Keep Singer outside the DSPy 3.5.0 environment. No connector was selected, built or executed. OpenSpec task 3.4 remains pending at 4/17 overall.

## RG-P0-DEPS-DSPY-METADATA-09 and RG-P0-DEPS-LM15-09, December 17

Both declared DSPy 3.5.0 vendor assets now have [static comparisons](../docs/phase0/execution/dspy-metadata-09/REPORT.md). The LiteLLM snapshot and license match. All 81 lm15 files and its license match the pinned fork after the 12 declared patches. Build provenance, complete coverage, runtime controls and other compatibility checks remain open. OpenSpec 3.4 stays pending, 4/17 overall. No paid calls or adoption.
