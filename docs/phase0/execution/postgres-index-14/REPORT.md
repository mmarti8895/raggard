# RG-P0-PG-INDEX-14 — qualification paused

December 13, 2026. Parent RG-P0-DEPS; OpenSpec task 3.3 remains pending, total 4/17. Requirements CORE-009/011/012, HUB-024, FR-04 and FR-08 receive partial evidence only.

## Implemented and verified

The separate combined-prefix verifier/builder, four-case public adapter fixture, owned lifecycle and interruption observer implement the reviewed Index13 contract. Original native roots and historical/128-case fixture sources remain unchanged. Each supported Python entry uses the pinned host interpreter with `-I -B -S` and verifies inputs before candidate path activation; downstream source pins form an acyclic graph. The invoked reviewed launcher remains a trust root, not self-authenticating code.

Behavioral tests exposed cleanup, backend-continuity and test-oracle gaps; fixes and independent review are retained in profile-review, runtime-review and test-audit. The final Credentials15 correction supplies nonempty synthetic credentials to both index connection paths. Final synthetic checks pass: 23 profile, 29 index and 21 namespace tests (73 total). See [credential evidence](../postgres-credentials-15/REPORT.md) for the final source-bound results; earlier integrated logs have smaller historical totals.

Data-only preparation passed for the exact combined prefix: 2,015 file/link members, 211 directories excluding root, tree digest `a970beaf96363cadaaf2ce15458cde792a3b4776eb682d8030826d3b9f1be6d3`. Final preflight passed after credential repinning. No artifact upgrade or production dependency acceptance is implied.

## Observed native result — FAIL

The command in [live-main-receipt.json](live-main-receipt.json) exited 2 with `setup_failure`. The matrix child exited 1 after 8.065 seconds, without timeout, output limit or forced kill. [cases-result.json](live-main/cases-result.json) records one sticky audit violation, `socket.bind`; [matrix.stderr](live-main/matrix.stderr) ends with `Forbidden case attempts remain fatal`. The receipt records only the event name, not its arguments or originating stack. Its cause is unverified. No guard exception has been relaxed and no retry or signal run followed this failure.

The fixture emitted sync-flat, sync-HNSW and async-HNSW positive observations and the expected async-flat dependency finding. Extension creation and exact backend/vector mapping observations were recorded. These are observations from a failed run, not accepted functional index qualification. The adverse async-flat outcome is never a functional pass. No planner-use, recall or performance claim is made.

The server and client both reported 160016. The mapped extension was the exact combined-prefix vector.so with SHA-256 `2662baf4d36ea56132b6305e3e69ac9877cf0fc1f750c72ba9bea181b53861dd`. Init/start/stop exited 0. All six recorded cleanup checks passed: PID file absent, socket absent, owned process absent, no forced kill, no command cleanup errors and no surviving matrix process groups. These are recorded observations, not a claim of perpetual host state.

## Preserved evidence and next action

All 25 top-level regular run files are copied unchanged under live-main and hashed in live-main-receipt.json; the original database directory remains in its temporary run location and is not copied. final-source retains byte-exact source snapshots checked against source-receipt.json. Preparation, red/green tests, mutation checks and independent code reviews remain alongside these receipts.

Pause under the requested OpenSpec error rule. Diagnose the denied bind with bounded, privacy-safe event provenance while preserving denial and sticky failure; review any resulting correction before rerunning. Index SIGTERM/SIGINT observations and fresh corrected namespace native/signals remain pending. The unchanged legacy qualifier is excluded from live reruns because its default password-file lookup gap has not been corrected. Dependency, security/license and downstream acceptance gates remain closed. Paid spending stays $0; no model prompts, push, merge, deployment or publication occurred.

Independent read-only [receipt review](live-review.json) confirms failed qualification with successful sticky enforcement, all 25 byte-identical copied receipts and all 11 final source hashes. It agrees that runtime origin is unverified and the report does not overstate results. Its static candidate hypothesis is explicitly unverified; no exception is authorized on that basis.

## Subsequent bounded completion through approved Probe17

The owner-approved [Probe17](../postgres-probe-17/REPORT.md) classification preserves every bind denial and raw audit facts while validating exactly one expected blocked probe in a sealed initializer. Its57 tests, independent code/test review, normal three-positive/one-finding observations and both post-extension-load signal checks pass. This completes Index14 bounded observation scope. The earlier failed run and source receipts above remain unchanged historical evidence; they are not relabeled passing. Functional async-flat and whole-dependency acceptance remain withheld.
