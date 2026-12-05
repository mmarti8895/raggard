# RG-P0-OAUTH-03 plan

Owner direction is to use ChatGPT Pro OAuth for tests and defer max_output_tokens validation. Evaluation spending remains $0. Requirements affected are FR-10, CORE-015, CORE-016, CORE-017 and RG-P0-DEPS/RG-P0-RUNTIME. This is a bounded evaluation exception. It does not change product acceptance requirements or enable production recursion.

## Feature steps

1. `how` over the affected subsystem.
2. `architect` for parallel design exploration.
3. Write the throughput checkpoint as four todo items.
4. Delegate code-writing to a Codex subagent with a specific scope.
5. Verify on the matching surface.
6. Rebase into small, ordered commits. Stack follow-ups. Skip commits/rebase because the shared dirty checkout is not a requested integration branch.
7. If the design is contested, `interrogate` before shipping.
8. Run **Opening a PR**. Skip remote publication because the user has not authorized it and the phase is evaluation-only.

## Throughput checkpoint

- Blocking first steps. Verify official OAuth endpoints and current protocol, preserve owner decision, and verify no production-gate bypass.
- Independent workstreams. Two read-only design candidates compare the official SDK and an isolated Python client using existing pinned libraries. Lead probes public metadata and owns repository integration.
- Shared mutable state. Only the lead writes the repository. Candidate reports live in separate /tmp directories. Credentials never enter reports or source control.
- Smallest safe decomposition. One code owner will implement only a selected bounded evaluation client if live protocol readiness is confirmed. A separate reviewer checks authentication and evidence. Maximum four active agents including lead.

## Design phases

1. Ground
2. Sketch
3. Agree. No additional owner checkpoint; OAuth route and output-cap deferral explicitly selected.
4. Implement
5. Scrap. Reconsider if protocol or credential safety cannot be established.

## Arena phases

1. Frame
2. Fan out
3. Blind judge
4. Pick
5. Graft
6. Verify

Two structural directions produce a design and rationale only. Rank all before selection. Rubric is credential isolation, actual protocol compatibility, smallest dependency change, behavioral testability and small API. No production code or external orchestration service.

## Scope and done predicate

Preserve a reviewed OAuth-only evaluation profile and actual readiness evidence. Prefer one synthetic live response before any multi-request run. No real project/customer content is sent. Model discovery must establish exact available models before selecting one. OAuth callback and ID-token validation must precede inference. Usage limits, incomplete/error streams and cancellation remain explicit. Do not represent local stream truncation as a provider generation cap. No retries or paid-key fallback. If login/consent is required, present the real sign-in path after preparing and reviewing it. Never ask the user to paste credentials.

If the official endpoints or execution environment prevent secure connection, retain the evidence and report the concrete blocker. A documentation-supported route is not a live-connection pass.
