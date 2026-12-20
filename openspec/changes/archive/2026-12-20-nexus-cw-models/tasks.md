## 1. Test and disconnect a local chat model

RG-EVAL-CW-MODELS contributes to CW-03, CW-04, CW-08. Follow the [local review procedure](../../../../docs/requirements/context-workspace/ROADMAP.md#review). Keep tasks open until the stated evidence exists.

- [x] 1.1 Confirm scope approval and verified prerequisites (RG-EVAL-CW-BRIDGE). Obtain owner approval for the specific local generative runtime, model, license, adapter contract and any download or dependency first. Keep live acceptance pending until available. Reproduce the baseline, add a failing behavioral test for each delta scenario and retain the expected failures.
- [x] 1.2 After 1.1, add the approved server-side adapter, connection settings, synthetic test and disconnect controls. Test deadlines, cancellation, destination policy and model changes. Verify all scenario assertions and existing bounds on the actual implementation.
- [x] 1.3 After 1.2, run a real approved generator offline. Compare the observed synthetic request with the UI, then exercise timeout, disconnect and a keyword search while the runtime is down. Apply CW-08, retain sanitized evidence and timings, refine issues and rerun the affected flow.
- [x] 1.4 After 1.3, resolve independent review and update the run instructions, affected contracts and traceability. Run npm --prefix nexus test, npm --prefix nexus run lint, npm --prefix nexus run browser and openspec validate nexus-cw-models --strict. Record actual results, coverage and limitations in verification.md. Leave production acceptance untouched.
