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
