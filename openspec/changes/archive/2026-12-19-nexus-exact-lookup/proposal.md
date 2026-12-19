## Why

In the local evaluation, searching for `missing_ids` can return three excerpts mentioning only “ids”. An agent needs to distinguish a verbatim match from related words.

## What Changes

- Select a strict identifier or literal phrase search for unambiguous lexical queries.
- Keep ordinary questions on BM25, preserve source selection and verify evidence through all existing clients.

## Capabilities

### New Capabilities

- `nexus-exact-lookup` covers deterministic lexical search strategies in the local prototype.

## Impact

RG-EVAL-NEXUS-EXACT follows the verified nexus-agent-eval prototype. Partial evidence for FR-04, FR-05, FR-08 and FR-09 only. Keep the v1 request and response shapes and lexical route. No new service, dependency, product API, index, model, provider or production gate change.
