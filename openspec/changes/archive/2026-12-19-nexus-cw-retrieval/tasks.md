## 1. Find supporting lines across local catalogs

RG-EVAL-CW-RETRIEVAL contributes to CW-06, CW-08. Follow the [local review procedure](../../../../docs/requirements/context-workspace/ROADMAP.md#review). Keep tasks open until the stated evidence exists.

- [x] 1.1 Confirm scope approval and verified prerequisites (RG-GATE-ARCH). Use existing evaluation interfaces and dependencies. Seek approval before any new API, credential flow, stored schema or dependency. Reproduce the baseline, add a failing behavioral test for each delta scenario and retain the expected failures.
- [x] 1.2 After 1.1, add the reproducible two-corpus support test, then implement bounded selection against current grants. Measure recall at three, support, calls, latency and serialized size. Verify all scenario assertions and existing bounds on the actual implementation.
- [x] 1.3 After 1.2, run the pinned questions through actual local adapters. Inspect source lines, rankings and denial after withdrawal. Compare equivalent transport evidence and report unavailable model metrics. Apply CW-08, retain sanitized evidence and timings, refine issues and rerun the affected flow.
- [x] 1.4 After 1.3, resolve independent review and update the run instructions, affected contracts and traceability. Run npm --prefix nexus test, npm --prefix nexus run lint, npm --prefix nexus run browser and openspec validate nexus-cw-retrieval --strict. Run npm --prefix nexus run parity. Record actual results, coverage and limitations in verification.md. Leave production acceptance untouched.
