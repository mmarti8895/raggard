## Context

Prior single-engine checkpoint observations do not establish comparable authorization and accounting semantics.

## Goals / Non-Goals

Compare bounded workflow execution. Production approval stays separate.

## Decisions

Compare a versioned, synthetic approval and read workflow in a narrow typed engine and pinned LangGraph under existing qualified isolation. Independently count broker dispatches and receipts. In-memory tests establish only process-local semantics. Require qualified PostgreSQL checkpoints for durable claims. Keep DSPy behind a broker adapter and recursion and caching off. Do not retry prohibited paths.

## Risks / Trade-offs

Local success can obscure missing release evidence. Keep final checks open until independent review. Roll back by disabling the local path and retaining original evidence and pins.
