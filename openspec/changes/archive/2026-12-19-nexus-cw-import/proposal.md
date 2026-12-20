## Why

Add source validates every stored document as active. An unchecked archive can prevent a developer from searching a second file.

## What Changes

Fix admission and selection checks, add a keyboard-accessible capacity preview and recoverable errors. Test both single and bulk selection.

## Capabilities

### New Capabilities

- `nexus-cw-import` lets a local evaluator import a file and open its citation.

## Impact

RG-EVAL-CW-IMPORT contributes component evidence for CW-02, CW-08 in the [workspace PRD](../../../../docs/requirements/context-workspace/PRD.md). Full acceptance stays with the production owners. See the [roadmap](../../../../docs/requirements/context-workspace/ROADMAP.md#import) for decisions, checks and exclusions.

Expected starting points include `nexus/app.mjs`, `nexus/engine.mjs`, `nexus/app.css`, `nexus/tests/dom.test.mjs`, `nexus/tests/engine.test.mjs`, `nexus/tests/browser.mjs`.
