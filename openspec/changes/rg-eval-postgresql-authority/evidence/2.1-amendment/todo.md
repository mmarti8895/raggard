# Task 2.1 investigation

- [x] 1. Route through the **how** skill. For motivation questions, also route through the **why** skill.
  - skip: no motivation question.
- [x] 2. Throughput checkpoint stays one line: `throughput checkpoint: n/a, read-only investigation`.
- [x] 3. Produce the `how`-shaped output (Overview / Key Concepts / How It Works / Where Things Live / Gotchas), or a recommendation with a tradeoffs table if the request is a decision between alternatives.
- [x] 4. Apply the **unslop** skill to the reply.

## Plan and reviews

Recover pinned histories, inspect actual tools and advisory status, then draft the smallest Task 2.1 patch and validate a disposable OpenSpec copy. Write only this evidence sibling. Preserve the historical seals and every live task mark.

1. Scope review kept PA01, PA04 and PA07, the existing ports and one private implementation and test pair. No product persistence, cluster, activation or new dependency.
2. Failure review moved durable exclusion ahead of staging, kept 0500 inputs under the custodian, separated final release from the harness acknowledgment and retained the host OpenSSL hold.

- skip: implementation, behavioral execution and privileged qualification are outside Prompt E.
- skip: no publication or Git history changes.
