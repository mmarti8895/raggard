## Context

The local workspace can retain old results. A user needs to see which text is allowed and stop earlier runs from exposing withdrawn material.

## Goals / Non-Goals

Enforce local privacy settings and withdrawal in an isolated single-operator evaluation. Keep transfer disabled. Distinguish an unchecked source from explicit withdrawal. Fail closed if inspection fails. Use synthetic private data. Later server-side connectors must independently enforce this policy.

## Decisions

Implement a local policy decision shared by preview, selection, runs and citation access. Use inherited checkbox states for generated paths, private configuration, credential redaction, personal data and device-only processing. Lock mandatory rules. Track revision, local actor and time without recording raw matches. Evaluate name rules before reading file bodies and mask content before derivation.

## Dependencies and approval

Require accepted evidence from the recorded architecture decision. Use existing evaluation interfaces and dependencies. Seek approval before any new API, credential flow, stored schema or dependency. The proposal is pending owner authorization. OpenSpec readiness reports artifact availability only.

## Risks and verification

Use synthetic files in the live browser. Tighten a rule after a synchronous search, withdraw a source and reopen an earlier run. Test the pending-delivery race with a controlled unit fixture and repeat it live in L5. Verify permitted sibling access. Record policy save to stale result removal using the [shared review procedure](../../../../docs/requirements/context-workspace/ROADMAP.md#review). Preserve the failing test, independent review disposition and repeatable verification in verification.md beside this design.

## Rollback

Stop the evaluation and return to the last verified Nexus revision with fresh disposable fixtures. Do not reuse grants, cached results or session state across revisions. Preserve original inputs and existing production gates.
