## Context

A single production chain prevents useful local engineering and early comparisons. Preserve that chain and model local prerequisites separately.

## Goals / Non-Goals

Separate local progress from qualification and release. Production approval stays separate.

## Decisions

Define local component and preliminary evaluation records after architecture approval. Mirror the technical edges for deeper P0 engineering separately from production dependencies. Use a checked graph with explicit exceptions for the first local slice. Reject missing prerequisites even if both copies drift together. Existing implementation, acceptance, security and release owners retain all gates.

## Risks / Trade-offs

Local success can obscure missing release evidence. Keep final checks open until independent review. Roll back by disabling the local path and retaining original evidence and pins.
