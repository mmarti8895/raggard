# RG-EVAL-NEXUS-GIT verification

The owner approved a local evaluation with optional Git evidence on December 19, 2026. It depends on the completed exact lookup evaluation at 12a5e91. Relevant requirements are FR-01, FR-07, FR-08, FR-09 and CORE-101. RG-P0-CODE remains dependent on RG-P0-INGESTION.

## Checks and responsibility

1. Verify object access in isolation with real local Git objects and controlled rejection cases.
2. Verify the shared catalog and engine against the same immutable bytes, then compare ordinary source behavior.
3. Exercise three real entry points, check the contract, rerun regressions and record independent review.

The first design review separated operator-approved pins from client requests. The second selected raw Git object reads over a checkout or file copy. A working file can change after approval, and a checkout can run configured transformations. Independent tests use synthetic author information and a temporary repository with no inherited global Git configuration.

## Task 1.1

`node --test --experimental-test-coverage --test-coverage-include=agents/git.mjs --test-coverage-lines=100 --test-coverage-branches=100 --test-coverage-functions=100 tests/git.test.mjs` from nexus passed three groups at 100% after the initial missing-module failure. Prettier passed. The branch advanced to B, a replacement ref pointed A to B and the working tree changed. A still produced its original bytes. Invalid pins, path traversal, .git indirection, redirected checkouts, nonregular entries, deadlines, NULs, malformed UTF-8 and oversized objects were rejected.

## Task 1.2

Both new catalog tests initially rejected object entries. After integration, `node --test --experimental-test-coverage --test-coverage-lines=100 --test-coverage-branches=100 --test-coverage-functions=100 tests/query.test.mjs tests/engine.test.mjs tests/git.test.mjs` passed 21 tests at 100% from nexus. Tests verified mixed live and pinned selections, non-identifier results without symbols, raw UTF-8 offsets, digests, claim linkage, catalog changes, redirects, unavailable objects and forbidden request overrides. A local jsonschema 4.26.0 check validated seven real queries and responses with the pinned sample, including the initialGraph symbol at commit 12a5e91dc3f34b56d7917c6049dd7ce832b67e6b.

## Task 1.3

`npm --prefix nexus run parity` passed all 15 scenarios across real HTTP, Python and MCP stdio. After a branch advance and an uncommitted edit, all three clients returned A with valid hashes and spans. No B or working-tree text was returned. Independent review confirmed the sample citation, requested a mixed-source missing-commit rejection case and flagged temporary checkout cleanup on setup failure. Both were addressed. An isolated missing-Git probe reproduced a leftover directory before the fix and observed an empty parent afterward.

## Integrated results

Windows, Git 2.53.0.windows.1, Node 24.14.0 and Python 3.10.11. The sample server returned line 10 of `nexus/engine.mjs`. A separate read of the committed blob confirmed the SHA-256 and UTF-8 byte range [144, 176).

- `npm --prefix nexus test` passed 43 tests at 100% line, function and branch coverage. `npm --prefix nexus run lint` and Prettier checks for the sample and OpenAPI JSON passed. JavaScript runs directly without a build step.
- `npm --prefix nexus run browser` passed desktop, tablet and mobile twice with CHROME set to Chromium headless shell 1217. The first run logged Chromium staging buffer errors. The repeat passed without the log. The browser has no Git access.
- From nexus, `uvx --offline coverage run --branch -m unittest discover -s tests -p test_nexus_eval.py` passed nine Python tests. `uvx --offline coverage report --include='*nexus_eval.py' --fail-under=100` reported 100%. Ruff check, Ruff format check and mypy 1.18.2 passed.
- `python -I -B scripts/sandbox.py` passed eight negative self-tests and verified 170 requirements and 42 tasks. `openspec validate --all --strict` passed all five active changes.

This verifies a trusted checkout with a real .git directory. It does not establish semantic navigation, third-party MCP host interoperability, multi-user authorization or production readiness.
