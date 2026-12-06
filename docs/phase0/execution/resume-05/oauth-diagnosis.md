# Callback rejection diagnosis

The owner reported Authorization callback rejected in attempt 55617. A native read-only specialist checked the current parser against the official SIWC documentation and DevKit source. Synthetic documented callbacks passed. Unknown query parameters and a 2,049-character synthetic code were rejected. These are possible compatibility differences, not observed live causes. The listener keeps waiting after an unconsumed rejected callback.

The documented callback requires code and state, returns client_id for new registration and permits scope. The current evaluator accepts this shape. Official sources are https://developers.openai.com/siwc/token-sharing-open-source/sign-in#3-handle-the-callback-and-exchange-the-code and https://github.com/openai/sign-in-with-chatgpt-devkit/blob/main/packages/local/src/oauth.ts . No private callback, browser storage or credentials were inspected.

## Diagnostic design

Preserve the existing architecture, parse(raw) signature and every validation rule. Compare a private typed rejection carrying a fixed category with an instance-local reject method that also counts. Choose the typed rejection. Validation remains separate from listener accounting. The rejected method combines those responsibilities and counts direct parser probes as live requests.

The result shape adds bounded counts keyed by a fixed rejection-category enum. The browser response remains generic. No raw request, parameter names or values, lengths, headers, exception text or URLs enter diagnostics. A supervisor kill reports diagnostics unavailable instead of zero. This is an internal observability correction and does not authorize parser relaxation or another login before review.

The worker must write failing behavioral tests before implementation, preserve exact prior acceptance behavior, execute the actual CLI with synthetic callbacks and obtain independent review.

## Observed live rejection after diagnostics

The reviewed diagnostic evaluator ran as session 69874. The owner again reported callback rejection. The actual terminal and persisted receipt identify exactly one `unknown_parameter` rejection. All other rejection categories are zero. The attempt expired after 600,491 ms with exit 1. Token, catalog and response request counts are zero. No callback values or parameter names were retained.

The receipt is `oauth-diagnostic-attempt-outcome.json`, run `350edb7b39a74d98bb6af70d0af99748`. This establishes a query allowlist mismatch. It does not identify the extra field, prove a provider defect or establish that the later state/client/identity checks would pass.

The official OpenAI registration page still describes code, state, issued client_id and optional scope. Its DevKit selects recognized parameters without rejecting every additional query field. RFC 6749 section 4.1.2 requires clients to ignore unrecognized response parameters. The selected local design instead requires unique known scalar parameters. This policy difference needs an explicit reviewed compatibility decision; the diagnostic change did not authorize silently deleting the local guard.

The owner was asked to identify parameter names only from the rejected browser page. No URL, value, code, token or credential was requested. The client is stopped. Do not repeat the identical login while the mismatch is unresolved.

If the extra field is `iss`, RFC 9207 requires exact comparison against the expected authorization-server issuer. The public discovery document names `https://auth.openai.com` but does not advertise `authorization_response_iss_parameter_supported`. RFC 9207 permits a local policy for that case. This is a conditional design option, not an observation that the live field was `iss`.

Sources checked on 2026-12-05 UTC:

- [OpenAI registration and sign-in](https://developers.openai.com/siwc/token-sharing-open-source/sign-in)
- [Official DevKit callback implementation](https://github.com/openai/sign-in-with-chatgpt-devkit/blob/main/packages/local/src/oauth.ts)
- [RFC 6749 authorization response](https://www.rfc-editor.org/rfc/rfc6749#section-4.1.2)
- [RFC 9207 issuer validation](https://www.rfc-editor.org/rfc/rfc9207#section-2.4)
- [OpenAI public discovery](https://auth.openai.com/.well-known/openid-configuration)
