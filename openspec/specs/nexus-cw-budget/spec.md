# nexus-cw-budget Specification

## Purpose

Show source coverage and available model capacity separately so users can see what fits in a turn and keep searching when token counts are unavailable.

## Requirements

### Requirement: Reconcile the example
The local workspace SHALL distinguish source coverage from combined turn occupancy and count each serialized input once.

#### Scenario: Reconcile the example
- **WHEN** the window is 8,192 with reserve 1,024, fixed input 1,536 and unique evidence 2,048 and root limits permit
- **THEN** the preview shows 3,584 input, 4,608 allocated (56 percent) and 3,584 available without counting overlapping stores twice

### Requirement: Invalidate and enforce
The local workspace SHALL recalculate on relevant changes and enforce applicable limits before dispatch.

#### Scenario: Invalidate and enforce
- **WHEN** a model, policy, question, source or history changes, or the assembled prompt exceeds the limit by one token
- **THEN** stale values clear, exact fit succeeds, overflow is reduced with disclosure or blocked and no request bypasses root limits

### Requirement: Work offline
The local workspace SHALL distinguish unavailable usage from zero without disabling search.

#### Scenario: Work offline
- **WHEN** no validated tokenizer or capacity exists
- **THEN** the user sees Unknown with a reason and can still inspect source coverage and search
