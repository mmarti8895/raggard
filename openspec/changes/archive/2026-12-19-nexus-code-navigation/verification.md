# RG-EVAL-NEXUS-NAV verification

December 19, 2026. Local evaluation only. The approved scope covers JavaScript and Python navigation and optional contract fields on top of the Git evaluation at 1f7d3aa. This contributes partial FR-07, FR-08, FR-09 and CORE-101 evidence.

## Baseline and plan

The original catalog rejected the navigation field with 422. The first design pass checked compatibility with the lexical API. An independent architecture review recommended a bare identifier and line numbers from each syntax parser. The second pass confirmed that bytes, scope and result order can remain with the parent process.

Verify each language independently before integrating selection and provenance. Test the public clients after the shared behavior passes. Review the integrated change and record any deviations. Neither the selected repository nor the production dependency backlog receives edits from a query.

## Task 1.1

`npm install acorn@8.19.2 --save-exact --ignore-scripts --no-audit --no-fund` added one package in nexus. The installed version, license and integrity matched the metadata. `npm audit --omit=dev` reported zero findings. Both test suites failed before their helpers existed. Four JavaScript and four Python classifier tests then passed, including invalid syntax, non-execution, Unicode, false positives and line ordering. The parser modules reached 100% measured coverage. The JavaScript stdin launcher also passed.

## Task 1.2

Initial catalog tests failed on the new selector. From nexus, `node --test --experimental-test-coverage --test-coverage-include=agents/navigation.mjs --test-coverage-include=agents/query.mjs tests/navigation.test.mjs tests/query.test.mjs` passed 11 tests at 100% for both modules. Tests cover mixed languages, selection order, result limits, original UTF-8 spans, invalid syntax and selected types, missing runtimes, expired deadlines and unchanged lexical queries.

## Task 1.3

MCP schema and Python argument tests failed before client integration. `npm --prefix nexus run parity` passed 25 cases across real MCP stdio, HTTP and Python after branch advancement. These include all three roles and misses in both languages, a malformed mixed request and a disallowed plain source. A local jsonschema 4.26.0 check validated seven sample request and response pairs. With example-navigation.json the live HTTP call returned planSearch at line 205, bytes [6238, 6281). Python found its declaration at line 96 and the NexusError class at line 13. Prettier passed after formatting the contract.

## Task 1.4

Independent review identified reserved JavaScript words accepted as symbols and incomplete parser responses interpreted as empty hits. Both regression tests failed before the fixes. Acorn now validates the bare name and the parent checks ordered line numbers, original spelling, bounds and completeness per selected file. The full regression results follow.

On Windows with Node 24.14.0, Git 2.53.0.windows.1 and Python 3.10.11 the following checks passed.

- `npm --prefix nexus test` passed 53 tests with 100% measured lines, branches and functions. `npm --prefix nexus run lint` and Prettier checks for the OpenAPI document and example catalog passed. JavaScript runs directly without a build step.
- From nexus, `uvx --offline coverage run --branch -m unittest discover -s tests -p 'test_*.py'` passed 15 tests. `uvx --offline coverage report --include='*nexus_eval.py,*python_symbols.py' --fail-under=100` measured 100% statement and branch coverage. Ruff lint, Ruff formatting and mypy 1.18.2 passed for all four Python files.
- `npm --prefix nexus run browser` passed desktop, tablet and mobile regression checks with CHROME set to Chromium headless shell 1217. Navigation is available only through the agent interfaces.
- `python -I -B scripts/sandbox.py` passed all eight negative self-tests and verified 170 requirements and 42 tasks. `openspec validate --all --strict` passed all six active changes.

The evidence covers syntax within selected Git snapshots. It does not establish project-wide type or binding resolution, external MCP host compatibility, a hardened multi-user parser sandbox or production readiness.
