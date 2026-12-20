## Why

Passing individual components cannot establish whether someone can connect real sources, control disclosure, ask a question and check an answer unassisted.

## What Changes

Integrate folder and Git selections with the local turn. Add a reproducible clean-start test, parity assertions, teardown checks and a short operator guide with prerequisites and limits.

## Capabilities

### New Capabilities

- `nexus-cw-journey` lets a local evaluator verify the complete local workspace.

## Impact

RG-EVAL-CW-JOURNEY contributes component evidence for CW-01, CW-02, CW-03, CW-04, CW-05, CW-06, CW-07, CW-08 in the [workspace PRD](../../../../docs/requirements/context-workspace/PRD.md). Full acceptance stays with the production owners. See the [roadmap](../../../../docs/requirements/context-workspace/ROADMAP.md#journey) for decisions, checks and exclusions.

Expected starting points include `nexus/tests/browser.mjs`, `nexus/tests/parity.mjs`, `nexus/tests/repository.mjs`, `nexus/README.md`.

Additional planned paths include `nexus/connected.mjs`, `nexus/app.mjs`, `nexus/agents/query.mjs`, `nexus/tests/query.test.mjs`.
