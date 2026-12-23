# Task 3.2 W1 inventory

- [x] 1. Reproduce it yourself on the matching surface via the driver skill (Non-negotiables), even when a debug or instrumentation protocol says to ask the user to reproduce. Ask the user only with a stated, specific reason the control surface cannot reach the target, and only after driving it as far as it goes. If it won't reproduce directly, synthesize the trigger, tighten conditions, or instrument until it fires.
- [ ] 2. Binary-search the cause. Form the candidate hypotheses, then rule them out until one survives. Seed them with `how` over the affected subsystem and the **why** skill for regression history. Each pass, take the split that cuts the most remaining problem space, get runtime evidence, eliminate. When program state is unclear, add instrumentation or logging and read it as the code runs. Don't guess. Drive a long or stubborn hunt with Claude Code's `loop` skill. Confirm the surviving *mechanism* with runtime evidence before the step-3 architect/interrogate fan-out.
- [x] 3. Plan the fix. If it crosses a function boundary, `architect` first. Delegate implementation to a subagent using your configured bug-fix model (default in poteto-mode's Models section) with a specific scope.
- [ ] 4. Verify on the same surface. The original repro now passes. "Inconclusive" or wrong-surface is not a pass. Flag it. Unit tests show branch behavior, not bug absence.
- [ ] 5. Stage the commits so the failing repro lands before the fix in git history. See the **tdd** skill for the failing-test-first cadence when the bug has a cheap local test path. Skip it when the test would be expensive, integration-heavy, or unclear.
  skip: no commit or publication authorized.
- [ ] 6. Run **Opening a PR**.
  skip: no commit or publication authorized.

The prior run collapsed missing and malformed state into one failure. Reproduce that behavior offline with synthetic files. Use an ordered diagnostic record of status codes and bounded counts. Separate the controls, native export, file, XML, layer, filter and count checks. No sensitive data in the record. Reject partial acceptance.

Throughput checkpoint. The lead owns native diagnostics, commands, integration, evidence and the only guest launch. An independent worker owns the host validator and its tests. Three fresh reviewers check security, architecture and regression before guest use.

Plan review 1. Reuse the prior marker and cleanup code byte for byte. Preserve all earlier evidence. Do not inspect the host WFP state. Use only synthetic XML in unit tests.
Plan review 2. Only a strictly validated record can count. Preserve earlier successes when later stages fail. Keep the scheduled signal distinct from identity. Enforce the existing deadlines and require external disposal verification regardless of exit.

The offline reproduction proved loss of diagnostic detail. Step 2 stays open for the original guest cause. Step 4 stays open because the single guest stopped at controls before export. See [verification](verification.md) for actual checks and remaining prerequisites.
