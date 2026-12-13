### Investigation

**You own the answer. Plan, route, write.**

Investigation requests are read-only. They produce a cited explanation or a recommendation, not a code change.

1. Route through the **how** skill. For motivation questions, also route through the **why** skill.
2. Throughput checkpoint stays one line: `throughput checkpoint: n/a, read-only investigation`.
3. Produce the `how`-shaped output (Overview / Key Concepts / How It Works / Where Things Live / Gotchas), or a recommendation with a tradeoffs table if the request is a decision between alternatives.
4. Apply the **unslop** skill to the reply.

No PR, no babysit, no `architect` unless the investigation precedes a code change. If it does, hand back to the user and re-route to Bug fix or Feature.

**Reply:** the investigation output. For "are we sure?" answers, include your real judgment with reasons. Push back if the premise is wrong (see Autonomy).

## Swarm phases

1. Frame
2. Fan out
3. Aggregate
4. Report

## Bounded work

- [x] Verify saved artifact and governing input hashes.
- [x] Trace the generated wrapper to immutable upstream inputs where available.
- [x] Compare exact bytes without executing upstream code.
- [x] Obtain independent source and evidence review.
- [x] Persist unresolved acceptance gates and actual results.

throughput checkpoint: n/a, read-only investigation
Lead owns repository writes. One specialist owns temporary source research. A fresh native reviewer audits the integrated result.
