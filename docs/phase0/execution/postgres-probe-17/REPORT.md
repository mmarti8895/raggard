# Probe17: approved expected-denied initialization

December 13, 2026. RG-P0-PG-PROBE-17 contributes to RG-P0-DEPS/OpenSpec task 3.3 and CORE-009, CORE-011, CORE-012 and HUB-024. Overall OpenSpec progress remains 4/17.

## Approved change

The owner approved the exact proposed contract with “Approved, apply.” [Approval](approval.json) binds SHA-256 8a50667c6f188eef5832a943942c6a6772deb8c2cd6d1d45a748eecca7abdf10 before implementation. The immutable proposal retains its earlier proposed-status text; approval.json records the subsequent authorization.

The runner now initializes urllib3.util.connection once after verified candidate activation and before fixture execution. Initialization has NEW, ACTIVE, COMPLETE and FAILED states. It verifies the pinned snapshot, target source, package inventory, imported source hashes and module origins/loaders. It rejects preloaded, repeated, nested, failed or incomplete initialization.

Every actual bind remains denied. Exactly one blocked AF_INET6 bind to ::1 with integer port0 can be classified expected_denied only after the verified initialization completes with HAS_IPV6 false and the two required source frames. Raw violations are retained; extra, different or late events remain fatal. No vendor function or capability value is patched. The initial audit record is persisted before readiness markers, and final audit/guard checks still run on ordinary exception paths.

Only index.py, its tests and the interruption observer's entry pin changed. The selected artifact versions, public fixture, namespace implementation, native/resource limits and broader acceptance gates remain unchanged. Source snapshots and exact hashes are in final-source and source-receipt.json. These checks rely on the existing trusted-host/trusted-runner/static-input assumptions; frame/module metadata is not hostile-code authentication and Python auditing does not mediate native libpq operations.

## Behavioral verification and review

The original 13-method red command omitted -S. Missing initializer failures were observed, but host bootstrap also affected existing guard checks. That confounded run is preserved, not presented as a clean full-suite baseline. A separate post-implementation replay of immutable Bind16 source under exact clean-env -I -B -S produces 3 failures and46 errors across14 new methods; its chronological limitation is explicit in baseline-replay/receipt.json.

The initial implementation passed54 tests. Independent test audit found three checks whose removal still passed that suite: external transitive module origin, changed selected-site transitive source and closed socket rejection. Three behavioral negatives were added. The final57 tests pass independently and in the integrated repository; each formerly surviving mutant now fails its corresponding new test. A mutation permitting bind was already caught by17 failures and9 errors. Code remained unchanged during those test corrections.

Independent security review found no implementation bypass, verified selected urllib3 package bytes against wheel/snapshot and checked all11 final source bindings plus the observer pin. Comment review removed one narrative test-class docstring; the integrated57 tests pass afterward. Evidence is retained in worker, baseline-replay, review-findings.json, test-audit, security-final and integrated-tests.log. Synthetic tests use generated inert modules and stdlib sockets, not selected package/server execution. Socket creation required approved execution outside the default socket-denying sandbox.

## Actual normal and interruption results

The fresh preflight passes for38 wheels,1992 installed snapshot members and the unchanged combined prefix. The normal run exits0 with observations_complete_with_dependency_finding. It records positive sync-flat, sync-HNSW and async-HNSW cases and the exact approved async-flat dependency finding. This is not four functional passes. Functional index and whole-dependency acceptance remain withheld.

Initial and final audit receipts retain raw [socket.bind] plus COMPLETE expected_denied classification and HAS_IPV6 false. The exact selected source hash and required nearest frames are retained. Bind permission was not granted or silently suppressed.

SIGTERM andSIGINT observations pass with parent exits143 and130. Both observe the verified child and exact loaded-extension backend before signaling. There is no forced kill or fallback cleanup. All six parent cleanup checks pass in each run. Signal evidence covers the bounded post-extension-load rendezvous with an open backend connection, not interruption during active SQL mutation or adapter setup. The initial probe denial/classification is preserved in both signal runs even where the child does not finish its final audit.

All75 top-level native/signal files are copied and hashed in native-receipt.json. Database directories remain in their owned scratch locations. commands.json preserves actual tool outcomes. These are local development observations, not reference benchmarks. No password-file access tracing, absence-of-egress guarantee, planner-use or ANN performance claim is made.

## Remaining work

The selected dependency's async-flat failure remains unresolved functional behavior. The approved probe classification does not waive it. The next separate approved engineering unit is the legacy qualifier credential correction, with explicit ownership of its full source-pin cascade and preservation of these frozen results. Broader native/license/advisory, containment, portability, model/billing and reference-host qualification remains open. Paid spending stays $0; no push, merge, deployment or publication occurred.

[Independent live review](live-review/report.json) passes the normal and both bounded signal observations against all11 frozen source hashes. Initial probe receipts persist in both interrupted runs; those children produce no final audit or completed matrix result. Broader functional and dependency acceptance remains withheld.
