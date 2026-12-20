## 1. Enforce local privacy settings and withdrawal

RG-EVAL-CW-PRIVACY contributes to CW-04, CW-08. Follow the [local review procedure](../../../../docs/requirements/context-workspace/ROADMAP.md#review). Keep tasks open until the stated evidence exists.

- [x] 1.1 Confirm scope approval and verified prerequisites (RG-GATE-ARCH). Use existing evaluation interfaces and dependencies. Seek approval before any new API, credential flow, stored schema or dependency. Reproduce the baseline, add a failing behavioral test for each delta scenario and retain the expected failures.
- [x] 1.2 After 1.1, add settings, a masked preview and policy checks around input, retrieval, stored views, pending delivery and citation reopen. Test exclusion precedence and failure. Verify all scenario assertions and existing bounds on the actual implementation.
- [x] 1.3 After 1.2, use synthetic files in the live browser. Tighten a rule after a synchronous search, withdraw a source and reopen an earlier run. Test the pending-delivery race with a controlled unit fixture and repeat it live in L5. Verify permitted sibling access. Apply CW-08, retain sanitized evidence and timings, refine issues and rerun the affected flow.
- [x] 1.4 After 1.3, resolve independent review and update the run instructions, affected contracts and traceability. Run npm --prefix nexus test, npm --prefix nexus run lint, npm --prefix nexus run browser and openspec validate nexus-cw-privacy --strict. Record actual results, coverage and limitations in verification.md. Leave production acceptance untouched.
