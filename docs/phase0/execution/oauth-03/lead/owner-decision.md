# Owner authorization for subscription OAuth evaluation

Recorded 2026-12-04 America/New_York. The owner stated, "I have ChatGPT PRO, we could use Oauth and test the max_output_token logic later".

Use the official Sign in with ChatGPT flow for local Raggard evaluation. The owner authorizes using the included Pro allowance for this test route. Paid API spending remains $0. No API-key fallback, paid credits, account-token extraction, remote deployment or automatic subscription upgrade is authorized.

The max_output_tokens provider-cap test is deferred for this evaluation profile because the official preview rejects that request field. Its product acceptance remains pending. Do not silently mark the existing FR-10 budget requirement passed or weaken SECURITY.md. Call count, no-retry, timeout, input-size, received-byte, cancellation, credential isolation and policy checks remain in scope. Stopping an output stream is not a provider-side generation cap.

Prepare one synthetic request after fresh browser consent and model discovery. Record terminal completion and reported token usage. Do not send repository/customer data. Any larger experiment must respect the selected app's subscription usage allowance and cannot spill into paid API or purchased credits.

Official references checked in this session:

- https://developers.openai.com/siwc/token-sharing-open-source/sign-in
- https://developers.openai.com/siwc/token-sharing-open-source/models-and-inference
- https://developers.openai.com/siwc/token-sharing-open-source/preview-limitations
- https://developers.openai.com/siwc/token-sharing-open-source/profiles-and-sessions

Public OAuth discovery returned HTTP 200 at https://auth.openai.com/.well-known/openid-configuration. This proves endpoint readiness only. No account sign-in, grant, model availability or inference success is yet observed.
