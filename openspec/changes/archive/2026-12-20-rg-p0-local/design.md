## Context

The local workspace already supports two sources and offline chat but only uses keywords on its combined selection. Operators also need a reversible PostgreSQL foundation.

## Goals / Non-Goals

Integrate authorized local retrieval and persistence. Production approval stays separate.

## Decisions

Use the existing workspace session, source worker, verified local encoder and evidence pipeline. Opt in at launch, keep vectors ephemeral and default to lexical. No new public API, prompts to hosted models or persistent private data. Independently implement a versioned PostgreSQL and pgvector projection in an isolated synthetic database. Require current grant checks at read time, bounded queries and atomic version updates. Connect only after parity and privacy verification.

## Risks / Trade-offs

Local success can obscure missing release evidence. Keep final checks open until independent review. Roll back by disabling the local path and retaining original evidence and pins.
