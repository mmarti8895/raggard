## Why

The local workspace can retain old results. A user needs to see which text is allowed and stop earlier runs from exposing withdrawn material.

## What Changes

Add settings, a masked preview and policy checks around input, retrieval, stored views, pending delivery and citation reopen. Test exclusion precedence and failure.

## Capabilities

### New Capabilities

- `nexus-cw-privacy` lets a local evaluator enforce local privacy settings and withdrawal.

## Impact

RG-EVAL-CW-PRIVACY contributes component evidence for CW-04, CW-08 in the [workspace PRD](../../../../docs/requirements/context-workspace/PRD.md). Full acceptance stays with the production owners. See the [roadmap](../../../../docs/requirements/context-workspace/ROADMAP.md#privacy) for decisions, checks and exclusions.

Expected starting points include `nexus/app.mjs`, `nexus/engine.mjs`, `nexus/tests/dom.test.mjs`, `nexus/tests/browser.mjs`.

Additional planned paths include `nexus/policy.mjs`, `nexus/tests/policy.test.mjs`.
