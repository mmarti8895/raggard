# Independent catalog ranking

20 December 2026, local development. FR-04, FR-08 and FR-09 under RG-DEV-LOCAL 1.4. See [design](design.md), [Python and CLI checks](python.md) and [live parity](parity.md).

## Design and implementation review

First review kept the new explicit-ID selector separate from existing repository scope. The second retained independent grants and required separate process opt-in for local embeddings. The session index and browser credentials never enter the agent. Ranking uses current selected files only. The original request limits still apply. The server checks file bytes and the catalog again before publication. The short synchronous ranking operation checks its deadline before release, with no promise of CPU preemption.

Initial tests failed on missing MCP discovery and explicit ranking. Implementation 05057c7 reused the session ranker. Independent review identified an incorrect route on a hybrid request with an unencodable query, inconsistent MCP and HTTP errors, and duplicate model loading. Failing regressions reproduced both interface problems. Commit 80e7398 reuses the verified encoder, reports lexical fallback and returns a fixed message for an unavailable model. Agent vector mode never substitutes keyword results. The integrated Python adapter is 46700e3 and the live transport test is 39ebdb9.

## Results

Run from `nexus` with Node 24, the pinned dependencies and verified local Potion files.

- `npm test` passed 244 tests with 100% line, branch and function coverage. `npm run lint` passed.
- `python -B -m unittest discover -s tests -p "test_*.py"` passed 24 tests. The Python client and its unit tests had 294 statements and 78 branches covered with zero misses. Ruff and mypy passed as recorded in the Python checks.
- `npm run browser` passed desktop, tablet and mobile. The presentation was unchanged. [Existing screenshots](../2026-12-20-rg-p0-local/ranking.md) show the live states reviewed for this path.
- `npm run parity -- --semantic` verified 65 cases, including 14 explicit retrieval cases through the CLI. The agent grants and browser roots were narrowed independently. No cross-session privileges were introduced.
- A separate CLI smoke run used the supplied example catalog, a random loopback port, an ephemeral token and `RAGFlow` against the `requirements` ID. Keyword, vector and hybrid each exited 0 with three hits. All nine source hashes and byte ranges matched the actual PRD file. The local server was stopped afterward. No credentials were retained.

The optional query command needs no package build. A shared database-backed workspace, shared revocation service, agent-side generation and production deployment remain outside this change.
