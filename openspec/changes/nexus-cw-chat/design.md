## Context

A developer should be able to ask about a single imported README and follow its evidence before a larger repository connector is ready.

## Goals / Non-Goals

Ask a local model and check its evidence in an isolated single-operator evaluation. Use one bounded non-streaming local attempt with Stop and explicit Retry. Reject late output and retain incurred usage. No production memory, autonomous actions, implicit provider switching or hosted disclosure. Keep streaming behind its enablement evidence.

## Decisions

Require an explicit move into the connected workspace and a fresh authorized import there. Never transfer existing offline tabs implicitly. Use the shared engine to select authorized excerpts. Check policy, model identity, actual serialized request, root limits and selected history immediately before dispatch. Keep a bounded session per workspace. Present inline evidence and uncertainty. Recheck grants when opening a link. Integrate the verified model counter or validated conservative bound and reconcile reported usage.

## Dependencies and approval

Require accepted evidence from [import](../archive/2026-12-19-nexus-cw-import/tasks.md) and [retrieval](../archive/2026-12-19-nexus-cw-retrieval/tasks.md) and [models](../nexus-cw-models/tasks.md) and [budget](../archive/2026-12-19-nexus-cw-budget/tasks.md). Use existing evaluation interfaces and dependencies. Seek approval before any new API, credential flow, stored schema or dependency. The owner approved the session-only API on December 19 for a fresh authorized import, selected text, bounded history, evidence, Stop and Retry with the approved local Qwen runtime. OpenSpec readiness reports artifact availability only.

## Risks and verification

Ask, follow up and open the citation in the connected browser with a real offline generator. Compare permitted evidence IDs and token counts. Revoke the file and retry with the runtime stopped. Record ask to visible answer with a verified citation using the [shared review procedure](../../../docs/requirements/context-workspace/ROADMAP.md#review). Preserve the failing test, independent review disposition and repeatable verification in verification.md beside this design.

## Rollback

Stop the evaluation and return to the last verified Nexus revision with fresh disposable fixtures. Do not reuse grants, cached results or session state across revisions. Preserve original inputs and existing production gates.
