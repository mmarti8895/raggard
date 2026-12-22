# Tasks

Scope and commands are in [verification.md](verification.md). Each task requires recorded red, green and independent review before completion. Use the task number under this change as the unique ID. The lead integrates shared files serially. No task depends on Hermes.

## 1. Ingest a long document locally

- [x] 1.1 Ingestion owner after approval and card 01. For FR-02 and RIH-04, reproduce the indexed Git failure with the A fixture in `nexus/tests/onboard.test.mjs` and `sections.test.mjs`. Reuse `agents/sections.mjs` and `agents/onboarding.mjs` for bounded heading-aware coverage. Prove 999, 1,000 and 1,001 without gaps or lost offsets. Regression reviewer checks A and records the failing and passing catalog results.
- [x] 1.2 CLI owner after 1.1. For FR-02 and CW-06, update `nexus/cli-search.mjs` and `tests/cli-search.test.mjs` for B. Verify human preview, actionable oversize rejection, redirected JSON compatibility and explicit publication. Security reviewer checks sanitized output and absence of partial files.

## 2. Retrieve and refresh evidence

- [x] 2.1 Retrieval owner after 1.1. For FR-04/08 and RIH-05, exercise C in `nexus/tests/query.test.mjs` and `index.test.mjs`. Adapt `agents/query.mjs` and shared ranking helpers only where red tests require it. Prove global rank, deterministic ties and original blob offsets, including the final passage. Independent reviewer compares raw source bytes and bounds.
- [x] 2.2 Retrieval owner after 2.1. For FR-04/08, prove D in query, HTTP and MCP tests. Correct only the demonstrated shared failure path. Security reviewer verifies empty versus denied results, changed grants during reads, unavailable objects and legacy explicit-ID behavior.
- [x] 2.3 Catalog owner after 1.2 and 2.2. For RIH-04/05, exercise E in `nexus/tests/index.test.mjs` and `onboard.test.mjs`. Reuse `agents/keywords.mjs` and the existing publisher. Regression reviewer checks counts, cancellation, deadlines, deletion, deterministic retry and legacy catalogs against a clean rebuild.

## 3. Prove the local product journey

- [x] 3.1 Integration owner after 2.3. For FR-08 and CW-06, extend `nexus/tests/parity.mjs` and existing evidence fixtures for F. Confirm the same authorized outcome through CLI, HTTP, Python, real MCP stdio and separately paired browser. Independent UX reviewer checks keyboard use, narrow and wide captures, withdrawal and recovery.
- [ ] 3.2 Lead after 3.1. For all references run G, update `nexus/README.md` and affected help, record traceability and cleanup in this change's evidence directory. Fresh reviewer reproduces the walkthrough and confirms no drift in schemas, permissions, unrelated interfaces or production gates. Keep any unverified task open.
