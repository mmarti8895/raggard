## Why

Store coverage and prompt occupancy answer different questions. A user can inspect coverage and unavailable capacity before any provider is connected.

## What Changes

Implement pure budget calculation and a keyboard-readable composer breakdown. Test overlapping stores, template overhead, smaller root budgets, missing usage, exact fit and cancellation.

## Capabilities

### New Capabilities

- `nexus-cw-budget` lets a local evaluator show the budget before a turn.

## Impact

RG-EVAL-CW-BUDGET contributes component evidence for CW-05, CW-02, CW-08 in the [workspace PRD](../../../../docs/requirements/context-workspace/PRD.md). Full acceptance stays with the production owners. See the [roadmap](../../../../docs/requirements/context-workspace/ROADMAP.md#budget) for decisions, checks and exclusions.

Expected starting points include `nexus/engine.mjs`, `nexus/app.mjs`, `nexus/tests/engine.test.mjs`, `nexus/tests/dom.test.mjs`, `nexus/tests/browser.mjs`.
