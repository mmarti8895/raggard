# RG-P0-PG-BIND-16: denied-bind diagnosis

December 13, 2026. Parent RG-P0-DEPS; OpenSpec schema spec-driven, task3.3 pending and progress4/17. Requirements CORE-009/011/012 and HUB-024 receive bounded diagnostic evidence, not dependency acceptance.

## Change and verification

The index guard now records at most four denied bind events and sixteen frames per event. It records fixed socket/address classifications and allowlisted source identifiers, not arbitrary arguments, addresses, locals, source lines or exception text. Unknown frames are redacted. Recording failure retains denial and sticky failure. A separate audit.json is written from finalization covering dependency activation, server identification, fixture import, execution and result writing. Nested finalization preserves the guard check even if bootstrap checking or audit persistence fails. Storage failure still means missing receipt and failed execution.

Only index.py, its behavioral tests and the interruption observer's entry pin changed. The fixture, selected dependency bytes, namespace runner and native limits remain unchanged. Two read-only designs selected the existing guard as the recorder owner. One scratch worker implemented the coupled delta; lead integrated exact bytes. The data model and alternative comparison are in design.json.

Failing-before evidence contains38 tests with3 failures and14 errors for missing diagnostic/finalization behavior. The final40-test suite passes in worker, integrated and independent security runs. The two supplemental tests were added after initial green, not represented as earlier red evidence. Tests include a real CPython audit hook that denies an inert socket bind before a listener exists, hostile argument redaction, event/frame caps and early/late failure persistence. Socket creation required approved execution outside the normal socket-denying sandbox; no selected dependency/server ran in those synthetic checks.

Independent code/security review finds no material issues or guard widening. All11 integrated source hashes and the downstream observer pin match. Comment review reports zero new findings. Reviewed source snapshots, logs and receipts are retained alongside this report.

## Actual diagnostic result

The final exact-input preflight passes for38 wheels,1992 installed members and the combined prefix. The initial prerequisition preflight used an invalid run-directory name and was rejected before activation; its corrected supported name passed. Both are retained in prerequisite-preflight.json.

The fresh native command in native-receipt.json exits2/setup_failure. Its matrix child exits1 after6.151 seconds without timeout or forced kill. [audit.json](native/audit.json) records exactly one denied socket.bind during fixture_run: family AF_INET6, address ::1 and port_zero true. The nearest frame is urllib3/util/connection.py line127, function _has_ipv6, called at module line137. Sixteen frames are retained with explicit stack truncation; there is no event overflow or capture failure.

The corresponding verified source uses socket.bind((host,0)) inside the IPv6 capability probe, catches Exception and sets HAS_IPV6 through _has_ipv6("::1"). Read-only source correspondence is in probe-source.json. This establishes the observed call's origin within this reviewed run and trusted-source assumptions. Frame names are diagnostic metadata and can be forged by arbitrary in-process code. This does not authenticate an adversarial caller, prove absence of native-network effects, or retroactively establish the origin of the earlier uninstrumented Index14 event.

The call was denied; final sticky failure remains fatal. The three positive case observations and expected async-flat dependency finding remain partial failed-run evidence. All six cleanup checks pass, with init/start/stop exit0. The exact sources and26 top-level native receipts are preserved; database data stays in the owned temporary run directory. No native retry or index interruption run follows this result.

## Parent blocker and independent progress

The diagnostic identifies a conflict between the selected dependency's import-time capability probe and the qualification rule that every attempted bind is fatal. No policy exception, vendor patch or fabricated capability value has been applied. A reviewed contract decision is needed before index qualification can advance.

In parallel, [Credentials15](../postgres-credentials-15/REPORT.md) completed its corrected-source128-case namespace regression and both SIGTERM143/SIGINT130 startup cleanup checks. Independent audit confirms exact source binding and cleanup. Startup signals do not verify interruption during SQL mutation or credential-environment restoration. No password-file access tracing or exposure claim is made. The unchanged legacy qualifier's credential correction remains separate work.

No OpenSpec checkbox completes. Broader artifact/license/security, containment, portability, model/billing and reference-host gates remain open. Paid evaluation stays$0. No push, merge, deployment or publication occurred.

[Independent actual-run review](review-live/report.json) verifies all11 source bindings and selected urllib3 2.8.0 bytes against both the wheel and installed snapshot. All four process receipts match. Recorded postmaster/matrix processes, socket and PID file were absent at review time. Diagnosis passes review; dependency acceptance remains withheld.

Final planning self-test passes170 requirements/42 tasks and all8 negative controls. Strict OpenSpec validation and git diff --check pass. [Final checks](final-checks.json) retain actual output. [Probe17](../postgres-probe-17/PROPOSED-CONTRACT.md) is reviewed as an approval-ready proposal after naming urllib3.util.connection explicitly. Its pending owner approval is bound to the digest in handoff.json; no classification exception is implemented.
