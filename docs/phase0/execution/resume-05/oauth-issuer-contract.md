# Bounded callback issuer compatibility

RG-P0-OAUTH-ISSUER-05 is a compatibility correction under RG-P0-OAUTH-04. Requirement references remain FR-10, CORE-015, CORE-016 and CORE-017. No production requirement or billing permission changes.

## Observed trigger

The live receipt records one unknown-parameter rejection and no token, catalog or response attempts. The owner's browser response identifies the extra field as `iss`, with the expected public OpenAI issuer. No callback URL, authorization code, state, client ID or other callback value is retained here. The expired attempt is not reused.

The official OAuth issuer extension supplies an authorization-server identifier. [RFC 9207 section 2.4](https://www.rfc-editor.org/rfc/rfc9207#section-2.4) requires exact comparison with the expected issuer when this field is present. [OpenAI discovery](https://auth.openai.com/.well-known/openid-configuration) gives the issuer `https://auth.openai.com`. It does not currently advertise support through `authorization_response_iss_parameter_supported`. RFC 9207 permits a local policy for a server that sends the field without that advertisement.

## Selected correction

The existing domain is a single-use pending OAuth attempt with a fixed trusted issuer and typed rejection categories. Keep that structure and the existing parser return shape. Recognize one additional known scalar field, `iss`. When present, its decoded value must equal the already pinned issuer exactly. Reject empty, different, malformed, duplicated and encoded-lookalike values before a token exchange. A missing issuer remains allowed for the previously supported callback shape because metadata does not require its presence.

The alternative of ignoring all additional parameters matches the general OAuth extension rule but broadens this local profile unnecessarily. It is not selected. The alternative of requiring `iss` on every response would change the previously accepted documented shape without provider metadata support. It is not selected.

The accepted design's unique-known-scalar rule remains in force. This note explicitly defines the new known scalar and its validation. State, PKCE, nonce, client binding, replay, expiry, exact loopback target, header/body restrictions, fixed destinations, JWT verification, grant checks, memory protections, billing controls and all existing size/time bounds remain unchanged. No security exception or new provider endpoint is authorized.

## Verification before integration or login

- Preserve a failing-before test for a valid synthetic callback containing the exact issuer.
- Verify absent issuer remains compatible, including returning registration and matched consent denial.
- Reject wrong issuer, lookalike/trailing-slash/alternate-scheme forms, empty or duplicate issuer, wrong state with valid issuer and replay.
- Assert no token/catalog/inference dispatch for rejected inputs and no callback values in diagnostics.
- Keep arbitrary unknown parameters rejected. Add one fixed issuer-mismatch diagnostic category if needed.
- Exercise the actual listener with synthetic data, run the existing OAuth and memory regressions, and obtain fresh independent security review.

The initial live retry remains authorization-only. It is not an inference allowance, billing verification, model selection or production authentication acceptance. Paid evaluation spending stays at $0.
