# RG-EVAL-NEXUS-SEARCH verification

Approved local evaluation for FR-03, FR-04, FR-05, FR-08 and FR-09. Depends on the reviewed incremental indexing evaluation at 4354440. Production gates and ID-scoped query behavior remain unchanged.

## Plan and reviews

The first review separated keyword ranking over the complete approved index from materialization of the three winning passages. Re-ranking a shortlist would change BM25 statistics. The second review identified a stale-index risk for nonwinning files and empty results. Verify the full grant against Git metadata before ranking and recheck the active grant before releasing evidence.

The Git metadata batch and pure ranking tests run independently in separate worktrees. The lead then integrates the reader, client contract and real parity fixture before the documentation, independent review and regression checks.

## Task 1.1

Both new suites first failed with missing exports. From nexus, `node --test --experimental-test-coverage --test-coverage-include=engine.mjs --test-coverage-include=agents/git.mjs tests/git.test.mjs tests/engine.test.mjs` passed 22/22 at 100% lines, branches and functions. Tests verified a single metadata-only batch, stale and incomplete grants, mixed pins, modes, malformed output, deadlines, global BM25 equivalence, Unicode and deterministic ties. Formatting and strict validation passed.

## Task 1.2

The first repository hit, stale-index and withdrawal tests failed against the ID-only reader. From nexus, `node --test --experimental-test-coverage --test-coverage-include=agents/query.mjs tests/index.test.mjs tests/query.test.mjs tests/navigation.test.mjs` passed 26/26 with 100% line, branch and function coverage in the reader. Only two winning blobs supplied three passages. Missing or changed objects, stale nonwinning metadata, changed digests, offsets and counts, mid-read withdrawal and expiry all withheld evidence. Ordinary ID queries and navigation passed. Strict validation passed.

## Task 1.3

The new Python and MCP tests initially failed on unsupported scope. The extended MCP schema agrees with OpenAPI. `npm --prefix nexus run parity` passed all 40 requests including the sole keyword hit at catalog position 21, a miss, mixed selectors and unsupported scope. `npm --prefix nexus test` passed 85/85 at 100% line, branch and function coverage. Python passed 17 tests at 100% statements and branches. Ruff, mypy, Prettier including openapi.json and strict change validation passed.

## Task 1.4

Independent review reproduced duplicate evidence from the offsets 0 and 00 in one record. A digest-matching regression failed first. The validator now requires canonical offsets. The regression passes for repository denial, ordinary ID fallback and refusal to reuse the malformed index. The reviewer confirmed the fix.

### Verification results

Implementation tested at `0fa5f4dedb0bb45d062ac6a2b3f768b03dec5506` on Windows with Node 24.14.0, Git 2.53.0.windows.1 and Python 3.10.11. No new dependencies. The local evaluation uses native JavaScript and Python without a separate compilation step.

- The [README walkthrough](../../../../README.md#search-without-picking-files) built 40 Git entries from `node nexus/onboard.mjs --repo . --include nexus --indexed` using a temporary private output and the preview pin. Searching for deadline via direct query, HTTP, Python and MCP stdio returned the same three lines of nexus/agents/git.mjs at 113, 157 and 195. All client results matched, including the commit.
- `npm --prefix nexus test` passed 85/85 with 100% measured lines, branches and functions. `npm --prefix nexus run parity` passed all 40 cases. `npm --prefix nexus run lint` and Prettier on nexus/openapi.json passed. `npm --prefix nexus run browser` passed desktop, tablet and mobile using Chromium headless shell 1217.
- From nexus, `uvx --offline coverage run --branch -m unittest discover -s tests -p 'test_*.py'` passed 17/17. The coverage report showed 100% statements and branches. Ruff check and format passed. Mypy 1.18.2 passed after correcting an ambiguous test input type.
- `python -I -B scripts/sandbox.py` passed eight negative cases and verified 170 requirements and 42 planning tasks. `openspec validate --all --strict` passed all nine active changes. `git diff --check` passed.

### Boundaries

Repository mode uses keyword counts loaded from the trusted local grant and companion index at startup. It searches only approved files at one pin. Scope never defaults to all files. Exact matching and navigation still select IDs. The four-second budget and combined materialization limits can reject a request. This work does not establish production access controls, semantic retrieval, external MCP host integration or release readiness.
