# ADR 0004. Budget accounting and approval clocks

Status: proposed; clock interpretation requires explicit architecture approval. Sources: core section 7, FR-10 and WF-02/03.

One PostgreSQL root budget account owns all descendant usage. Reserve calls/tokens/conservative cost before dispatch with unique attempt IDs. Check every applicable ancestor in a fixed lock order. Settle once. Unknown remote outcome retains reservation; retries and schema repair consume the same account. Cancellation closes admission and rejects late results. These controls bound execution admission, not an absolute provider invoice.

The core specifies a 60-second wall-clock ceiling, while workflows may wait durably for humans. The PRDs do not define how those clocks compose. Proposed interpretation: each run has a cumulative active-execution allowance, excluding durable approval wait, plus separate absolute workflow and approval expiries. Query execution without a wait retains the original 60-second wall-clock bound. Tokens, calls and cost never reset after approval. Child grants remain reductions of the root.

This is a proposed clarification, not an already-approved relaxation. Until approved, enforce the literal configured root deadline and reject resume after it expires. Alternatives are a hard 60-second workflow lifetime, which makes most human waits unusable, or a new budget on resume, which permits repeated waits to bypass ceilings. Reject silent resets.

Verification uses a fake clock for wait/expiry semantics plus real database concurrency tests for reservations and fenced retries. Owner approval must name the accepted clock policy before workflow executor implementation.

Under the proposed policy, the root timer pauses only when all runnable branches are durably awaiting human input and no work is active. A waiting branch cannot stop accounting for an executing sibling. Queue time after acceptance counts toward the execution allowance; human-wait exclusion begins only at the committed whole-run waiting transition. Persist consumed duration, transition timestamps and the absolute expiry transactionally. Recovery conservatively counts uncertain elapsed time and never replenishes the allowance. Tests cover mixed waiting/running branches, queue delays, crash between transitions and clock rollback. These details are part of the approval decision.
