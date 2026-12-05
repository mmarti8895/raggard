# RG-P0-OAUTH-04 evaluation CLI

This is temporary evaluation tooling, not a production provider or runtime dependency decision. One public `run_smoke()` operation authorizes one registration, verifies its identity and both required usage grants, selects the first visible returned model, and revokes the renewable session during cleanup. It never imports existing credentials, refreshes a token, retries, calls tools, or accepts arbitrary prompts/models/destinations.

Use the existing locked candidate environment; its reconstruction and dependency evidence are documented in `evaluation/dependencies/RESUME-02.md`. The first live operation must be authorization-only. After independent review, the lead can launch the following command from a sanitized environment:

```sh
env -i PATH=/usr/bin:/bin /tmp/raggard-resume-02/candidate-venv/bin/python -I /home/mars/Desktop/projects/raggard/evaluation/oauth/oauth_eval.py smoke --authorize-only
```

This prints one fresh official authorization URL and waits for manual consent in a browser on the same host. Never redirect or tee live stdout into evidence: its initial URL contains ephemeral flow state. Never paste a callback URL or token. The loopback listener receives the callback itself. The CLI emits a redacted JSON receipt after cleanup.

The default operation (no arguments) only displays help. A later smoke requires an already verified saved registration and the explicit flag `--confirm-plan-only-no-paid-credits`. That flag is the operator's assertion that this registration can use the plan and cannot spill into paid credits. It does not verify provider billing settings or certify future charges; receipts state `billing_verified: false` and `paid_cost: unknown`. Do not infer this assertion from a generic $0 budget instruction. Authorization-only performs zero inference requests.

## Bounds and custody

The CLI runs the credential-holding worker beneath a credential-free supervisor. Callers must use the CLI for hard native/DNS deadlines; direct `run_smoke()` is a main-thread operation with scoped POSIX signal deadlines but no independent parent. The supervisor receives only fixed three-byte network start/finish frames with a six-value endpoint index. It enforces 15-second ordinary network limits, 60-second inference limits, and a 750-second whole-worker limit. A hard kill cannot promise revocation or request completion: its receipt explicitly says both are unconfirmed/unknown and provides the public settings link.

Before a listener or network request, the copied reviewed `memory_guard.py` disables core dumps and dumpability, locks current and future memory, and checks hibernation configuration. There is no bypass flag. The reviewed guard source SHA-256 is `6db69ea721fed655ab38b7ddd803006a6a9847964fc2776ab7ef02bbbd5c38a2`.

Other fixed evaluation ceilings include 600 seconds for consent, 100 callback connections, 8 KiB callback headers, 1 MiB response bodies, 64 KiB SSE events, 2,048 events, and 4 KiB accepted output. Every endpoint permits one attempted request only. Revocation gets a fresh bounded cleanup window. These are evaluation ceilings, not approved production workload limits. `max_output_tokens` is omitted under the explicitly deferred generation-cap check; a local deadline is not a provider generation cap.

The owner-only registry lives at the passwd home directory's `.local/state/raggard-oauth-evaluation`, outside the repository. It contains the stable host identifier, `eval-1` label, fixed issuer, issued client identifier and SHA-256 identity binding. An issued but unverified client can be retained with a null digest after failed exchange so a restart does not create another client. No token, raw subject, email, nonce, verifier, authorization URL, or callback is persisted. Locking, no-follow directory/file access, regular-file/owner/mode/link checks, atomic replacement and fsync protect the registry and admission/outcome records.

Receipts distinguish `request_attempts`, `request_writes_completed`, `request_writes_uncertain`, per-endpoint HTTP status and bounded usage. `inference_requests` counts completed client HTTP request writes; it does not prove provider acceptance. A partial write remains explicitly uncertain. An admission record says `admitted`, never `completed`, and must be durably written before inference. The model identifier is validated bounded ASCII and is the only provider-supplied string persisted directly; other provider text stays out of receipts.

## Callback diagnostics

Receipts include `callback_diagnostics`. Its status is `not_started` before the listener exists. An available worker receipt uses `available` and a fixed `rejections` map. Each count saturates at 100. Direct parser calls do not increment counts. A hard supervisor kill reports `unavailable` and omits the map.

The fixed categories describe the first failing check. They do not contain received parameter names, values, lengths, headers, URLs, tokens, or exception text.

| Category | Check |
| --- | --- |
| `attempt_unavailable` | The attempt expired or was consumed. |
| `request_format` | Request framing, encoding, method, version, or request-target bound. |
| `callback_target` | Callback path, fragment, or percent-escape syntax. |
| `header_shape` | Header syntax, duplicate headers, or header-count bound. |
| `authority_or_body` | Exact Host or forbidden request body framing. |
| `query_shape` | Query parsing or field-count bound. |
| `duplicate_parameter` | Repeated query parameter. |
| `unknown_parameter` | A query parameter outside the existing allowlist. |
| `code_shape` | Authorization-code scalar format or bound. |
| `state_shape` | State scalar format or bound. |
| `client_shape` | Client-identifier scalar format or bound. |
| `error_shape` | Provider-error scalar format or bound. |
| `provider_text_shape` | Scope or optional provider-text format or bound. |
| `issuer_mismatch` | A supplied callback issuer does not exactly match the pinned issuer. |
| `state_mismatch` | State does not match this attempt. |
| `response_conflict` | Missing success data or conflicting success and error fields. |
| `client_binding` | Invalid issued client or changed returning client. |
| `consent_denied` | A state-matched provider denial consumed the attempt. |
| `request_incomplete` | The listener stopped reading an incomplete or over-budget request. |
| `connection_error` | Reading the accepted connection failed. |

The browser still receives the generic rejection text. Diagnostics describe received loopback traffic and do not prove its origin. No callback acceptance rule, identity check, billing gate, or bound changes for diagnostics. The diagnostics-only change did not identify the rejected field.

## Optional callback issuer

RG-P0-OAUTH-ISSUER-05 implements the [scoped issuer contract](../../docs/phase0/execution/resume-05/oauth-issuer-contract.md). A callback may omit `iss`. If the field is present, its decoded value must equal `https://auth.openai.com` exactly. No URL normalization, trimming, alternate scheme, or trailing-slash equivalence is applied. This exact comparison follows [RFC 9207 section 2.4](https://www.rfc-editor.org/rfc/rfc9207#section-2.4).

The same check applies before a matched provider denial consumes an attempt. Duplicate issuer fields and arbitrary unknown parameters remain rejected. State, client binding, PKCE, nonce, signed ID-token verification, replay, expiry, request bounds, memory controls, and billing gates retain their existing checks.

Receipts add the scoped contract hash as `source_doc_hashes.callback_issuer_contract`. The historical design and independent-review hashes remain intact. Synthetic verification covers exact and absent issuers, returning registrations, matched denials, malformed and mismatched issuers, wrong state, replay, and expiry. This correction has not performed a live login or established billing permission.

The issuer correction passed 54 OAuth tests in 18.543 seconds and seven memory-control tests in 1.624 seconds. Both actual synthetic CLI modes completed with confirmed cleanup and zero inference writes. Evidence is in `docs/phase0/execution/resume-05/oauth-issuer/`.

## Actual verification

```sh
/tmp/raggard-resume-02/candidate-venv/bin/python -I -m unittest discover -s /home/mars/Desktop/projects/raggard/evaluation/oauth/tests -v
```

The latest implementation run passed 41 tests in 10.317 seconds (implementation evidence `green-supervisor-scheduling.log`). Tests use locally signed synthetic RSA JWTs, an outbound HTTP boundary fixture, real loopback callbacks, a real standard-library HTTP parser for slow headers, and subprocess supervisor checks. No account, credential import, model service, or paid API was contacted. The copied memory guard also passed a real isolated-process integration check (implementation evidence `memory-guard-integration.log`). The lead preserves implementation and independent-review evidence under `docs/phase0/execution/oauth-04/` and reruns verification after repository integration.

Behavioral red evidence was captured before fixes: preflight refusal, malformed token type, denial descriptions, issued identifier compatibility, cleanup budget, truthful admission state, uncertain remote cleanup, absolute slow-header deadline, reservation/write accounting, saved-registration billing binding, supervisor network termination, and correct completion handling after parent scheduling delays. Registry test fixtures use private OS temporary directories, so writable repository ancestors cannot weaken or accidentally trigger the production registry gate. Behavioral red logs use the `red-*.log` names in the task evidence; failures are assertions about behavior, not import failures. Expanded passing JWT tests include duplicate claims/headers, wrong signatures, unsupported algorithms, ambiguous keys, key URLs, claim binding and missing grants.

Remaining limitations: no live consent/catalog/inference has been performed by this implementation agent; account eligibility, provider billing settings, consent delivery and live SSE compatibility remain unverified. Python cannot guarantee erasure of immutable strings. Privileged host compromise remains outside this single-user evaluation boundary. A hard termination can prevent remote revocation. Production isolation, budget, security and dependency gates remain unchanged.

RG-P0-OAUTH-DIAGNOSTICS-05 passed all 48 evaluator tests in 13.649 seconds. This includes the original 41 tests and seven diagnostic tests. The subprocess CLI test uses the real listener and supervisor with signed synthetic JWTs and replaced outbound transport. Diagnostic evidence is in `docs/phase0/execution/resume-05/oauth-diagnostics/`. This verification does not establish the cause of the live rejection or authorize another login.
