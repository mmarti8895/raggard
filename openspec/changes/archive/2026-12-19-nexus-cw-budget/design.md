## Context

Store coverage and prompt occupancy answer different questions. A user can inspect coverage and unavailable capacity before any provider is connected.

## Goals / Non-Goals

Show the budget before a turn in an isolated single-operator evaluation. Never invent a window or bill. Unknown limits must block an unbounded request. Preserve the question, policy and provenance. Count chargeable cancelled work. Live model reconciliation belongs to the chat integration.

## Decisions

Keep indexed, failed and stale counts separate from selected sources. Derive the input ceiling from the smaller of remaining root input and window minus bounded reply reserve. Subtract system, policy, history, tool schema, question and framing once. Deduplicate permitted spans and recount the final serialized template. Show estimates with their basis, actuals when reported and clear omissions. Use deterministic counters only in tests until the selected model provides a verified tokenizer or conservative bound.

## Dependencies and approval

Require accepted evidence from [packing](../2026-12-19-nexus-cw-packing/tasks.md). Use existing evaluation interfaces and dependencies. Seek approval before any new API, credential flow, stored schema or dependency. The proposal is pending owner authorization. OpenSpec readiness reports artifact availability only.

## Risks and verification

Open the disconnected UI, change the selection and observe recalculation. Verify the numerical example using an explicitly labelled fixture counter. Keep real usage pending for chat. Record selection change to refreshed preview using the [shared review procedure](../../../../docs/requirements/context-workspace/ROADMAP.md#review). Preserve the failing test, independent review disposition and repeatable verification in verification.md beside this design.

## Rollback

Stop the evaluation and return to the last verified Nexus revision with fresh disposable fixtures. Do not reuse grants, cached results or session state across revisions. Preserve original inputs and existing production gates.
