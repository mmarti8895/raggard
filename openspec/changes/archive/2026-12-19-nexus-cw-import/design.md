## Context

Add source validates every stored document as active. An unchecked archive can prevent a developer from searching a second file.

## Goals / Non-Goals

Import a file and open its citation in an isolated single-operator evaluation. Keep the file byte check, 20 stored documents, 100,000 total UTF-16 units, unique names and 1,000 active passages. Keep the static server offline. Route larger imports to recovery guidance until indexing exists.

## Decisions

Separate stored document limits from the selected passage budget in saveSource and on reselect, including Select all. Preserve original text, indentation and source offsets. Use Unicode White_Space only for the content display. Reuse the current local engine and dialog. Keep token usage unavailable until a model can measure it.

## Dependencies and approval

Require accepted evidence from the recorded architecture decision. Use existing evaluation interfaces and dependencies. Seek approval before any new API, credential flow, stored schema or dependency. The proposal is pending owner authorization. OpenSpec readiness reports artifact availability only.

## Risks and verification

Replay the two-file trial with the shipped assets and no response interception. Exercise an overflow and retry, then search and open the citation. Record save to searchable result using the [shared review procedure](../../../../docs/requirements/context-workspace/ROADMAP.md#review). Preserve the failing test, independent review disposition and repeatable verification in verification.md beside this design.

## Rollback

Stop the evaluation and return to the last verified Nexus revision with fresh disposable fixtures. Do not reuse grants, cached results or session state across revisions. Preserve original inputs and existing production gates.
