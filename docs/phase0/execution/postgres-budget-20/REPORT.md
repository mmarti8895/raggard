# Budget20: approved managed-child allowance verified

The owner-approved candidate managed-child deadline is implemented and the fresh live suite matches all 13 expected observations. All 173 affected regression tests, three preflights, six unchanged historical provenance cases and both signal-cleanup checks pass. This completes the bounded amendment and supplies fresh verification for the Credentials18 correction under the approved allowance. OpenSpec task 3.3 and full dependency acceptance remain incomplete.

## Approved scope and implementation

[Approval](approval.json) binds the exact [Timing19 proposal](../postgres-timing-19/PROPOSED-CONTRACT.md) SHA256 e7b8d12a8ca3102f32a232b76ab4da2596fd915e260c1a83b36c84bb6c745f69. Only the pgdg16-alias managed stalled child receives five seconds. Candidate unclosed and both historical-profile modes retain three seconds. The timer still starts before process launch and includes complete proof/activation. The pool close timeout remains 0.5 seconds; resource, output, process-group and cleanup controls remain intact. The normal suite's external launcher remains timeout --kill-after=20s 90s.

A per-case bounds map drives actual dispatch. Each process record includes timeout_seconds, and its standalone JSON is rewritten before aggregate evidence is persisted. This replaces the ambiguous scalar that formerly described every child as three seconds. Eight dependent hashes were propagated in order; no artifact version or historical binding changed.

Tests exposed a preexisting false-pass edge: the unchanged classifier accepts complete managed events plus exit0 even if timed_out=true. A narrow caller check now converts only that timed-out managed pass to setup_failure. Existing failing classifications, the unclosed control and the classifier body are unchanged. This enforces the approved timeout-cannot-pass invariant without expanding accepted outcomes.

Pstack Model the Domain kept deadline selection adjacent to the real case dispatch and authoritative evidence. Fix Root Causes preserved the measured startup/close evidence without asserting that the new allowance proves the original failure's cause. One worker owned scratch qualifier/tests; lead integrated source/pins; a native independent specialist used focused gstack review guidance.

## Behavioral tests and review

The six new methods capture the real qualifier orchestration with stdlib fakes across both profiles. Red has four expected failures: candidate budget, historical evidence shape and the false-pass edge in both profiles. Final green passes all six. An initial fixture warning and rerun chronology are preserved rather than credited as implementation failures.

The worker detected seven mutations. Independent review repeated the tests and detected eight mutations, including wrong dispatch, wrong recorded budget, missing standalone rewrite and overly broad reclassification. Exact baseline comparison confirms that process supervision, proof functions, child connection/close logic, original classifier and historical test bodies remain unchanged.

The full affected regression count is 173: budget6, credentials5, observation13, candidate37, historical guard11, namespace21, index profile23 and index57. Candidate37 includes bounded synthetic marker compilation and verified native libpq loading; it is not an entirely inert test suite. Namespace and index preflights verify their updated source chain. Their earlier live matrix receipts stay bound to their preserved source; pin-only changes do not relabel those as reruns.

## Fresh live results

The normal candidate run exited0 with expected_observations. Nine cases return pass; four expected behavior_failure controls reproduce existing dependency defects. This is not a claim that all dependency behaviors are correct.

- Managed: timeout_seconds=5, exit0, timed_out=false, duration3.153 seconds; explicit_close then error_propagated observed.
- Unclosed: timeout_seconds=3, supervised termination at3.049 seconds; accepted startup and a cancelling unfinished worker support the expected behavior_failure.
- All normal shutdown predicates pass: owned PostgreSQL process, pidfile and PostgreSQL socket absent.
- SIGTERM: observer0, qualifier143 after one completed prepared case; all cleanup checks pass, no forced kill/fallback.
- SIGINT: observer0, qualifier130 after one completed prepared case; all cleanup checks pass, no forced kill/fallback.
- Six original historical provenance cases pass via the clean launcher. They load the verified historical libpq for provenance but start no historical server.

[Commands](commands.json) and [observed tool receipt](execution-receipt.json) record the actual outer launcher. Child receipts alone do not independently attest that wrapper. [Raw-file hashes](native-receipt.json) bind 64 copied top-level artifacts; database directories are excluded. [Source hashes](source-receipt.json) bind 18 final files. Standalone and aggregate child-budget records agree.

## Limits and current state

These are local development observations, not reference benchmarks or proof that five seconds always suffices. The earlier three-second failures and diagnostic remain preserved; they are not rewritten as successes. Host trust, concurrent same-user mutation and credential-lookup observation limits remain unchanged. Successful signal checks cover interruption after a completed prepared case, not arbitrary cancellation at every instruction.

Current verification resolves Credentials18's missing successful normal/SIGINT evidence under the newly approved budget. Its frozen blocked report remains an accurate snapshot of the earlier three-second attempt. The current state is recorded here and in STATUS/backlog. No further budget increase is authorized. The async-flat index finding, broader PostgreSQL/integration contracts and remaining artifact/security/license/containment/model/reference-host requirements still block whole dependency acceptance. OpenSpec remains **4/17**; no whole-task checkbox is completed.

No user-local commands were needed. No paid call, sign-in, real credential inspection, upgrade, push, merge, deploy or publish occurred. Recommended next engineering work: resolve the retained async-flat index behavior and remaining exact integration contracts without waiving their gates.

## Final evidence audit

The independent [actual audit](security/actual-review.json) passes: all 64 raw artifacts and 18 source snapshots match, all budget records agree, and normal/signals, 173 regressions, six historical cases and three preflights are verified. Earlier Credentials18 and Timing19 frozen manifests remain unchanged. The outer launcher evidence is explicitly relayed from the observed lead tool call, not claimed as independent kernel attestation. No findings remain for this bounded amendment. Planning passes 170 requirements, 42 tasks and eight negative controls; strict OpenSpec validation and git diff --check pass.
