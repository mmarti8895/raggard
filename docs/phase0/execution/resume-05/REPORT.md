# Phase 0 continuation

RG-P0-DEPS remains blocked. This run adds evaluation tools and observed qualification evidence. It implements no production requirement. RG-P0-PLATFORM and RG-P0-RUNTIME remain dependency-blocked, and RG-GATE-IMPLEMENT is closed.

This is an active checkpoint. The OAuth issuer correction and final evidence audit are still being verified. Native, PostgreSQL and cache tools are integrated and tested. The final handoff must update this paragraph and the unit records before claiming the run complete.

## Recovery and host evidence

| Check | Result | Evidence |
|---|---|---|
| Pstack poteto-mode invocation | PASS | `host-discovery.json` distinguishes installed file, enabled plugin flag, current host exposure and the host-delivered instruction block. This confirms poteto-mode only. |
| Approved architecture prerequisite | PASS | `architecture-prerequisite.json` verifies the approval snapshot and 15 ADR/contract hashes. |
| Repository planning baseline | PASS | `planning-baseline.json` records 170 requirements, 42 tasks and eight negative controls. |
| Prior execution artifacts | PASS with historical differences | `recovery-manifests.json` distinguishes preserved snapshots from four later edited state files. |
| Native delegation | PASS | Separate native specialist worktrees and fresh independent reviewers returned actual source, failing controls and replay evidence. `units.json` records ownership. |
| Reference benchmark host | BLOCKED | The selected development host has 14.93 GiB RAM. The approved reference requires 32 GiB. No protocol revision or gaming-PC access is assumed. |

The run began at HEAD `eeee78bf2d4572e906579b5812aab1f6ad3f0593`. HEAD advanced externally to `4e725ba1c66f5a74ae130f4824e75618d2efc582`. The lead preserved that commit and existing edits. `external-head-change.json` records the observation. The lead made no commit, push, merge, deployment or publication.

## Qualification evidence

The [native collector](../../../../evaluation/dependencies/native_notices/README.md) is integrated after independent replay. Its 24 repository-path tests pass. Three native archives and 71 wheels produced 134 ELF members and 119 notice records. Thirteen unresolved records remain. The collection exit code is 2 for collected evidence with unresolved findings, not dependency acceptance. `native/integration.json` maps the reviewed source to repository paths and preserves the historical comment-only source change.

The [Python SBOM](sbom/README.md) contains 71 components. Independent review validates the schema, exact wheel identities and hashes, and 132 package dependency edges. Export is offline and uses unchanged versions. Component hashes and licenses are absent from uv's export, so adjacent `artifact-bindings.json` supplies exact wheel bindings. Native, vendored, runtime, model and image completeness is not claimed.

Fresh OSV queries cover the exact 71 Python distribution identities. DiskCache 5.6.3 retains the aliased security finding recorded in `advisories/`. Empty advisory rows do not prove vulnerability absence. No waiver, upgrade or adoption decision was made.

The PostgreSQL experiments observe prepared-statement growth for empty/error queries and a stalled unclosed pool cancellation. Literal mitigations and same-backend reset controls are separate observations. These tests do not qualify RLS, pgvector, all shutdown paths or production authorization. Independent review found three defects in the verifier itself. An untrusted manifest passed provenance checks, SIGTERM bypassed server teardown, and an additional FIFO escaped the corrected file inventory. Behavioral regressions reproduced each failure before repair. All three are independently closed. The integrated suite passes 19 tests. The final preflight-only correction has an explicit source bridge to independently observed live cases and interruption cleanup. Original valid actual-artifact results remain historical evidence.

The cache experiment observes ten real synthetic Cache/Fanout cases. Bare serializers and the explicit named-cache disk argument execute a fixed print canary; the other restricted paths reject it. No selected DSPy caller of the named-cache fallback is established. Two actual workers show distinct namespaces, allowed scratch/listener controls and denied outside-file/host-listener operations. Both report Seccomp=0. This is not syscall-policy, aggregate-resource or production containment acceptance. The verifier's setup-failure exit mapping was corrected. Independent review closed that finding, and all 18 repository-path tests pass after integration. `cache/integration.json` preserves exact source hashes and the bridge to unchanged historical live worker evidence.

## OAuth recovery

The old sign-in attempt expired with no token/catalog/inference requests. A later attempt also rejected the callback and expired. The reviewed diagnostic extension passes 48 OAuth tests and seven memory tests from repository paths. Its live receipt reports one `unknown_parameter` rejection, followed by expiry, with zero token/catalog/response attempts.

The owner identified the extension as `iss`. [The compatibility contract](oauth-issuer-contract.md) requires exact comparison with the pinned OpenAI issuer while preserving the existing callback controls. The expired callback is not reused, and no callback values are saved in repository evidence. The current implementation status is in `units.json` and `../oauth-04/task.json`.

Paid evaluation spending remains capped at $0. Authorization-only attempts contain no model prompt. No live model availability, usage, billing or provider generation-cap acceptance is inferred from synthetic tests. Provider `max_output_tokens` testing remains deferred for this evaluation route only.

## Remaining acceptance

Dependency approval still needs complete licenses, notices and advisory coverage for selected native/vendored/runtime/model/image artifacts, an accepted response to the DiskCache finding, runtime containment, remaining PostgreSQL/index/replacement controls and independent acceptance. A frozen permitted model, embedding configuration and common corpus are required before comparative platform/runtime trials. The current development measurements are not reference benchmarks.

The owner-directed admin budget UI and encryption at rest/in transit still need explicit reviewed requirements/contracts before production. The approved PRDs and all 170 product acceptance states remain unchanged. Follow `tasks/STATUS.md`, `tasks/backlog.yaml` and the traceability ledger for recovery.

## Review trail

Pstack Prove It Works required real artifact checks and live synthetic controls. Separate Before Serializing Shared State led to isolated worktrees and lead-only integration. Model the Domain kept observations and rejection categories explicit. Sequence Work into Verifiable Units kept failing-before tests and review corrections attached to each bounded unit.

Independent gstack engineering review and test audit ran through native Codex reviewers. External model review was not performed. `dependency-review/review.md` records the initial PostgreSQL blockers and scope limitations. Corrected-source reviews for PostgreSQL and cache are clean. Final OAuth and decision-trail review remain pending at this checkpoint. No acceptance claim should omit those outstanding checks.
