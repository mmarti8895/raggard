# Timing19: diagnostic complete; timing amendment awaits approval

The managed stalled-child diagnostic now records verification, activation, identity, close and teardown boundaries without changing the canonical qualifier. It completes this bounded diagnostic task for CORE-009, CORE-011, CORE-012 and HUB-024. It does not complete Credentials18, OpenSpec task 3.3 or dependency qualification.

## Implementation and review

Two independent design comparisons selected sparse markers in an exact-source-derived copy of stalled_child. Removing only the markers restores the original function text and AST. The canonical module globals and artifact paths remain intact; the compiled diagnostic uses its own filename and hashes. The existing process supervisor, clean pinned host, complete artifact proof, synthetic password, resource limits and total three-second deadline remain unchanged. No vendor code or source-pin chain changed.

The initial red run contains 12 missing-implementation errors. Later draft fixture errors are retained and explicitly identified in the worker report; they are not claimed as source bugs. Independent review found a real observer defect: a failed marker write could skip original cleanup. A failing behavioral test reproduced it. The correction defers recording errors after resources are owned, preserves original close/cleanup and then fails the diagnostic. Early recording failure remains immediate. No original exception is converted into success.

All 18 final tests pass in the integrated copy. Independent review repeated them and added seven late-marker BrokenPipeError cases, preserving close/listener cleanup. A separate audit killed all three mutations: accepting only the final marker, removing clean-environment enforcement and suppressing deferred recording failure. Inert child controls exercise the existing three-second timeout and output cap. These tests import no selected dependency or native library. Fake-module tests plus exact source parity establish the reviewed ordering; they are not a real selected-import trace.

## Single native diagnostic

The reviewed supervisor ran once with the exact retained candidate artifacts and a fresh private silent peer. No PostgreSQL server was started. The supervisor returned 0 after writing a receipt; its child was terminated with -15 at the unchanged deadline. That observer exit is not qualification success.

| Observation | Seconds |
| --- | ---: |
| Verification begin to end | 2.194672 |
| Activation begin to end | 0.351857 |
| Selected imports begin to end | 0.027171 |
| Identity observation | 0.001310 |
| First child marker to close begin | 2.671705 |
| Supervisor reported duration | 3.035 |

The final marker is close_begin. No close_end, loop-exit or cleanup-end marker was observed; the function is explicitly incomplete. The supervisor starts before the first child marker, leaving at most 0.328295 seconds of the nominal three-second budget when close began. The existing close call uses timeout=0.5, which is not a hard bound on all later teardown. No exact parent/child start offset was captured, and supervisor polling/termination permits duration beyond the nominal deadline.

After the supervisor waited for the child, the private socket filesystem entry remained, but the exact path had no matching live kernel Unix socket. This is scoped child/socket evidence, not an independent census of every process-group member. No cleanup code removed the inert socket or unrelated paths.

This is one instrumented local development measurement. Observer overhead is unmeasured. It shows that startup consumed most of this run's budget and that close was incomplete at termination. It does not establish the original Credentials18 failure's cause, prove that the password edit caused it, or prove a five-second allowance sufficient. Prior failed and passing qualification receipts remain unchanged.

The independent [actual-receipt audit](security/actual-review.json) confirms all four native copies, source bindings and timing calculations. The [amendment review](security/amendment-recommendation.json) finds no issue in the proposal but explicitly withholds permission to change the deadline until owner approval.

## Proposed next step

The [concrete amendment](PROPOSED-CONTRACT.md) proposes five seconds only for the pgdg16-alias candidate managed child. The unclosed negative control and historical-profile child modes retain three seconds. Close timeout, resource/output controls, complete verification and the normal launcher’s outer 90-second bound remain unchanged. Five seconds is a finite proposed allowance, not a guaranteed fix. Separate startup/behavior clocks add protocol complexity; further optimization currently lacks a measured internal target.

Changing the execution-budget control requires owner approval under AGENTS.md. No deadline or acceptance rule has been changed. After approval, behavioral tests, the complete source-pin review and fresh normal/signal qualification are required. If it fails again, preserve the result rather than automatically extending another deadline.

## Evidence and state

[Worker chronology](worker/report.json), [security review](security/final-review.json), [mutation audit](design/test-audit.json), [source bindings](source-receipt.json), [exact commands](commands.json), [raw diagnostic](native/result.json) and [measurements](measurements.json) retain the observed evidence. Both prior manifests were rechecked: Credentials18's 149 files and Probe17's 167 files match. Qualification code is unchanged. Paid spending remains $0; no login, model call, credential access, upgrade, push, merge, deploy or publish occurred.

OpenSpec remains **4/17**. Task 3.3, Credentials18's normal/SIGINT completion, the async-flat finding and broader acceptance remain pending. Recommended next task: owner decision on the proposed timing contract, then its reviewed implementation or a separately scoped unchanged-limit optimization.

Final planning checks pass: 170 requirements, 42 tasks and all eight negative controls. Strict OpenSpec validation and git diff --check pass. These checks do not change dependency acceptance.
