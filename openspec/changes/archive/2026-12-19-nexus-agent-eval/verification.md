# RG-EVAL-NEXUS-AGENTS verification

December 18, 2026. The approved scope is local, read-only evaluation using the existing Nexus engine. This contributes partial evidence for FR-09 and SCN-07. It does not close either acceptance test. Production and Phase 0 decisions remain open, including the comparison with RAGFlow.

## Sequence and findings

1. Task 1.1 depends on the existing Nexus ranker. Tests exercise repeated passages, UTF-8 byte ranges and SHA-256, live edits, no match, deletion, catalog changes and attempts to select unlisted files. The engine tracks each occurrence before ranking.
2. Task 1.2 depends on 1.1. One catalog grants access to a single local operator. The HTTP listener requires a bearer token on IPv4 loopback. MCP stdio inherits the trusted operator scope. Python uses the HTTP contract. No production dependencies were added.
3. Task 1.3 depends on 1.2. A real stdio subprocess, loopback HTTP and Python agreed on the two successful result objects and equivalent rejection of unknown and empty selections. The parity test checks cited bytes and the whole-file digest independently. Independent review identified Python request sizing and the port 80 Host header. Both failed regression tests before correction and passed afterward. The client now limits input before serialization and always includes the port.

## Reproduction

Run from the repository root with Node 24 and Python on PATH. See [the guide](../../../../nexus/README.md) and [OpenAPI](../../../../nexus/openapi.json).

- `npm --prefix nexus test` passed 30 tests with 100% line, branch and function coverage on Node 24.14.0.
- `npm --prefix nexus run lint` passed Prettier checks.
- `npm --prefix nexus run parity` passed four scenarios with Python 3.10.11. The PowerShell example returned PRD excerpts at lines 286, 68 and 94 in the tested checkout.
- `npm --prefix nexus run browser` passed desktop, tablet and mobile with CHROME set to the installed Chromium headless shell build 1217. The default build 1223 was unavailable.
- From `nexus`, `uvx --offline coverage run --branch -m unittest discover -s tests -p test_nexus_eval.py` and `uvx --offline coverage report --include='*nexus_eval.py' --fail-under=100` passed 9 tests at 100% statement and branch coverage. Ruff check, Ruff format check and mypy 1.18.2 passed for the client and its tests.
- A local jsonschema 4.26.0 check resolved operation references and validated the component schemas, representative queries, real match and no-match results, and a sample error. No full OpenAPI conformance or third-party MCP host test was performed.
- `python -I -B scripts/sandbox.py` passed eight negative self-tests and verified the mapping of 170 requirements and 42 tasks. `openspec validate --all --strict` passed all three active changes.

## Limits

Only lexical extraction is evaluated. No external provider, authenticated multi-user identity, recursive execution, live SQL, node composition, durable acceptance, retrieval quality comparison or cross-tenant guarantee was tested. The local filesystem and process owner must be trusted. The prototype has no publish, deployment or migration step.
