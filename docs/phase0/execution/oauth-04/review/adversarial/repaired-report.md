# RG-P0-OAUTH-04 adversarial repair review

Read-only fresh review of the full 1,001-line repaired evaluator and full unchanged memory guard. No product source was changed. Prior reports/probes/evidence remain intact.

Reviewed source hashes:

- `/tmp/raggard-oauth-04/review/repaired/oauth_eval.py`: `283521f2f88782822fbb488c134b754a5ce2731a9234df6b890b101bdc7ca3b5`
- `/tmp/raggard-oauth-04/review/repaired/memory_guard.py`: `6db69ea721fed655ab38b7ddd803006a6a9847964fc2776ab7ef02bbbd5c38a2`

Fixture coverage remains deliberately reduced: names and counts only, no raw regression payloads or assertion bodies. Repaired corpus: 950 lines, 50,040 bytes, 47 test names. Existing regression tests were not executed by this reviewer. All probes below used the existing locked `/tmp/raggard-resume-02/candidate-venv/bin/python`, synthetic data, and local processes/sockets only. No credentials, stored credentials, OAuth, paid calls, source edits, gate changes, external reviewers, or dependency installs.

## F1 closed — absolute transport deadline

`repaired_probe.py` reruns the earlier real standard-library header-parser probe against repaired source. The immediate positive control succeeds in 0.022 seconds. Slow headers are now interrupted at 0.100 seconds for a configured 0.1-second total budget; the tolerance assertion is 0.09–0.2 seconds. Both make one synthetic discovery request and no token/catalog/inference/revocation requests. Exit code: 0. Exact output: `repaired-probe.json`.

The scoped alarm now covers TLS-context/connection construction, request writing, response-header parsing, and body/stream consumption. The credential-free supervisor provides a second operation deadline if native work prevents prompt Python signal handling. Neither mechanism introduces a fork after protection: `_supervise()` forks at line 900, then its child calls `run_smoke()`, which calls the memory guard at line 806 before any credential exchange. The only pipe writer serializes exactly S/F, a fixed endpoint index 0–5, and newline; no URL, token, response, exception, or dynamic identifier enters this IPC. The parser permits at most twelve frames and rejects inconsistent active-operation transitions. Request reservations, completed writes, and uncertain writes are distinct; initial registrations cannot invoke inference. Cancellation sends SIGTERM and allows a finite cleanup grace before SIGKILL. No additional credential or isolation bypass was established.

## F2 — completed operation can be reported as a network timeout after parent scheduling delay

Location: `/tmp/raggard-oauth-04/review/repaired/oauth_eval.py:938` (with child completion observed only afterward at lines 940–942, and queued finish frames processed at lines 955–969).

Motivating quote: `if network_deadline is not None and now >= network_deadline: return stop("network_deadline_exceeded")` is evaluated before `os.waitpid(pid, os.WNOHANG)` and before pending completion frames are read.

Concrete trigger: the parent reads the start frame, then is descheduled while the child finishes the operation within its budget, writes the finish frame, prints its success result, and exits successfully. When the parent resumes beyond its remembered operation deadline it prints a contradictory timeout with unconfirmed cleanup and returns failure, without first observing that the worker already finished.

Mechanism: `active`/`network_deadline` are stale until the pipe is drained. The timeout branch precedes both queued finish processing and child-exit observation, so healthy work can be classified as overdue. This is a conservative availability/reporting failure, not a deadline bypass or secret disclosure. The observable contradiction is reproducible without an external peer or credentials. A healthy control is necessary because the probe replaces OAuth work entirely with fixed status frames.

Callers/guards checked: the real `_supervise()` loop, its fixed frame parser, `stop()`/SIGKILL/waitpid behavior, and child success exit path. The absolute child alarm does not prevent the parent's stale-state classification after the operation completed. The 750-second outer limit is not involved.

Verification: `watchdog_probe.py` patches only the synthetic child operation and injects a parent scheduling pause at the loop's clock-read boundary. The child emits S, waits 0.02 seconds under a 0.1-second operation budget, emits F, and returns a successful sanitized receipt. Without a pause the supervisor returns 0. With a 0.15-second pause confined to the parent, the child prints `authorized_catalog`, after which the parent prints `network_deadline_exceeded` and returns 1. Both probe commands themselves exit 0; exact receipts are `watchdog-positive.jsonl` and `watchdog-delayed.jsonl`. The pause models scheduling delay; no production timing constant was edited.

Classification: FIXABLE. Observe/reap an already-exited worker before timeout classification; reconcile bounded queued finish frames before applying a stale active-operation deadline. No increased network grace is required to address the demonstrated completed-child case.

Severity: Low
Blocks: yes

The parent review's required calibration treats verified wrong status/CLI-exit behavior as a blocking correctness issue. The low impact label above describes the availability/reporting consequence and does not waive that gate. Native review outcome: `issues_found`.

## Verification commands

```text
/tmp/raggard-resume-02/candidate-venv/bin/python -I /tmp/raggard-oauth-04/review/adversarial/repaired_probe.py
/tmp/raggard-resume-02/candidate-venv/bin/python -I /tmp/raggard-oauth-04/review/adversarial/watchdog_probe.py
/tmp/raggard-resume-02/candidate-venv/bin/python -I /tmp/raggard-oauth-04/review/adversarial/watchdog_probe.py delay
```

The public-provider behavior, actual billing settings, model catalog, live consent, and production gates remain unverified by this review. The prior trusted-operator billing boundary is unchanged. No raw fixture inspection is implied by the source review or synthetic probes.

Recommendation: Accept F1 closure and fix F2 before closing this review because a delayed parent can report timeout and CLI failure after successful child completion.
