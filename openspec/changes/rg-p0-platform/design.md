## Context

Existing measurements do not provide matched inputs or comparative production scores.

## Goals / Non-Goals

Measure retrieval on matched authorized inputs. Production approval stays separate.

## Decisions

Use the approved platform protocol and evaluation strategy. Keep a deterministic development corpus distinct from release labels. Reuse real retrieval with a fixed source snapshot and permission sets. Log raw per-case development data with identities, resource costs, timestamps or durations, denials and expected evidence. No scoring missing candidates. Require qualified artifacts, equivalent budgets, frozen inputs, reference hardware and reviewed labels for the final decision.

## Risks / Trade-offs

Local success can obscure missing release evidence. Keep final checks open until independent review. Roll back by disabling the local path and retaining original evidence and pins.
