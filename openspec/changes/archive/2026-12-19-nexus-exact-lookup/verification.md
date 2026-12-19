# RG-EVAL-NEXUS-EXACT

Scope covers local lexical routing in the existing Nexus evaluation. Dependency nexus-agent-eval passed at 8ffd132. FR-04, FR-05, FR-08 and FR-09 have partial evaluation evidence only.

## Baseline and plan

On 8ffd132, queries against the sample catalog gave these results.

| Selection | Question | Observed | Required |
| --- | --- | --- | --- |
| requirements | `missing_ids` | Lines 235, 94 and 129 matched component words | No evidence |
| engine | `` `for` `` | Rejected as a stop word | Whole identifier hits |
| requirements | `"and the"` | Rejected as stop words | Literal occurrences only |
| requirements | `RAGFlow` | Lines 286, 68 and 94 | Same BM25 results on the same input |

The first design check preserved the lexical route and restricted source set. The second placed strategy selection before ranking to avoid losing later exact hits to early near matches.

- [x] Check the previous evaluation, approved local scope, API and graph constraints.
- [x] Verify the engine and its tests in isolation before integrating client explanations. Four new cases failed on the original engine. From nexus, `node --test --experimental-test-coverage --test-coverage-lines=100 --test-coverage-functions=100 --test-coverage-branches=100 tests/engine.test.mjs` passed 9/9 at 100%. An independent check of 9 symbols with 13 possible neighbors on either side passed all 1,521 combinations. `missing_ids` now yields no evidence, the quoted stop-word phrase has no literal hit, the marked loop keyword returns lines 53, 81 and 115 and RAGFlow keeps its three baseline lines.
- [x] Check the shared result through the real HTTP, MCP and Python entry points and browser. `npm --prefix nexus run parity` passed nine cases. The test reads exact bytes, checks digests and compares complete results. `npm --prefix nexus run browser` passed desktop, tablet and mobile with CHROME set to the installed Chromium headless shell build 1217. The browser checks include an exact phrase citation and a whole-identifier miss.
- [x] Review the integrated diff, rerun checks and retain findings. `python -I -B scripts/sandbox.py` passed all eight negative self-tests and verified 170 requirements and 42 tasks. `openspec validate --all --strict` passed all four changes. `git diff --check` passed.

## Review and regression

Independent review reproduced a false positive for `_123` and found that the MCP description left dotted names ambiguous. Regression tests failed before correction. The engine now treats valid underscore identifiers without letters as exact. MCP guidance directs callers to use double quotes for dotted names. The final boundary check covered 12 identifiers with 13 left and 13 right neighbors each, including Unicode marks, join controls and astral letters. All 2,028 cases passed.

On Windows with Node 24.14.0 and Python 3.10.11, these commands passed in the integrated checkout.

- `npm --prefix nexus test` passed 37 tests at 100% lines, functions and branches. `npm --prefix nexus run lint` passed formatting checks. JavaScript runs directly without a build.
- From nexus, `uvx --offline coverage run --branch -m unittest discover -s tests -p test_nexus_eval.py` passed 9 tests. `uvx --offline coverage report --include='*nexus_eval.py' --fail-under=100` passed at 100%. Ruff and mypy passed for the client and tests.
- A local jsonschema 4.26.0 check validated the four OpenAPI examples and three additional exact lookups against the query and result schemas. The documented sample lookup returned the `initialGraph` declaration on line 10.

Exact matches apply within a single passage. The engine does not distinguish a declaration from a reference. No third-party MCP host, production identity, vector retrieval, model, remote connector or platform comparison was tested.
