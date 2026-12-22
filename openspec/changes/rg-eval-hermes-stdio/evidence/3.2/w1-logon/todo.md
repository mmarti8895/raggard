# W1 logon readiness

- [x] 1. Reproduce it yourself on the matching surface via the driver skill (Non-negotiables), even when a debug or instrumentation protocol says to ask the user to reproduce. Ask the user only with a stated, specific reason the control surface cannot reach the target, and only after driving it as far as it goes. If it won't reproduce directly, synthesize the trigger, tighten conditions, or instrument until it fires.
- [x] 2. Binary-search the cause. Form the candidate hypotheses, then rule them out until one survives. Seed them with `how` over the affected subsystem and the **why** skill for regression history. Each pass, take the split that cuts the most remaining problem space, get runtime evidence, eliminate. When program state is unclear, add instrumentation or logging and read it as the code runs. Don't guess. Drive a long or stubborn hunt with Claude Code's `loop` skill. Confirm the surviving *mechanism* with runtime evidence before the step-3 architect/interrogate fan-out.
- [x] 3. Plan the fix. If it crosses a function boundary, `architect` first. Delegate implementation to a subagent using your configured bug-fix model (default in poteto-mode's Models section) with a specific scope.
- [ ] 4. Verify on the same surface. The original repro now passes. "Inconclusive" or wrong-surface is not a pass. Flag it. Unit tests show branch behavior, not bug absence.
- [ ] 5. Stage the commits so the failing repro lands before the fix in git history. See the **tdd** skill for the failing-test-first cadence when the bug has a cheap local test path. Skip it when the test would be expensive, integration-heavy, or unclear.
  skip: the operator prohibits commits and publication.
- [ ] 6. Run **Opening a PR**.
  skip: the operator prohibits commits and publication.

Limit work to the Task 3.2 W1 scheduling defect and diagnostic. The [prior attempt](../stage-1b-run/observations.json) returned 0x80070520 after desktop activation. A second baseline guest would spend the single allowed launch. Reproduce the premature dispatch with an offline test first.

Throughput checkpoint. A worker owns marker validation and tests. The lead owns integration, scheduling, inventory and disposal. Native security, architecture and regression reviewers read the integrated files before use. Only the lead can launch the one guest.

Plan review 1. A fresh directory and a one-run empty marker named by a random nonce supply readiness. Only an independent ExistingLogin identity and inventory can establish diagnostic success. Preserve the reviewed helper and earlier hashes.

Plan review 2. Avoid opening guest files while the mapping is live. Recheck marker identity, directory ownership, names and size after disposal. Keep one monotonic 20 s deadline and 10 s command maximum. Require a separate observation of disposal within 5 s, including exceptions. No retry, role changes, WSL, model or endpoint activity.

Step 4 is partial. The actual marker preceded the single accepted ExistingLogin invocation. The subsequent inventory failed at rules processing. See [evidence](verification.md). No repeat permitted. Lead integration owns dispatch and teardown. The marker worker delivered validation and tests. The review assignments were read-only.
