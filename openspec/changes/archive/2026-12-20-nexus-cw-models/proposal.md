## Why

The current semantic encoder ranks text and cannot generate replies. A user needs to verify local generation and disconnect without sending project content.

## What Changes

Add the approved server-side adapter, connection settings, synthetic test and disconnect controls. Test deadlines, cancellation, destination policy and model changes.

## Capabilities

### New Capabilities

- `nexus-cw-models` lets a local evaluator test and disconnect a local chat model.

## Impact

RG-EVAL-CW-MODELS contributes component evidence for CW-03, CW-04, CW-08 in the [workspace PRD](../../../../docs/requirements/context-workspace/PRD.md). Full acceptance stays with the production owners. See the [roadmap](../../../../docs/requirements/context-workspace/ROADMAP.md#models) for decisions, checks and exclusions.

Expected starting points include `nexus/app.mjs`, `nexus/tests/dom.test.mjs`, `nexus/tests/server.test.mjs`, `nexus/tests/browser.mjs`.

Additional planned paths include `nexus/connected.mjs`, `nexus/workspace-openapi.json`, `nexus/agents/generator.mjs`, `nexus/tests/generator.test.mjs`.
