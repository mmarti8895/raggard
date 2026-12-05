# RG-P0-OAUTH-03-B — isolated Python evaluation CLI

## Decision and boundary

Use one short-lived CLI process with Python standard-library HTTPS, URL encoding, loopback serving, strict JSON/SSE parsing, and the existing hash-locked PyJWT 2.15.1 / cryptography 51.0.1 for signature verification. Keep this under evaluation tooling; do not add a product provider, import an agent framework, or promote these candidate dependencies to production. The lock already contains both packages; their installed public APIs support local JWK conversion and verified JWT decoding. Their presence does not close the repository's dependency-security gates.

Task references: FR-10, CORE-015, CORE-016, CORE-017, RG-P0-DEPS, RG-P0-RUNTIME. Depends on the owner-selected OAuth evaluation exception, verified public metadata, a same-host browser/callback path, reviewed synthetic tests, and subsequent explicit browser consent. Scope: one account registration selected per process, model discovery, then at most one fixed synthetic inference. Non-goals: production integration, RLM, tenant routing, account inspection, credential import, refresh daemon, benchmarks, arbitrary prompts/files/tools, paid API keys, and provider generation-cap validation. The last item is explicitly deferred, not passed. The domain contract's normal output-cap requirement and RG-GATE-IMPLEMENT remain unchanged.

## Current evidence and readiness

The lead's public discovery probe returned HTTP 200 at `2026-12-05T02:55:39.405295+00:00`; its hash and endpoint values are in `../lead/metadata-probe.json`. It advertises RS256, S256 and public-client token authentication. Its scope list contains identity/offline scopes but omits the two documented ChatGPT usage scopes. That omission neither establishes grant readiness nor proves that the separate documented flow is unavailable. Token-response authorization must decide. The initial sandbox DNS failure means the eventual CLI needs an approved network execution context; it must not weaken TLS or silently change endpoints to compensate.

No callback listener, JWKS retrieval, credential exchange, account eligibility, account-specific catalog or inference has been tested here. Browser loopback reachability and plan-only billing settings remain unverified. This is a feasible design, not a secure-live-connection pass. If JWKS, callback delivery, granted scopes, plan-only selection or the allowed network path cannot be established, stop before inference and preserve a redacted blocker.

## Wire contract

The official direct flow uses first-time `dynamic_agent_client`, a stable `ext_agent_host_id`, `agent_name_hint=Raggard`, and an issued callback client ID for exchange. Returning authorization reuses the selected issued ID. Bind fresh state, nonce and S256 PKCE to the exact `http://127.0.0.1:<port>/auth/callback` URI; only the port can vary between attempts. Request `openid profile email offline_access resource.invoke chatgpt.tokens.use.direct` and resource `https://api.openai.com/v1`. A new callback requires code, state and an issued client ID. Returning callbacks cannot substitute a different client. Exchange with the same resource, callback and verifier, without a client secret. Validate identity and granted plan permission before model access. [Registration and sign-in](https://developers.openai.com/siwc/token-sharing-open-source/sign-in.md)

Approved endpoint set, compared exactly against validated discovery:

| Purpose | Endpoint |
|---|---|
| Discovery | `https://auth.openai.com/.well-known/openid-configuration` |
| Authorization | `https://auth.openai.com/api/accounts/authorize` |
| Token | `https://auth.openai.com/api/accounts/oauth/token` |
| JWKS | `https://auth.openai.com/.well-known/jwks.json` |
| Revocation | `https://auth.openai.com/api/accounts/oauth/revoke` |
| Catalog | `https://api.openai.com/v1/models` |
| One inference | `https://api.openai.com/v1/responses` |

Discovery is data, not permission to contact arbitrary addresses. Reject endpoint changes, redirects, userinfo, query/fragment components, unexpected ports, percent-encoded authorities and lookalike hosts. Use `http.client.HTTPSConnection` with normal hostname/certificate verification, fixed destinations and no inherited proxy or token configuration. Never forward bearer headers across a redirect. Fetch and size-bound JWKS through this same transport; avoid `PyJWKClient`'s independent network-fetch policy. Unknown/ambiguous keys fail closed for this one-shot trial.

## Minimal application interface

Illustrative signatures, not implemented code:

```python
@dataclass(frozen=True)
class Registration:                  # persisted, nonsecret but private
    label: str
    host_id: str
    issuer: str
    client_id: str
    identity_digest: str             # hash of verified issuer/client/subject

@dataclass(repr=False)
class PendingAttempt:                # memory only, single use
    state: str
    nonce: str
    pkce_verifier: str
    redirect_uri: str
    selected: Registration | None
    expires_at_monotonic: float

class EvaluationSession:             # nonserializable, redacted repr
    def discover_models(self) -> tuple[ModelChoice, ...]: ...
    def smoke_once(self, model: ModelChoice) -> SmokeResult: ...
    def close(self) -> CleanupResult: ...

def authorize(selected: Registration | None,
              policy: EvaluationPolicy) -> EvaluationSession: ...

# Proposed invocation: no prompt, token, secret or endpoint arguments.
# python -I <reviewed-absolute-evaluation-script> smoke --registration eval-1
# Start listener -> Continue with ChatGPT -> validate -> show catalog ->
# choose a returned model -> exactly one fixed synthetic response -> close.
```

`EvaluationPolicy` is reviewed configuration, not model output: paid-key use false, retries zero, model calls one, tools zero, fixed synthetic input, explicit finite callback/network/stream/body/event/output limits. Default CLI behavior is offline help or synthetic tests; only `smoke` begins OAuth. The live path exposes no generic HTTP, prompt, file, shell, plugin or function-calling API. Model selection accepts only a catalog item bound to this session; it cannot substitute an endpoint or bring credentials from another registration.

## Security state machine

1. **Prepare and bind.** Hold an exclusive per-registration process lock. Persist a random `urn:uuid:` host identifier once, before first authorization; keep host lifecycle independent of process restarts. Use an owner-only directory outside the repository and atomic, symlink-safe owner-only record replacement. Store host ID, stable registration label, issued client ID, issuer and a domain-separated SHA-256 digest of canonical verified issuer/client/subject fields. Never persist raw subject or email. Hash binding minimizes data; it is not encryption-at-rest qualification. If even this pseudonymous registry is disallowed under the owner's encryption direction, require encrypted host storage before live registration. An incomplete first registration may retain its issued ID separately as *unverified*, never as an active identity. Do not create another client on every restart. UUID host IDs are supported, and are identifiers rather than credentials. [Overview](https://developers.openai.com/siwc/token-sharing-open-source.md)
2. **Listen safely.** Bind only IPv4 `127.0.0.1`, retaining the socket before launching the browser. No `localhost`, `0.0.0.0`, tunnel, remote proxy, or manual callback/code paste. Require GET, the exact path, exact Host including selected port, no body, bounded headers/query and unique known scalar parameters. Reject duplicate state/code/client/error parameters and conflicting success/error responses. Constant-time state comparison precedes any exchange. Invalid unmatched traffic does not consume the valid attempt; valid matched success or denial consumes it once. Expiry/replay has no exchange effect. Silence default request logging; static callback responses use no-store, restrictive CSP and no external resources/referrers.
3. **Exchange and verify.** Use one form POST; parse bounded strict JSON, rejecting duplicate keys and invalid credential/expiry/scope types. Tokens stay private in process memory. Fix the JWT algorithm to RS256, require a nonempty `kid`, and select exactly one RSA verification key from the trusted JWKS. Reject embedded key URLs and unsupported critical headers. Enforce key purpose, algorithm, minimum RSA strength, signature, exact issuer, client audience, finite expiry/issued-at, nonempty subject and constant-time nonce. Require all core claims; validate `nbf` when present. Permit a bounded configured clock skew, never an expiry bypass. For multiple audiences require the issued client as authorized party; any present `azp` must match. Returning identity must reproduce the saved identity digest with the same issuer/client binding. The official validation example supports this pinned algorithm and required-claim approach. [Website ID-token validation](https://developers.openai.com/siwc/website.md)
4. **Authorize usage separately.** Require Bearer token type and token-response grants containing both `resource.invoke` and `chatgpt.tokens.use.direct`; callback scope is not authority. Do not treat an ID token, a Pro subscription statement, a client ID, or unverified access-token claims as sufficient. Missing grant means zero catalog/inference requests. Do not import existing Codex/ChatGPT credentials or read API-key variables. Keep the validated active identity visible using a local stable label; email is not a registration key. [Accounts and sessions](https://developers.openai.com/siwc/token-sharing-open-source/profiles-and-sessions.md)
5. **Discover and dispatch once.** After consent and verification, request the account's model catalog with this session's bearer. Parse `models`, retain `visibility=list`, and select the returned `slug`; do not assume examples are available. POST only `{model, input: [{role: "user", content: "Reply with the word READY."}], store: false, stream: true}`. Require the completed terminal event for success; incomplete, failed, explicit error, truncation, cancellation and premature EOF are separate unsuccessful outcomes. [Models and inference](https://developers.openai.com/siwc/token-sharing-open-source/models-and-inference.md)
6. **End.** Stop dispatch on cancellation/expiry/revocation/error. No automatic retries, token refresh, model fallback or billing fallback. Close streams/listener; attempt one bounded refresh-token revocation during normal session cleanup, clear local credentials regardless, and report whether remote revocation was confirmed. Unexpected process termination cannot promise remote revocation; provide the public ChatGPT settings link. Do not retain tokens to improve retry convenience. Returning authorization can omit the discarded ID-token hint and use account selection while retaining its registration mapping. [Accounts and sessions](https://developers.openai.com/siwc/token-sharing-open-source/profiles-and-sessions.md)

The preview explicitly disallows `max_output_tokens`, so omit it. Local deadlines/byte limits constrain the client and are not a provider generation cap. Do not automatically add a different cap field or claim cost/output compliance from a locally closed stream. [Preview limitations](https://developers.openai.com/siwc/token-sharing-open-source/preview-limitations.md)

## Isolation, budgets and evidence

Run from a disposable working directory with a sanitized environment and approved interpreter. Disable core dumps; do not pass tokens through environment, argv, child-process launch, logs, result objects or fixtures. Avoid retained ID-token hints so browser command arguments never contain an ID token. The browser still handles ordinary OAuth state/code material; callback URLs must not be copied into diagnostics. Python cannot guarantee erasure of immutable token strings, and same-user debuggers/root remain residual risks. This single-user evaluation process is not a multi-tenant sandbox; it cannot enable production node isolation or RLM. It reads no repository/customer context and executes no model-supplied operation.

Use fixed local-test limits (for example a 10-minute consent attempt, 60-second inference deadline, 1 MiB network-body/event aggregate ceiling and 4 KiB accepted output) only as evaluation safety ceilings, not approved product workload limits. Bound incremental SSE framing, JSON depth, event count and request count; check a monotonic total deadline as well as each socket timeout to reject slow trickles. A credential-free supervisor should enforce the whole-worker deadline and kill it if DNS/network cleanup stalls; it receives only sanitized status. Prove these limits with adversarial tests before live use.

The $0 paid-API rule is enforced by having no API-key route and no fallback. Also avoid buying/enabling credits or silently allowing credit-backed overage. Inference is blocked until allowance-only use and disabled paid-credit spillover can be established through the provider's consent/settings path; a bearer token alone cannot prove that billing setting or future invoice. Record cost as unknown unless authoritative evidence establishes it. Official errors do not silently change billing paths, but that is not evidence of this registration's settings. [Errors and recovery](https://developers.openai.com/siwc/token-sharing-open-source/errors-and-recovery.md)

Persist an allowlisted redacted admission record before inference, then its outcome: task/run ID, source-doc and profile hashes, chosen model slug, synthetic-input hash, timing, request counts, HTTP status, bounded known error code, validated terminal status, reported usage and explicit deferred/unknown checks. No raw OAuth responses, headers, IDs/tokens, authorization URLs, callback query, JWTs, arbitrary error bodies or stdout exception repr. If admission evidence cannot be durably recorded, deny inference. Treat provider strings as untrusted terminal text; escape controls and never open links or run commands. This evaluation audit does not substitute for the product's transactional audit control.

## Acceptance and adversarial verification

Every negative case needs a valid positive control and assertions on actual dispatch counts, destinations, files and captured logs. Suggested future command: `<existing-locked-venv>/bin/python -I -m unittest discover -s evaluation/oauth/tests -p 'test_*.py'` (proposed path, not present or executed).

| Behavioral family | Required observations |
|---|---|
| Callback substitution/replay | Wrong/missing/duplicate state, expired attempt, changed path/Host, conflicting error/code, missing new client, changed returning client and replay produce zero exchange; one valid callback exchanges once. |
| JWT and permission attacks | Locally generated synthetic RS256 controls pass; altered signature, none/HS256, unknown/duplicate key, attacker `jku`, duplicate claims, wrong issuer/audience/azp/nonce/subject, expired/future claims and missing grants never reach models. |
| Endpoint containment | Redirects from discovery/JWKS/token/catalog/response, userinfo, deceptive suffixes, extra ports and invalid TLS never deliver a secret to another socket; benign fixed-endpoint fixture works. |
| Cross-registration isolation | Two same-email/different-client registrations cannot swap tokens or pending flows; bad reauthorization never overwrites a good mapping; model catalog items cannot cross sessions. |
| Persistence and leaks | Synthetic secret canaries are absent from audit, stdout/stderr, exception strings, environment/argv, supervisor IPC and every written file. Failed exchange leaves no active registration. Revocation failure is visible without token disclosure. |
| Stream and budget abuse | Fragmented/multiline SSE succeeds when valid; oversized/slow/deep/malformed content, 429/403, midstream usage error, EOF, cancellation, duplicate terminal events and attempted second call fail without retry/fallback. Verify supervisor termination and no further dispatch. |
| Injection and billing | Catalog/error/output text containing commands, URLs, ANSI escapes and credential requests stays inert. An available API-key canary cannot change destination, billing mode or dispatch behavior. |
| Audit failure | Failed admission persistence means zero inference POSTs; a valid admission permits exactly one. |

Completion evidence for this candidate: read-only contract/lock/API inspection and official-document review only. No tests, installations, account actions, registration, credentials or model requests were performed. Only this design and its source metadata were written. Recommended next step: compare candidates, independently review the chosen fail-closed state machine, implement offline tests first, then establish the callback/JWKS/plan-consent blockers before presenting a real sign-in path.
