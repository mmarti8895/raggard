## Why

A developer should be able to ask about a single imported README and follow its evidence before a larger repository connector is ready.

## What Changes

Wire scoped history, evidence selection, model budget enforcement, local generation, Stop, Retry and citation inspection. Test cross-session isolation, unsupported answers and model switches.

## Capabilities

### New Capabilities

- `nexus-cw-chat` lets a local evaluator ask a local model and check its evidence.

## Impact

RG-EVAL-CW-CHAT contributes component evidence for CW-07, CW-03, CW-05, CW-06, CW-08 in the [workspace PRD](../../../../docs/requirements/context-workspace/PRD.md). Full acceptance stays with the production owners. See the [roadmap](../../../../docs/requirements/context-workspace/ROADMAP.md#chat) for decisions, checks and exclusions.

Expected starting points include `nexus/app.mjs`, `nexus/engine.mjs`, `nexus/tests/query.test.mjs`, `nexus/tests/dom.test.mjs`, `nexus/tests/browser.mjs`.

Additional planned paths include `nexus/connected.mjs`, `nexus/workspace-openapi.json`, `nexus/agents/query.mjs`, `nexus/tests/connected.test.mjs`.
