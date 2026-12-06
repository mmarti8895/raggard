# ChatGPT Pro OAuth evaluation readiness

Recorded 2026-12-04 America/New_York. Task `RG-P0-OAUTH-03`; preparatory evidence for RG-P0-DEPS/RG-P0-RUNTIME. Status: **BLOCKED for live connection; decision and design review complete.** No application or authentication client was implemented.

The owner selected ChatGPT Pro OAuth and deferred `max_output_tokens` testing. [The owner decision](lead/owner-decision.md) preserves the $0 paid-evaluation limit and permits a future single synthetic subscription request. It does not close production budget acceptance or authorize paid credits. Both PRDs, architecture, security, dependency graph, requirement records and candidate lock remain unchanged.

| Check | Result | Actual evidence and limit |
|---|---|---|
| Official route documented | PASS | Official [registration](https://developers.openai.com/siwc/token-sharing-open-source/sign-in), [inference](https://developers.openai.com/siwc/token-sharing-open-source/models-and-inference) and [preview restrictions](https://developers.openai.com/siwc/token-sharing-open-source/preview-limitations) were read. Documentation alone does not establish account eligibility. |
| Public sign-in discovery | PASS | [Metadata probe](lead/metadata-probe.json): HTTP 200, 1,471 bytes, SHA-256 `bc865039c089c73158b6f9eb6ccb7c8f7b8dc3c143b8a61121fc27def34a5973`. Initial sandbox DNS failure is retained separately. No account request. |
| Independent design comparison | PASS | Two native specialists produced [SDK](candidate-a/design.md) and [Python](candidate-b/design.md) alternatives; a fresh native reviewer selected Python conditionally. [Review conditions](independent-design-review.md) remain mandatory before live use. |
| Browser for same-host sign-in | BLOCKED | [Browser evidence](browser-readiness.json): current CUA inventory empty; Chrome and in-app creation each returned `Browser is not available`. This does not claim no browser is installed on the host. |
| Credential handling and callback implementation | BLOCKED | No evaluator exists yet. Read-only [host mapping observations](host-observations.json) show LUKS root and cryptswap identifiers, but effective process dump/swap/hibernation and callback controls are unqualified. No credential was accessed. |
| OAuth identity and permission | BLOCKED | No authorization attempt, callback, token exchange or verified ID token. Discovery advertises identity scopes only; the documented plan-use grants must be checked in a real token response. |
| $0 billing path | BLOCKED | Paid allowance remains zero. Actual app settings must establish subscription-only use with paid-credit spillover disabled before inference. No purchase or billing change occurred. |
| Model discovery, inference and token measurement | BLOCKED | Zero account catalog calls and zero inference calls. Exact available model and measured per-request usage remain unknown. |
| Provider output-token cap | BLOCKED / deferred | Owner deferred this evaluation check; the current OAuth preview rejects `max_output_tokens`. It remains required for applicable production budget acceptance. Local deadlines/byte limits are not a generation cap. |

No OAuth behavior is claimed tested. The existing planning verifier and content/integrity checks validate the saved project state only; see `verification.json` for their observed results. Prior dependency experiment results are unchanged and are not rerun as OAuth proof.

## Selected implementation boundary

Use the existing pinned Python/JWT components for a disposable one-shot evaluator. No new SDK, agent runtime or production provider is adopted. Fresh PKCE/state/nonce and verified issued-client identity precede account-specific catalog discovery. Credentials stay in the controlled process; stable nonsecret host/client registration metadata stays protected outside source control. Never import existing ChatGPT/Codex credentials.

Use exactly one synthetic prompt, no files/tools/history, no retries or paid-key fallback, `store:false`, `stream:true`, and finite request/input/received-byte/time bounds. A completed response with exact expected text and an explicit usage receipt is the smoke-test oracle. Record partial/failure/usage-limit outcomes separately and perform bounded revocation cleanup. These are selected design requirements, not implemented guarantees.

## Resume

1. Restore a supported same-host browser surface and verify callback delivery without credentials. If only a local user-controlled browser is possible, prepare a reviewed local evaluator first; do not ask the owner to paste codes or tokens.
2. Implement the narrow evaluator with failing behavioral tests, then independent security/code review and regression verification. Incorporate all four independent review conditions. No live credentials before controls pass.
3. Open the official fresh sign-in path for owner login/consent; verify granted identity and plan scopes. Establish subscription-only billing settings. Stop on unresolved permission, credential or billing controls.
4. Discover actual models, send the one fixed synthetic request and save redacted completion/usage evidence. Larger platform/runtime trials still need frozen fixtures, embedding qualification and suitable reference hardware.
5. Keep RG-P0-DEPS, RG-P0-RUNTIME and RG-GATE-IMPLEMENT blocked until their own acceptance criteria are satisfied.

The observed repository HEAD during this continuation is recorded in `host-observations.json`; the lead made no commit. No dependency install/upgrade, production-code edit, push, merge, deployment, publication or model charge occurred. Historical resume-02 manifests remain immutable snapshots; this checkpoint records its own files and preserved-input hashes.
