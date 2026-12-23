# Task 3.2 Stage 1B investigation

- [x] 1. Route through the **how** skill. For motivation questions, also route through the **why** skill.
- [x] 2. Throughput checkpoint stays one line: `throughput checkpoint: n/a, read-only investigation`.
- [x] 3. Produce the `how`-shaped output (Overview / Key Concepts / How It Works / Where Things Live / Gotchas), or a recommendation with a tradeoffs table if the request is a decision between alternatives.
- [x] 4. Apply the **unslop** skill to the reply.

Lead owns this evidence directory only. Recover the approved plan and partial inputs, check the remaining isolation gap against official sources, compare options and validate a bounded permission request. Architecture, security and dependency reviewers have separate read-only assignments. No implementation, guest trial or product change.

1. Scope review. The existing [design](../../../design.md) covers the endpoint. Preserve both historical and live plans. The operator requested design only. Separate the review from permission to run it.
2. Safety review. Separate controls verified before any listener from later proofs requiring a listener. Reject port-only protection, shared identity and unsafe cleanup. Keep the OS servicing decision outside the next request.

skip: executable tests of proposed behavior require separate approval. The checks in [verification](verification.md) concern recovery and documentation only.
