## 1. Show the budget before a turn

RG-EVAL-CW-BUDGET contributes to CW-05, CW-02, CW-08. Follow the [local review procedure](../../../../docs/requirements/context-workspace/ROADMAP.md#review). Keep tasks open until the stated evidence exists.

- [x] 1.1 Confirm scope approval and verified prerequisites (RG-EVAL-CW-PACKING). Use existing evaluation interfaces and dependencies. Seek approval before any new API, credential flow, stored schema or dependency. Reproduce the baseline, add a failing behavioral test for each delta scenario and retain the expected failures.
- [x] 1.2 After 1.1, implement pure budget calculation and a keyboard-readable composer breakdown. Test overlapping stores, template overhead, smaller root budgets, missing usage, exact fit and cancellation. Verify all scenario assertions and existing bounds on the actual implementation.
- [x] 1.3 After 1.2, open the disconnected UI, change the selection and observe recalculation. Verify the numerical example using an explicitly labelled fixture counter. Keep real usage pending for chat. Apply CW-08, retain sanitized evidence and timings, refine issues and rerun the affected flow.
- [x] 1.4 After 1.3, resolve independent review and update the run instructions, affected contracts and traceability. Run npm --prefix nexus test, npm --prefix nexus run lint, npm --prefix nexus run browser and openspec validate nexus-cw-budget --strict. Record actual results, coverage and limitations in verification.md. Leave production acceptance untouched.
