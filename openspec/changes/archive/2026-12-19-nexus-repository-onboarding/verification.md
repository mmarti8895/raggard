# RG-EVAL-NEXUS-ONBOARD verification

This local evaluation covers parts of FR-01, FR-07, FR-08 and RIH-01. It builds on the pinned Git reader and syntax navigation through fdc2b40. The operator reviews a scope at a single commit, then creates a private catalog. No change to the agent API, production authorization, source registry or deployment.

## Plan and reviews

1. Add bounded tree enumeration to the Git reader and exercise it against temporary repositories. Reuse Git process limits and pin validation.
2. Test and implement the operator command and selection rules. Validate the selected blobs before creating a new file.
3. Exercise the generated catalog through MCP, HTTP and Python after branch movement. Document invocation and limits.
4. Review the integration independently. Rerun coverage, client parity, lint, browser, planning and OpenSpec checks.

Architectural review favored an explicit literal scope, exact path boundaries and a required full pin on writes to prevent accidental widening. A second check against the existing reader retained the 20-source, 16 KiB catalog and per-query budgets. The command must reject invalid selections without partial activation.

## Task 1.1

From `nexus`, `node --test --experimental-test-coverage --test-coverage-include=agents/git.mjs --test-coverage-lines=100 --test-coverage-branches=100 --test-coverage-functions=100 tests/git.test.mjs` passed 6 tests with 100% lines, branches and functions. Real SHA-1 fixtures covered branch movement, replacement refs, literal paths, Unicode, executable, symlink and gitlink modes. Synthetic output covered SHA-256 metadata and malformed records. Prettier passed. Each Git command has a 3-second cap and 400,000-byte output limit.

## Task 1.2

The new behavioral suite initially failed with ERR_MODULE_NOT_FOUND for `agents/onboarding.mjs`. After implementation, `node --test --experimental-test-coverage --test-coverage-include=agents/onboarding.mjs --test-coverage-include=onboard.mjs tests/onboard.test.mjs` passed all 5 tests at 100% lines, branches and functions. `npm.cmd --prefix nexus test` passed 61/61 at 100% in each metric. Prettier passed. The tests verify path boundaries, deterministic IDs, collision rejection, pin stability, private diagnostics, exclusive creation, invalid content and count and byte limits.

## Task 1.3

`npm.cmd --prefix nexus run parity` passed the original 25 cases and 4 cases on an unedited CLI-generated catalog. A real checkout advanced after preview. MCP stdio, loopback HTTP and Python agreed on pinned JavaScript and Python line, byte range and SHA-256, and denied an excluded ID alone or with an allowed ID. MCP advertised only the grant IDs. The README PowerShell preview at 1250d8d returned 8 selected and 1 excluded. The existing query API and OpenAPI schema are unchanged.

## Task 1.4

Independent review identified three issues. A regression reproduced the loss of files such as `build.js` and acceptance of uppercase `.JS` outside the navigation contract. A second regression proved that explicit network output paths reached Git discovery. Both failed before correction and passed afterward. Follow-up review confirmed all three fixes. Correctness and maintainability checks retained the shared Git reader, catalog bounds and existing agent contract.

### Regression results

Tested implementation through `ce25ea2a4963139a9f03cf46e22ded4fd6e6e2ad` on Windows, Node 24.14.0, Git 2.53.0.windows.1 and Python 3.10.11. No new dependencies. The locked Nexus packages include Acorn 8.19.2, axe-core 4.10.3, jsdom 27.4.0, Playwright 1.60.0 and Prettier 3.6.2.

- `npm --prefix nexus test` passed 63/63 with 100% lines, branches and functions. `npm --prefix nexus run lint` passed. Native JavaScript runs directly without a compilation step.
- `npm --prefix nexus run parity` passed 25 existing cases and 4 onboarding cases. An additional temporary `git init --object-format=sha256` repository passed CLI preview, creation and a query that returned the original text and full 64-digit pin.
- From `nexus`, `uvx --offline coverage run --branch -m unittest discover -s tests -p 'test_*.py'` passed 15/15. `uvx --offline coverage report --include='*nexus_eval.py,*python_symbols.py' --fail-under=100` measured 100% statement and branch coverage. Ruff check, Ruff format check and mypy 1.18.2 passed for both modules and their tests.
- `npm --prefix nexus run browser` passed desktop, tablet and mobile using Chromium headless shell 1217. The operator command adds no browser controls.
- `python -I -B scripts/sandbox.py` passed 8 negative cases and verified 170 requirements and 42 planning tasks. `openspec validate --all --strict` passed all 7 changes. `git diff --check` passed.

### Production disposition

The owner authorized production work and pushes to the working branch. The operator still needs a trusted checkout, reviewed non-sensitive source files and a private directory on a local filesystem with hard links. This evaluation has no automated secret classification or per-client authorization within a catalog. Native distribution evidence, isolated worker qualification and PostgreSQL contracts remain open in [rg-p0-deps](../../rg-p0-deps/tasks.md). The [release criteria](../../../../DEFINITION_OF_DONE.md) still apply.
