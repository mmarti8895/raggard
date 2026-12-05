PR type: application

ADVERSARIAL REVIEW (native Codex reader; red-team lens consolidated)

CRITICAL, FIXABLE, confidence 10/10, blocking: yes — `/tmp/raggard-resume-05/postgres/evaluation/dependencies/postgres_controls/qualify.py:401` (also 394, 403, 411, 421): the rerunnable exact-profile CLI accepts a self-consistent caller-edited manifest naming a plain-text file as all three native packages. The predicate verifies only the supplied version, byte count and hash. A trusted manifest digest and extracted-byte binding are absent; recording the executable hash does not validate it against the reviewed archive.

The no-server probe `identity_probe.py` supplies one 42-byte text file under each required package label. All identity checks pass and `initdb` dispatch is reached. The process function is intercepted in memory and the process-count call has a synthetic response: no native subprocess or server starts, and no behavioral case runs. `identity-probe-result.json` retains the exact evaluator and synthetic manifest hashes. The evaluator's final setup_failure/exit2 in this probe is caused by our sentinel, not by rejecting the invalid input.

Fix: pin the reviewed artifact inputs and bind execution bytes to those artifacts before execution, or make a pinned external verification receipt a mandatory checked prerequisite. Add a negative control rejecting this manifest before candidate execution. Severity: Critical. Blocks: yes.

This finding does not invalidate the retained real-artifact observations. The separate pinned native inventory currently verifies the retained assets. It is a standalone verifier provenance defect; it grants no dependency or production-acceptance conclusion.

No additional concrete findings were found in the native collector, subprocess/output and owned-cleanup paths, retained SBOM identity/hash mappings, or advisory mapping. The 71 identities, 71 wheel hashes, BOM/schema/request/response digests and 132 dependency edges matched retained evidence. The PyJWT crypto extra accounts for its optional edge. The synthetic project dependency entry is omitted by the recorded --no-emit-project flag. No application/native/vendor/model/runtime/image completeness is inferred.

Read coverage: full evaluator sources and artifact provenance; test fixtures reviewed in summary mode only (test names and line counts), with full test audit owned by the parent. No web/network/provider call, telemetry, installation, upgrade, shared source edit or PostgreSQL server was used. Reports and synthetic probe material are under the assigned review directory; the granted no-server evidence directory is `/tmp/raggard-resume-05/pg-lab/review-adversarial-identity-01`.

Evidence: `findings.json`, `identity_probe.py`, `identity-probe-result.json`, `provenance-checks.json`.

Recommendation: Fix the provenance gate at qualify.py:401 because an arbitrary plain-text artifact manifest passes the exact-profile preflight and reaches native execution dispatch.
