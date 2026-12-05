# Test-value audit: OAuth diagnostics

Complete scoped sweep: one evaluator test file and production owner; no unread candidates. Eight-minute discovery cap; stopwatch time not independently recorded.

Scope: the evaluator test file, its new seven tests and overlap with the original 41. The memory guard and its tests are unchanged. Report-only native spawned session.

Mechanical pre-filter: no assertion-free test methods, exact duplicate test bodies, suppression markers, source-grep inventories or export-list tests. All original 41 test method ASTs are unchanged. New expected category names are an independent receipt contract, not production-derived expectations.

Ready retirement candidates: 0. Production LOC removed: 0. Test LOC removed: 0. No source/test edits.

## Retain `test_callback_diagnostic_classification_preserves_parser_acceptance`
- Protects: Fixed rejection categories, preserved acceptance and direct-parser non-accounting.
- Fails when: Category mapping changes or invalid input is accepted.
- Why distinct: Prior callback tests rejected inputs but did not assert category precision.
- Seam: Parser boundary; no production-only seam.
- Green does not prove: Does not prove network handling or live provider acceptance.

## Retain `test_callback_diagnostics_count_listener_rejections_without_emitting_secrets`
- Protects: Real listener counts, persisted receipt, browser text and secret-canary exclusion.
- Fails when: Counters, generic response text or allowlisted receipt shape changes.
- Why distinct: Prior redaction tests did not cover new diagnostic fields or raw unknown keys.
- Seam: Existing outbound fixture and real loopback listener.
- Green does not prove: HTTPS, identity claims and process protection are synthetic or replaced.

## Retain `test_callback_diagnostic_counts_saturate_across_listener_waits`
- Protects: Counter saturation at 100 under actual loopback traffic.
- Fails when: Increment loses its clamp.
- Why distinct: No previous test exercised diagnostic accumulation across listener waits.
- Seam: Real listener; no new production seam.
- Green does not prove: Repeated wait is a defensive count-bound check, not a normal CLI lifecycle.

## Retain `test_callback_diagnostics_are_not_started_before_listener`
- Protects: Truthful pre-listener status in run_smoke result.
- Fails when: Status reports available before listener creation.
- Why distinct: Prior memory-preflight test checked refusal only.
- Seam: Existing memory-preflight replacement.
- Green does not prove: Does not prove the actual host memory-protection mechanism.

## Retain `test_callback_diagnostics_are_unavailable_on_hard_supervisor_kill`
- Protects: Killed worker cannot invent callback counts.
- Fails when: Supervisor reports zero or not_started instead of unavailable.
- Why distinct: Previous supervisor tests checked timeout and cleanup, not diagnostics.
- Seam: Existing supervisor argument, actual fork/kill, replaced worker.
- Green does not prove: Does not prove remote revocation after a real hard kill.

## Retain `test_synthetic_cli_reports_callback_diagnostics_after_real_loopback`
- Protects: CLI parser, supervisor, listener and serialized diagnostic receipt integrate.
- Fails when: Diagnostic field is dropped between run_smoke and CLI output.
- Why distinct: Direct run_smoke tests do not cross process stdout serialization.
- Seam: Existing synthetic outbound boundary; real CLI and listener.
- Green does not prove: No real OAuth, provider eligibility, billing or live transport acceptance.

## Retain `test_cli_billing_refusal_reports_listener_not_started`
- Protects: Actual CLI pre-listener billing refusal reports not_started and exits 1.
- Fails when: Early return omits diagnostics or proceeds to authorization.
- Why distinct: Discovered during review; run_smoke preflight tests bypassed _main.
- Seam: Real subprocess; no production seam or outbound replacement needed.
- Green does not prove: Does not verify the later supervised authorization path.

## Verification evidence

- Original baseline control:41 tests passed in12.304s (`base-original.log`).
- Initial candidate:47 tests passed in 13.837s (`green-tests.log`).
- Feature red control against prechange source:6 new tests ran;21 assertion failures, no collection/runtime errors (`feature-red-base.log`). These are new-feature tests, not a claim that the pre-feature baseline met the new contract.
- Five copied mutations each produced an assertion failure: uncapped counts, wrong category, false not_started, false unavailable and raw diagnostic contamination (`mutation-results.json`).
- Early CLI repair red:1 test failed in its missing-field assertion in 0.287s (`earlyfix-red.log`).
- Final frozen candidate:all 7 affected diagnostic/CLI tests passed in 1.319s (`final-targeted-green.log`).
- Implementation owner separately ran all48 final tests; this review independently ran47 before the one-line fix, then all 7 affected tests after it.
- Original default-sandbox attempt failed due socket EPERM and sandbox /tmp ownership. Preserved as `sandbox-failure.log`; not counted as product red evidence.

Exact executable/selection commands are in `mutation-results.json`; final command: `/tmp/raggard-resume-02/candidate-venv/bin/python -I -B -m unittest discover -s /tmp/raggard-resume-05/oauth-review/candidate-final/tests -v -k diagnostic -k cli_billing`.

Follow-up: retain these tests. No additional test retirement or source seam work is justified. No suppressed tests.
