# Independent OAuth design review

Reviewer: native Codex `/root/oauth_design_judge`, fresh context, read-only. The lead persisted this review from the reviewer's returned message. No reviewer implementation, credentials, account actions or model requests occurred.

Select Candidate B conditionally. Neither candidate is ready for live inference.

| Rank | Design | Assessment |
|---|---|---|
| 1 | Isolated Python client | Smallest dependency delta; directly testable OAuth and stream boundaries; documented protocol compatibility. Keep strictly one-shot because it adds local security code. |
| 2 | Official local SDK | Strong upstream encapsulation, but license eligibility, Node qualification and Linux credential encryption remain unresolved. Its public interface omits full grants and usage evidence. |

The official DevKit license limits use to noncommercial purposes. Raggard's eligibility is unestablished, not proven incompatible. This is enough to defer this optional dependency, without blocking comparison of the existing-Python route.

## Conditions before credentials or inference

1. Enforce memory-persistence controls before receiving credentials. Verify effective core/crash-dump controls and prevention of plaintext swap/hibernation persistence. Fail closed; do not change host-wide settings automatically.
2. Require validated terminal completion, exact synthetic-output match and provider usage, or an explicit missing-usage outcome. Reject contradictory or duplicate terminal events.
3. Prove callback substitution/replay, JWT/nonce/grant rejection, fixed destinations/no redirects, credential-canary containment, expiry, failed/interrupted streams, audit failure, cancellation and second-dispatch denial. Include positive controls and actual dispatch counts.
4. Establish same-host callback delivery, trusted JWKS, identity and plan grants, account-specific model availability and allowance-only billing with no paid-credit spillover. Absence of an API-key fallback alone does not establish zero monetary spend.

A short-lived memory-only token process with verified Linux persistence controls and protected nonsecret host/client metadata is acceptable for this bounded evaluation. An identity digest remains pseudonymous private metadata; hashing does not qualify encryption. Python memory erasure and privileged-host compromise remain residual risks. Production credential, tenant, sandbox and budget gates are unchanged.

Reduce the design to one public `run_smoke()` operation, one registration, one internally selected catalog model and one fixed prompt. Keep authorization, catalog selection and cleanup internal. Defer refresh, account switching, generalized session APIs, credential import and reusable provider adapters. Retain stable registration metadata, bounded revocation and redacted evidence.

The reviewer read the repository policy/security and both designs and reviewed official public references. No behavioral tests were executed. The lead subsequently stopped at the observed browser blocker rather than representing this review as live qualification.
