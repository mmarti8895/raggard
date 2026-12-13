# Denied-bind diagnostic plan

Data shape: a bounded list of sanitized bind event records, separate from existing sticky event names. Each record contains safe socket family/address classification and bounded frame metadata. No locals, source lines, repr of arguments, or credential values.

Throughput checkpoint: one coupled guard/test implementation lane, two read-only design alternatives, then independent security review. Lead owns repository integration and exact source pins. Native execution waits for review.

## Runtime forensics

1. Capture the live signal on the matching surface via the verification skill: a CPU profile for a spinning process, a heap snapshot for a leak, a CDP trace for a visual glitch. A real artifact, not a guess.
2. Reduce the artifact to the smoking gun: the function on the hot path, the retainer chain from the leaked object to a GC root, the loop firing without input. Parse large artifacts in a subagent (the **guard-the-context-window** principle skill), keep the reduced finding in the main thread.
3. Prove the mechanism before believing it. Inject instrumentation via CDP eval on the running process, or hotfix the live code without reloading, to confirm the hypothesis cheaply.
4. Map the finding back to source: file, symbol, the line that allocates or schedules.
5. Throughput checkpoint stays one line: `throughput checkpoint: n/a, read-only forensics`.

Adaptation: this unit changes the diagnostic recorder, so the implementation checkpoint above applies. No live hot patch bypasses source pins. A fresh verified run exercises the reviewed recorder. Steps are pending until actual evidence exists.

## Architecture steps

1. Ground. Trace CaseGuard installation, candidate activation, fixture execution and final audit check.
2. Sketch. Compare guard-owned recorder with independent observer wrapper.
3. Agree. Lead synthesizes within existing denial policy; no policy change is authorized.
4. Implement. Behavioral tests first, minimal recorder and receipt persistence, independent review, exact pins.
5. Scrap. Conditional; revisit shape if proof or review invalidates it.
