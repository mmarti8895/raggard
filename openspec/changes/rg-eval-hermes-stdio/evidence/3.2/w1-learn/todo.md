# Task 3.2 W1 documentation review

- [x] 1. Route through the **how** skill. For motivation questions, also route through the **why** skill.
- [x] 2. Throughput checkpoint stays one line: `throughput checkpoint: n/a, read-only investigation`.
- [x] 3. Produce the `how`-shaped output (Overview / Key Concepts / How It Works / Where Things Live / Gotchas), or a recommendation with a tradeoffs table if the request is a decision between alternatives.
- [x] 4. Apply the **unslop** skill to the reply.

throughput checkpoint: n/a, read-only investigation

Scope. The lead owns the evidence directory and checkpoint. Native reviewers independently assess launch architecture and security. Consult generic public Microsoft Learn pages only. Preserve all approved files and block on unknowns.

Plan. Recover the confirmed record, compare each documented route with both identity and lifetime requirements, review contrary evidence, then validate references, strict OpenSpec state and the manifest.

First review. Separate caller privileges from token object access rights and account logon rights. Check each function's own parameters alongside the general startup documentation.

Second review. A feasible API alone cannot establish the whole process lifetime. Check inherited handles, desktop rights, identity-based filtering, loss of the controller and the independent home prerequisite. No guest or implementation step belongs to this decision.

No motivation question, implementation, release action or PR was in scope. The outcome and limitations are recorded in the [decision](review.md).
