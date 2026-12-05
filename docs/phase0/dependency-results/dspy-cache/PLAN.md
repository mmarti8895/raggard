# RG-P0-DEPS-CACHE-02

Requirements are CORE-009, CORE-011, CORE-012 and HUB-024. Dependencies are RG-GATE-ARCH, the retained DSPy 3.5.0 wheel, candidate.lock and the lead-provisioned candidate-venv. Ownership is limited to /tmp/raggard-resume-02/cache/. No repository or upstream package edits are allowed.

1. `how` over the affected subsystem.
   Completed through exact-wheel startup, cache, LM, execution and engine-contract reads.
2. `architect` for parallel design exploration. Skipping stays as `architect skipped: <reason>`. Do not fold the design decision silently into implementation.
   Architect skipped. The lead has assigned this narrow fixture implementation to one worker with independent review at integration. A fresh process per scenario is necessary because DSPy owns process-global cache state. An in-process multi-scenario alternative would retain that state and weaken startup evidence.
3. Write the throughput checkpoint as four todo items.
   - Blocking first steps. Verify source bytes before importing DSPy. Classify missing dependencies and unavailable threads as setup failures.
   - Independent workstreams. The lead provisions the pinned environment while this worker authors the fixture.
   - Shared mutable state. Each scenario owns a fresh process and private temporary directory. Concurrency exists only within the scenario under test.
   - Smallest safe decomposition. One scenario script and one runner keep guards and evidence in one place each.
4. Delegate code-writing to a Codex subagent with a specific scope.
   This is the delegated writing lane. The lead owns independent review and repository integration.
5. Verify on the matching surface. "Inconclusive" or wrong-surface is not a pass. Flag it.
   Complete for the bounded fixture. run-05 contains final matching exact-environment evidence. Production and broad security gates remain open.
6. Rebase into small, ordered commits. Stack follow-ups.
   Skip. Temporary fixture ownership excludes repository changes and commits.
7. If the design is contested, `interrogate` before shipping.
   Skip. No contested design or shipping operation.
8. Run **Opening a PR**.
   Skip. Temporary evidence handoff only.

The scenario record contains a scenario name, exact version/source identities, assertion results, synthetic engine response sequence, observed cache events and limits. This applies Model the Domain. Calling dspy.LM and acall with custom in-memory engines applies Test Behavior, Not Implementation. Keeping lm.cache=True while disabling both global cache tiers exercises the actual LM lookup and store paths.

Acceptance requires fresh results on repeated and concurrent public LM calls, no observed disk-cache access during disabled startup/use, actual cache behavior in default and late-disable controls, and primitive/function/class deserializer controls. Default and late-disable control processes intentionally fail the same absence invariant. Their runner accepts them only with observed cache activity and expected behavioral failure. Import errors, thread timeouts and source mismatches are never behavioral red.

Non-goals include provider calls, recursion, production changes, enabled-cache authorization, complete filesystem containment, arbitrary-code sandbox qualification and advisory closure. Python audit hooks are observation and supplemental guards, not an OS sandbox. Exact OS containment and scope/revocation gates remain open.

Verification will run runner.py against /tmp/raggard-resume-02/candidate-venv/bin/python. Every process gets a clean environment, a fresh private cache directory, 20 CPU seconds, 2 GiB address space, 16 MiB file size, 128 file descriptors and a 40-second internal alarm. The runner applies a 45-second timeout and a 1 MiB captured-output cap. These are synthetic experiment bounds, not proposed production limits. Network and child-process operations are denied inside scenario processes.

The initial assumption of no attempted socket operations was too broad. Exact urllib3 2.8.0 source attempts an IPv6 loopback capability probe at import. The audit hook denies this call before bind. The final fixture records this denied probe only when its import phase, exact verified source path, function, address, socket family, type and protocol match. Every mismatch still fails. controls-01 and diagnostic-02 retain the initial rejected observations. No network permission was added.

Independent review F2 required optimized-Python negative coverage for evidence helpers. The trace checker now uses explicit errors, and gate checks use explicit failures. Failing-before and passing-after CLI evidence is retained under review-f2. The main fixture remains byte-identical to run-05. Fresh review of this correction is pending.
