## 1. Import a file and open its citation

RG-EVAL-CW-IMPORT contributes to CW-02, CW-08. Follow the [local review procedure](../../../../docs/requirements/context-workspace/ROADMAP.md#review). Keep tasks open until the stated evidence exists.

- [x] 1.1 Confirm scope approval and verified prerequisites (RG-GATE-ARCH). Use existing evaluation interfaces and dependencies. Seek approval before any new API, credential flow, stored schema or dependency. Reproduce the baseline, add a failing behavioral test for each delta scenario and retain the expected failures.
- [x] 1.2 After 1.1, fix admission and selection checks, add a keyboard-accessible capacity preview and recoverable errors. Test both single and bulk selection. Verify all scenario assertions and existing bounds on the actual implementation.
- [x] 1.3 After 1.2, replay the two-file trial with the shipped assets and no response interception. Exercise an overflow and retry, then search and open the citation. Apply CW-08, retain sanitized evidence and timings, refine issues and rerun the affected flow.
- [x] 1.4 After 1.3, resolve independent review and update the run instructions, affected contracts and traceability. Run npm --prefix nexus test, npm --prefix nexus run lint, npm --prefix nexus run browser and openspec validate nexus-cw-import --strict. Record actual results, coverage and limitations in verification.md. Leave production acceptance untouched.
