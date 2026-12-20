## 1. Search a whole Git tree and a local folder

RG-EVAL-CW-SOURCES contributes to CW-01, CW-04, CW-06, CW-08. Follow the [local review procedure](../../../../docs/requirements/context-workspace/ROADMAP.md#review). Keep tasks open until the stated evidence exists.

- [x] 1.1 Confirm scope approval and verified prerequisites (RG-EVAL-CW-BRIDGE). Obtain owner approval for the connector scope, any new grant or index layout and local API changes before implementation. Reproduce the baseline, add a failing behavioral test for each delta scenario and retain the expected failures.
- [x] 1.2 After 1.1, implement confirmed preview, versioned batches, progress, cancellation, retry and safe invalidation. Test ranking across batches, duplicate paths, grant changes and folder refresh. Verify all scenario assertions and existing bounds on the actual implementation.
- [x] 1.3 After 1.2, use a temporary real Git checkout and a separate folder. Search the last file, inspect its location, change and withdraw files and reopen a saved citation with the model off. Apply CW-08, retain sanitized evidence and timings, refine issues and rerun the affected flow.
- [x] 1.4 After 1.3, resolve independent review and update the run instructions, affected contracts and traceability. Run npm --prefix nexus test, npm --prefix nexus run lint, npm --prefix nexus run browser and openspec validate nexus-cw-sources --strict. Run npm --prefix nexus run parity. Record actual results, coverage and limitations in verification.md. Leave production acceptance untouched.
