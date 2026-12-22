# Task 3.2 W1 control diagnosis

- [x] 1. Reproduce it yourself on the matching surface via the driver skill (Non-negotiables), even when a debug or instrumentation protocol says to ask the user to reproduce. Ask the user only with a stated, specific reason the control surface cannot reach the target, and only after driving it as far as it goes. If it won't reproduce directly, synthesize the trigger, tighten conditions, or instrument until it fires.
- [x] 2. Binary-search the cause. Form the candidate hypotheses, then rule them out until one survives. Seed them with `how` over the affected subsystem and the **why** skill for regression history. Each pass, take the split that cuts the most remaining problem space, get runtime evidence, eliminate. When program state is unclear, add instrumentation or logging and read it as the code runs. Don't guess. Drive a long or stubborn hunt with Claude Code's `loop` skill. Confirm the surviving *mechanism* with runtime evidence before the step-3 architect/interrogate fan-out.
- [x] 3. Plan the fix. If it crosses a function boundary, `architect` first. Delegate implementation to a subagent using your configured bug-fix model (default in poteto-mode's Models section) with a specific scope.
- [x] 4. Verify on the same surface. The original repro now passes. "Inconclusive" or wrong-surface is not a pass. Flag it. Unit tests show branch behavior, not bug absence.
- [ ] 5. Stage the commits so the failing repro lands before the fix in git history. See the **tdd** skill for the failing-test-first cadence when the bug has a cheap local test path. Skip it when the test would be expensive, integration-heavy, or unclear.
  skip: no commit or publication authorized.
- [ ] 6. Run **Opening a PR**.
  skip: no commit or publication authorized.


Throughput checkpoint. The lead owns the PowerShell controls, tests, operator, evidence and integration. One worker owns the Python report validator and tests. Independent reviewers assess the integrated diagnostic before the single guest launch.

Plan. Reproduce the generic controls failure. Preserve the approved WFP helper. Add a 12-position status vector to its report. Validate all positions independently and refuse export on any failed or missing prerequisite. Use the existing lifecycle and run offline regressions.

Review 1. Separate unavailable inspection from a failed predicate. A single failure must leave other observations intact. Bind positions by name in the guest and enforce exact types and legal stages on the host.

Review 2. Require confirmed identity before inspection and both launch privileges before export. Verify the compact operator against synthetic readers. Retain the prior baseline decision after successful export. Stop on timeouts or ambiguous evidence.

The diagnostic defect was the loss of separate control outcomes. The new guest result distinguishes two simultaneous rejections. This checklist covers that diagnostic only. The underlying W1 prerequisites remain blocked. See [verification](verification.md).
