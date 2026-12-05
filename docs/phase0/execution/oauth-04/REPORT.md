# OAuth evaluator verification

Task `RG-P0-OAUTH-04` implements the bounded evaluation design selected in oauth-03. It supports FR-10, CORE-015, CORE-016 and CORE-017 qualification work. It does not complete these product requirements or open RG-GATE-IMPLEMENT.

The owner enabled full session access and instructed continuation. CUA still returned no browser, and Chrome DevTools reported a missing Chrome executable. The evaluator therefore prints a fresh official authorization link for a manual browser handoff on this computer. No browser was installed or configured.

## Implemented behavior

The [CLI](../../../../evaluation/oauth/oauth_eval.py) owns a single-use OAuth attempt, verified in-memory credentials, protected nonsecret registration metadata, fixed model selection and allowlisted evidence. It uses the existing pinned Python environment without a new dependency. The [memory guard](../../../../evaluation/oauth/memory_guard.py) disables ordinary core dumps and dumpability and locks current and future process memory before credentials. Production adapters and engine state are unchanged.

The first live invocation is authorization-only. It validates fresh state, PKCE, nonce, signature, issuer, audience and granted plan permissions, requests the account's model catalog and attempts refresh-token revocation. It sends no model prompt. Later inference requires a previously verified registration and an explicit operator confirmation based on that app's subscription-only settings. The generic $0 spending instruction is not that confirmation. Paid API keys and automatic fallback have no code path.

The supervisor receives only fixed endpoint start/finish frames. Absolute deadlines cover network phases, with an independent process bound for native stalls. Receipts distinguish attempts, completed writes, uncertain writes and HTTP responses. Successful inference requires a validated completed event and exact expected text; missing usage is explicit. A hard kill leaves request completion and revocation unconfirmed.

The provider `max_output_tokens` check remains deferred by the owner. Local time and byte ceilings do not prove a provider generation cap. Billing remains unmeasured; no paid allowance was authorized.

## Actual verification

- Integrated OAuth tests passed **41 cases** in 10.681 seconds. [Command and output](verification/oauth-tests.json).
- Integrated memory tests passed **7 cases** in 1.310 seconds. Positive controls use actual Linux kernel calls; denied paths cover unavailable or ineffective protection. [Command and output](verification/memory-tests.json).
- Planning verification passed all **8 negative controls**, preserving **170 requirements and 42 tasks**. [Command and output](verification/planning.json).
- Public discovery and JWKS returned HTTP 200. This proves public endpoint readiness, not account authorization. [Receipt](public-readiness.json).
- Source secret scan returned exit 0. The evidence scan returned exit 1 with two generic-key candidates. Both exactly match the recorded SHA-256 hashes of the CLI and its tests. No scanner rule was suppressed. [Triage](verification/secret-triage.json).

Behavioral red logs precede repairs for memory protection, token types, callback compatibility, cleanup, admission evidence, network deadlines, request accounting and supervisor scheduling. Synthetic HTTP fixtures, locally signed JWTs and loopback callbacks do not establish live-provider compatibility. The reference benchmark and production security gates remain unqualified.

Independent gstack engineering review and native adversarial review found the slow-header deadline defect, predispatch request-count defect and supervisor completion race. The implementation fixes retain the original bounds. Final review disposition is recorded in `review/report.md`. The scoped test-value audit retains the behavioral tests. External Claude review was not run under the native-agent and $0 restrictions; it is not claimed as completed coverage.

Pstack's Model the Domain principle kept pending authorization, verified identity and request accounting distinct. Prove It Works required real kernel and HTTP-parser controls, independent defect reproduction and an integrated rerun. The comment pass removed narration and retained public contracts and documented Linux constants.

## Remaining live checks and recovery

No live account grant, catalog or inference was observed when this report was prepared. Follow `task.json` and any `live-attempt.json` for the current handoff state. Authorization URLs, callback queries, tokens and raw identities never belong in this evidence directory. Registration and redacted receipts are stored outside Git in the private evaluation state directory.

Use [the evaluator guide](../../../../evaluation/oauth/README.md) and the existing locked-environment reconstruction instructions. A new attempt must reuse the saved host/client registration. Do not import existing Codex credentials, relax memory controls, or infer billing confirmation. Preserve the $0 paid cap. If revocation is unconfirmed, disconnect the app in ChatGPT's usage settings.

The observed repository HEAD before integration was `eeee78b`. The lead created no commit. No push, merge, deployment, publication, framework upgrade or new dependency installation occurred. Historical oauth-03 and resume-02 manifests remain snapshots of their own checkpoints.
