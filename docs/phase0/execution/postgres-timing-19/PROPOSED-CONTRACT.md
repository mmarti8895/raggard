# Proposed managed-child timing amendment

Status: proposed; not implemented or approved. This applies only to the PostgreSQL qualification evaluator, not production execution budgets or dependency acceptance.

## Observed problem

Credentials18's uninstrumented managed stalled-child case timed out under its existing three-second total-process limit. Timing19's one separately identified diagnostic also timed out: verification took 2.194672 seconds, activation 0.351857 seconds, and close began 2.671705 seconds after the first child marker. The supervisor starts earlier, so at most 0.328295 seconds of its nominal three-second budget remained at that marker. The existing pool close call has a 0.5-second timeout argument; that argument is not a hard bound on all subsequent teardown.

This measures the instrumented run only. Instrumentation overhead, exact parent/child start offset and the original failure's cause remain unverified. Five seconds is a proposed finite allowance to evaluate, not an empirically proven minimum or guarantee of success.

## Proposed change

Change only the `pgdg16-alias` candidate managed stalled-child total supervisor deadline from **3 seconds to 5 seconds**. Retain **3 seconds** for the unclosed negative control and both historical-profile child modes. All deadlines still begin before process launch and include interpreter startup, complete artifact verification, activation, connection behavior and teardown; do not add a readiness handshake, reset a timer or bypass verification.

Retain all other existing behavior:

- `pool.close(timeout=0.5)`, the silent-peer protocol and synthetic credentials.
- Pinned clean host `-I -B -S`, artifact/source identity checks and proof-before-activation.
- CPU, address-space, file, process/thread and output bounds, process-group termination and owned cleanup.
- Exact event-based classifiers and all 13 cases. A timeout or missing explicit_close/error_propagated still cannot pass the managed case.
- The normal-run launcher remains `timeout --kill-after=20s 90s …`. This outer bound is enforced by that launcher, not internally by qualify.py. It is not increased.
- No package change, credential access, security waiver, paid call, publication or dependency acceptance.

The implementation should select the total deadline at the existing two-child dispatch point. Record the selected deadline in evidence. Propagate the resulting qualifier/source-pin chain without rewriting historical evidence or original historical test bodies.

## Alternatives considered

1. Keep 3 seconds and perform further verified-input optimization. This avoids changing the limit but requires a separate evidence-backed optimization design; the current measurement does not identify removable verification work.
2. Split startup and behavior into independent timers. This provides clearer accounting but adds a handshake/state boundary and changes more supervision behavior. It is unnecessary for the proposed bounded evaluation.
3. Managed-only 5 seconds. This is the smallest code/control-scope amendment and preserves the existing unclosed negative-control window. It still requires explicit approval and fresh qualification; it is not a finding that the dependency behaves correctly.

## Verification after approval

Write failing behavioral tests for candidate managed 5 / unclosed 3 / historical 3 selection and unchanged event classification. Add profile-specific budget-selection coverage. Implement the minimal evaluator change, propagate all affected source pins and obtain independent code/security review. Run affected regression tests and exact-input preflights. Then execute a fresh 13-case candidate run with the existing 90-second outer launcher and both signal regressions; review raw results and cleanup. Preserve all prior failed receipts. If the managed case still fails, record that failure and stop rather than extending the limit again automatically. Task 3.3, Credentials18 and dependency acceptance remain pending until their own criteria pass.

## Approval boundary

[AGENTS.md](../../../../AGENTS.md) says not to automatically “Change approved security controls” and states “These operations require explicit approval.” The total-process deadline is an existing execution-budget control. Approval is needed for this concrete 3-to-5-second amendment; reading source, implementing the diagnostic and preparing this proposal did not require this additional approval.
