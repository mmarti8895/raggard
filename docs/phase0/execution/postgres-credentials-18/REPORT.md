# Credentials18: correction integrated; live qualification blocked

The normal and stalled qualifier connection paths now receive an explicit nonempty synthetic password. The change is exactly two DSN additions. Eight dependent source pins were propagated in dependency order and independently checked; artifact versions, guards, bounds, acceptance classifiers and original historical test bodies are unchanged. Requirements: CORE-009, CORE-011, CORE-012 and HUB-024; parent RG-P0-DEPS/OpenSpec3.3.

## Observed verification

- Behavioral red run: five tests with six expected password-absence subtest failures; failed-proof tests already passed. Green: five pass. Four missing/empty password mutants fail targeted tests; independent review repeated these checks.
- Integrated affected regressions: **167 tests pass** (credentials5, observation13, candidate37, historical guard11, namespace21, index profile23, index57). Candidate tests include bounded native-library loading and a synthetic compiled marker; they are not all inert stdlib tests.
- Candidate, namespace and index preflight-only checks pass. Six unchanged historical provenance cases pass through the clean host launcher; verified historical libpq is loaded, but no historical PostgreSQL server starts.
- New candidate normal run exits **2 / setup_failure**. Twelve of thirteen expected classifications match. The `stalled-unclosed` control retains its expected behavior_failure, backed by accepted startup and a cancelling worker. The unexpected result is `stalled-managed`: accepted startup, main error and a non-cancelling unfinished worker were recorded, but neither explicit_close nor error_propagated appeared before the unchanged three-second supervisor expired (3.041 seconds; child exit -15). Its stderr is empty. This is not a passing close mitigation.
- Owned normal-run shutdown passes all three checks: process, pidfile and PostgreSQL socket absent.
- The SIGTERM check already launched before the normal result was inspected passes: observer exit0, child143 after one completed prepared case, clean teardown, no forced kill/fallback. **SIGINT was not run after the actual failure.**

The supervisor deadline includes clean child startup, repeated verification, activation/import and behavior. The receipts contain no stage timestamps. Startup/provenance cost consuming the available time is a hypothesis, not an established explanation; the credential edit is not proven to cause the failure. No retry, deadline increase, expectation change or guard relaxation was made.

## Evidence and limits

[Source/pin review](security/final-review.json), [pin receipt](pin-receipt.json), [regression commands](regression/results.json), [observed results](observed-results.json), [raw native receipt hashes](native-receipt.json), and [frozen source identities](source-receipt.json) preserve the evidence. Fifty raw top-level files were copied; database data directories were not copied. Prior Probe17/Credentials15 sources and raw receipts retain their historical identities. Current namespace/index changes are pins only; their previous native matrices are not claimed as new-source reruns.

Synthetic construction tests establish explicit arguments and failed-proof ordering. They do not trace real credential-file lookup or prove its absence. No user credential files, model prompts, paid calls, upgrades, push, merge, deployment or publication were used. Host trust and concurrent same-user mutation limitations remain unchanged. All measurements are local development evidence.

Independent [actual-receipt audit](security/actual-review.json) passes: all50 raw copies match originals, all17 source snapshots match current reviewed files,167 test results and six historical receipts are consistent, and normal/SIGTERM teardown is verified. This validates evidence integrity; it does not turn the failed managed case into acceptance. Planning checks pass170 requirements/42 tasks and eight negative controls; strict OpenSpec validation and git diff checks pass.

## Remaining work

Credentials18 remains **blocked**, with no whole-task completion claimed. Freeze this failed run and define a bounded timing diagnostic for the managed child that separates verification/startup from close completion while preserving the existing deadline, verification, isolation and acceptance rules. Review any resulting correction before another native run, then complete both signal regressions as required. The separate async-flat index finding and broader dependency acceptance remain unresolved. OpenSpec stays **4/17**; task3.3 and downstream gates remain open.
