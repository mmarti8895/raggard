# Candidate A: official local SIWC SDK behind an evaluation boundary

Task: `RG-P0-OAUTH-03-A`. Requirements: FR-10, CORE-015, CORE-016, CORE-017; supports qualification work RG-P0-DEPS/RG-P0-RUNTIME. Dependencies: owner-selected ChatGPT OAuth route, retained $0 paid-API spending, explicit evaluation-only output-cap deferral, lead protocol-readiness result. Status: read-only design complete; implementation and live verification not performed.

## Problem and disposition

The official TypeScript `@siwc/local` SDK provides a deep OAuth boundary that is attractive for a small local evaluation harness. **Do not adopt it yet.** Its current license limits use to noncommercial purposes and expressly includes commercial development/testing in its exclusions; this is an adoption blocker until compatibility is established. Raggard's production-quality mission alone does not establish its license eligibility. No owner question is needed to continue comparing the independently implemented protocol alternative. [DevKit license](https://raw.githubusercontent.com/openai/sign-in-with-chatgpt-devkit/main/LICENSE)

The SDK also introduces Node/build qualification and an OS credential-encryption adapter. These costs are material when the existing evaluation environment already contains Python JWT/cryptography components (lead-observed). The benefit is maintained official implementation of callback, identity, refresh, account switching and stream completion behind a compact client. The reviewed `main` is not an immutable qualified artifact.

Scope: one local, single-owner OAuth evaluation session and one synthetic request. Non-goals: production adapter adoption, multi-tenant sessions, embeddings, tools, recursion, agent harness integration, benchmark claims, account inspection, installs, registration or live calls in this task. Native Codex remains development-only.

## Grounding: how the existing boundary works

`ARCHITECTURE.md` assigns external integrations to replaceable adapters; the broker controls dispatch. `docs/contracts/domain.md` derives identity at ingress, intersects current authority, reserves shared budgets, dispatches through the approved adapter and validates results before release. `docs/contracts/context-nodes.md` scopes scratch/provider conversation state to each attempt. `SECURITY.md` keeps credentials outside contexts, binds OAuth attempts, serializes credential rotation and fails closed on missing authority. `tasks/STATUS.md` keeps production implementation blocked.

Therefore this candidate is a disposable qualification client under `evaluation/`, with its own credential state and safe report. It must not populate engine-global state, reuse Codex credentials, expose an OAuth access token to a Python caller, create a general chat proxy or claim compliance with the production provider-output-cap invariant. The domain contracts and PRD snapshots remain unchanged.

## Usage: caller's view first

Proposed application usage, not existing Raggard code:

```typescript
const evaluation = createChatGPTPlanEvaluation(reviewedLocalConfig);

// UI action already authorized by the owner's selected OAuth route.
const connection = await evaluation.connect({ signal: loginDeadline });
renderConnection(connection); // Safe label/state only; never tokens.

// Discovery and one fixed request are owned by the same boundary.
const receipt = await evaluation.runSyntheticSmoke({ signal: runDeadline });
writeRedactedEvidence(receipt);

await evaluation.disconnect();
```

The internal SDK seam would use `createChatGPT`, `getSession`, `signIn`, `listModels`, `streamResponse` and `disconnect`. Its construction requires `appName: "Raggard"`, a distinct evaluation `appId`, port `0`, an absolute credential directory outside the checkout, `sendHostId: true`, and a qualified `credentialEncryption`. The official cookbook explicitly requires enabling host-ID transmission. No React or Electron UI is necessary for this CLI/local-browser evaluation. [Cookbook](https://developers.openai.com/cookbook/articles/sign-in-with-chatgpt.md)

```typescript
// Sketch, not executable implementation or an upstream type declaration.
type ConnectionView = Readonly<{
  state: "connected" | "permission_missing" | "unavailable";
  accountLabel?: string;
}>;

type SmokeReceipt = Readonly<{
  outcome: "complete" | "failed" | "cancelled" | "usage_limited";
  modelSlug?: string;
  expectedTextMatched: boolean;
  providerOutputCap: "deferred_by_owner";
  paidApiFallback: "disabled";
  attempts: 0 | 1;
  reasonCode?: string;
}>;

interface ChatGPTPlanEvaluation {
  connect(options: { signal: AbortSignal }): Promise<ConnectionView>;
  runSyntheticSmoke(options: { signal: AbortSignal }): Promise<SmokeReceipt>;
  disconnect(): Promise<void>;
}

function createChatGPTPlanEvaluation(config: ReviewedLocalConfig): ChatGPTPlanEvaluation {
  throw new Error("not implemented");
}
```

`ReviewedLocalConfig` is trusted operator configuration, never caller JSON: exactly one account registration, fixed official origins, qualified encryption provider, finite deadlines, one-call allowance and synthetic fixture. The shape hides account selection, model discovery, scope checks, response admission and error mapping behind three operations. It uses boundary-discipline and separate-before-serializing-shared-state: no arbitrary prompts, credentials, provider URLs or changing account IDs cross the public interface.

## Shape and ownership

Two proposed files suffice: `evaluation/oauth/chatgpt-plan-evaluation.ts` owns session and smoke policy; `evaluation/oauth/credential-encryption.ts` owns the OS provider only if that provider is independently qualified. One synthetic test file drives protocol and stream failures. No production package imports this client. The application owns counters and evidence; the library owns wire handling. Abort cancels active work, closes admission and withholds partial output.

The current SDK public API omits verified subject and granted scopes from `SessionState`, exposes only two display fields for a model, and returns only `{text}` on success. It therefore cannot by itself supply Raggard's full identity, capability, usage or successful request-ID provenance records. Its default `sendHostId` is false. These are source-observed interface limitations, not live failures. A narrow smoke test can use this interface; broader qualification requires an upstream extension or a different official-SDK composition, not extraction of private storage. [Exported types](https://raw.githubusercontent.com/openai/sign-in-with-chatgpt-devkit/main/packages/local/src/types.ts)

## Exact discovery, consent and identity lifecycle

1. Fetch OIDC discovery from `https://auth.openai.com/.well-known/openid-configuration`; require the exact issuer and approved HTTPS origins for authorization, token, JWKS and revocation endpoints. The lead observed public HTTP 200; advertised discovery scopes alone do not prove a plan grant. SDK source validates issuer and same-origin metadata. [OAuth implementation](https://raw.githubusercontent.com/openai/sign-in-with-chatgpt-devkit/main/packages/local/src/oauth.ts)
2. Start a loopback listener at `http://127.0.0.1:<port>/auth/callback`. A fresh attempt binds state, nonce, S256 PKCE, redirect and expiry. Initial authorization uses `client_id=dynamic_agent_client`, `agent_name_hint=Raggard` and stable `ext_agent_host_id`; the resource is `https://api.openai.com/v1`, with `openid profile email offline_access resource.invoke chatgpt.tokens.use.direct` scopes.
3. The browser is the credential-entry and consent surface. Validate returned state before errors/code; persist the issued registration identity separately from usable credentials. Exchange with its issued client ID and the identical redirect/resource. Validate ID-token signature, issuer, audience, expiration and nonce; returning subject must match. Missing direct-plan permission denies inference. [Registration contract](https://developers.openai.com/siwc/token-sharing-open-source/sign-in.md)
4. Reauthorize using the saved client/host identity; do not create registrations for routine renewal. Keep separate registrations even when labels/emails match. Refresh serially with the issued client and rotate credentials atomically. On disconnect, stop requests, attempt revocation and clear secrets; retain only required registration metadata. Report unconfirmed remote revocation accurately. [Sessions](https://developers.openai.com/siwc/token-sharing-open-source/profiles-and-sessions.md)

Proposed stricter Raggard checks require both `resource.invoke` and `chatgpt.tokens.use.direct` from the token response before usable-session creation. The SDK's public `sharing` flag checks only the latter. Because its public API does not expose granted scopes, an unmodified SDK cannot prove this stronger local check; do not treat `sharing: true` as proof of every required permission. This is another reason to prefer the independently implemented protocol candidate if it can validate the complete token response. [SDK admission code](https://raw.githubusercontent.com/openai/sign-in-with-chatgpt-devkit/main/packages/local/src/index.ts)

The actual consent UI must show the Raggard registration and plan-use permission. The owner has already selected this route; avoid another generic approval checkpoint. Do not instruct the owner to paste tokens. If plan permission was declined, retain identity-only state and stop. Explicit re-consent follows the documented mechanism, with no repeated consent loop. [Consent recovery](https://developers.openai.com/siwc/token-sharing-open-source/errors-and-recovery.md)

## Credential handling and the memory-only alternative

SDK persistence requires an application-provided OS-backed `CredentialEncryption`; there is no plaintext fallback. Encrypted records cover tokens, identity/registration data and account labels. The SDK uses an interprocess lock, atomic writes and Unix owner-only paths. A pending rotated token is checkpointed encrypted before identity verification; signing-key outages block use. The storage directory must be outside Git and excluded from evidence collection. Host metadata is separate and nonsecret. [Credential security](https://raw.githubusercontent.com/openai/sign-in-with-chatgpt-devkit/main/docs/security.md)

A Linux OS encryption implementation is not established by the reviewed macOS example. Do not install Electron solely for this task or substitute a hardcoded key/identity transform. File mode 0600 is access control, not encryption.

The current public SDK has no memory-only storage hook. Therefore a memory-only alternative means a separate independently authored OAuth client with an official Responses SDK, not a configuration switch on `@siwc/local`. Keep tokens only within one process, use no token-bearing env/argv/logs or disk store, revoke/forget on exit and retain only nonsecret host/issued-client mapping for later sign-in. Process memory is not protection from a compromised host; swap/core-dump policy must be addressed before asserting strict absence of disk persistence. An ephemeral encryption key plus SDK disk storage is encrypted ephemeral persistence, not memory-only.

## One synthetic smoke request and zero-spend behavior

After a validated grant, request `GET https://api.openai.com/v1/models` with that account's OAuth token. Select the first displayable entry in server order, record its exact `slug`, and stop if none exists. Never hardcode the model from documentation. Call `POST https://api.openai.com/v1/responses` once with that slug, one user input saying `Reply with exactly RAGGARD_OAUTH_OK.`, `store: false`, and `stream: true`. No tools, files, history, or real repository data. Completion requires the successful terminal event and exact expected text. [Model discovery and inference](https://developers.openai.com/siwc/token-sharing-open-source/models-and-inference.md)

`max_output_tokens` is intentionally omitted: the current preview forbids it. Record `providerOutputCap=deferred_by_owner` in every receipt. A deadline or local byte limit protects the evaluator but is not a provider generation cap. This request cannot close CORE-016/CORE-017 or production budget acceptance. Do not silently delete the field from a general-purpose adapter. [Preview restrictions](https://developers.openai.com/siwc/token-sharing-open-source/preview-limitations.md)

Disable SDK retries and all API-key/project/organization fallback. Never discover an API key from the environment. A plan token does not prove the user disabled paid-credit usage: the official account settings let users manage plan/credit permissions, and the SDK's session object does not expose those choices. Establish plan-only settings through the actual consent/usage surface before claiming zero monetary spend; absence of billing fallback in our code establishes only that narrower property. Preserve the owner's $0 paid-API policy and stop if eligibility or allowed charging path is uncertain. [Usage management](https://developers.openai.com/siwc/token-sharing-open-source/profiles-and-sessions.md)

## Behavioral checks required before live inference

Each negative case needs a successful synthetic control and assertions about dispatch/persistence, not only error text. These are proposed checks, not executed results.

| Case | Required observable outcome | SDK observation / remaining work |
| --- | --- | --- |
| Identity-only or missing required scope | Zero model requests; permission-missing state | Direct scope checked internally; full required-scope assertion needs another seam |
| Bad signature/issuer/audience/nonce; changed subject | Zero usable credentials and inference | Source checks identity claims; test signed synthetic fixtures |
| Expired attempt or replayed callback | At most one code exchange; no second completion | Source has a finite sign-in deadline, settled callback state and exact loopback host/path checks; exercise replay after closure |
| Callback with duplicate state/code/client ID | Reject without activating a profile | Callback source explicitly rejects ambiguous values; test positive and negative cases |
| `response.failed`, `response.incomplete`, `error`, malformed event, EOF | Never report completion or publish partial text | SDK rejects terminal failures/interruption; do not attach `onDelta` for this smoke |
| Usage-limit 429, including failure after deltas | Pause admission; preserve safe code/request ID; zero retry/fallback | SDK sets zero retries; wrapper enforces one attempt |
| 503/unavailable or cancellation | Unavailable/cancelled receipt; no automatic reattempt | Preserve credentials on transient errors; a later explicit run is separate |
| Refresh rotation/JWKS outage | No use before verified identity, no reuse of spent refresh token | Encrypted checkpoint support observed; fault-injection verification required |

The stream implementation already forces the official API origin, prevents redirects, neutralizes organization/project headers, uses zero retries, limits accumulated text and accepts only terminal completion. It returns text without provider usage, limiting budget evidence. [Stream implementation](https://raw.githubusercontent.com/openai/sign-in-with-chatgpt-devkit/main/packages/local/src/responses.ts)

A sharing usage-limit error is not evidence of the whole plan being exhausted, nor a known reset time. Link the usage page; do not retry, reauthorize or change billing to evade it. Temporary 503s retain credentials; this one-shot evaluator still does not retry automatically. [Error semantics](https://developers.openai.com/siwc/token-sharing-open-source/errors-and-recovery.md)

## Smallest dependency qualification and alternatives

Observed package: private local workspace `@siwc/local` version 0.1.0; Node >=22; direct runtime declarations `jose`, `openai`, `proper-lockfile`. The repository root requires Node >=22.12.0 for its tooling. Do not assume `npm install @siwc/local` works or run root example installs. [Local manifest](https://raw.githubusercontent.com/openai/sign-in-with-chatgpt-devkit/main/packages/local/package.json), [root manifest](https://raw.githubusercontent.com/openai/sign-in-with-chatgpt-devkit/main/package.json)

If adoption becomes eligible, freeze one reviewed commit and minimal workspace dependency closure, preserve notices, record hashes/lockfile, validate license compatibility and exact advisory exposure, inspect recent maintenance and replacement cost, then run synthetic tests. No exact commit or current vulnerability scan was obtained here; no maintained/safe claim follows merely from official ownership. The cookbook names an older source pin, which is evidence of documented integration rather than a reason to pin that older revision blindly.

| Alternative | Boundary depth and decision |
| --- | --- |
| Official local SDK | Deep auth/session/stream boundary, but license, Node, encryption and missing receipt metadata block ready adoption |
| Independent Python OAuth + official OpenAI Python SDK | Reuses Python/JWT environment; official inference transport, but adds an uninstalled SDK and leaves callback/rotation validation to Raggard |
| Independent Python OAuth + existing HTTP client | Smallest dependency delta; greater local protocol burden; viable if synthetic tests prove the narrow state machine |
| Codex app-server | Adds an agent runtime and history semantics the test does not need; disallowed as production dependency and unnecessary for this smoke |

We accept SDK-specific code only inside a disposable evaluator in exchange for useful protocol qualification; we do not accept SDK wire types in production contracts. Current evidence favors the existing-Python candidate for this session, subject to its security review, rather than resolving an avoidable SDK license blocker.

## Synthesis decision and next step

Synthesis belongs to the lead comparing candidates. Candidate A should not be selected for implementation in its current unqualified form. Graft its observed callback exactness, encrypted pending-refresh handling, redirect suppression and strict terminal-stream requirements into the selected design's acceptance criteria.

Smallest feasible next step: finish the independent Python candidate's contract and synthetic authentication/stream tests using existing qualified libraries; keep all live credentials and requests disabled until secure callback readiness is established. This needs no redundant owner confirmation and no SDK installation.

Proposed verification commands after implementation (not run here): `node --test evaluation/oauth/chatgpt-plan-evaluation.test.mjs`; qualified upstream `npm run build -w @siwc/local`; `node --experimental-strip-types --test packages/local/test/*.test.mjs`. Exact environment and package pin must be supplied first. Completion evidence for this task consists only of repository reads, official source review and this design. No product requirement is marked implemented, no credentials/accounts were inspected, and no live model call or test was executed.
