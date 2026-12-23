# Tasks

Run Prompt D only after review of this change and its digest. Each ID below is local to `rg-eval-catalog-lifecycle`. Read the [CLI requirements](specs/local-cli/spec.md), [workspace requirements](specs/nexus-cw-sources/spec.md), [contracts](interfaces.md) and [commands and proof matrix](verification.md). The lead owns integration, documentation, task marks and evidence. Module paths are relative to `nexus/` unless qualified. Test paths are under `nexus/tests/`. Land each behavior with its tests and corresponding help or documentation. Record the red assertion, green rerun, actual interface and independent verdict per row. Keep tasks open until required checks pass.

## 1. Inspect and compare a catalog

- [x] 1.1 After CLI approval, terminal owner adds selected-grant listing and freshness in `nexus/cli.mjs`, `cli-search.mjs` and shared grant/Git readers. C1 tests in `cli-search.test.mjs` and `query.test.mjs` distinguish committed HEAD, old pin and live file and refuse unsafe discovery. Update CLI help and README. Security reviewer checks redacted output.
- [x] 1.2 After 1.1, index owner reuses `agents/keywords.mjs`, `git.mjs` and query validation for C2. In `index.test.mjs` and `cli-search.test.mjs` prove missing, corrupt and incomplete states cannot report ready while approved ID lookups retain existing behavior. Document the diagnostic states. Engineering reviewer checks limits.
- [x] 1.3 After 1.2, terminal owner adds read-only comparison through `agents/onboarding.mjs` and `cli-search.mjs`. C3 tests in `onboard.test.mjs` and `cli-search.test.mjs` reconcile exact differences, zero eligible and invalid selections without publication. Document explicit scope. Architecture reviewer compares against pinned trees.

## 2. Withdraw and replace a grant

- [x] 2.1 After 1.2 and explicit local mutation approval, terminal owner implements preview and confirmed retirement in `cli-search.mjs` and `cli-private.mjs` with bounded filesystem helpers. C4 tests in `cli-search.test.mjs` plus native launchers prove identity, private storage, collision, denial and loss-of-access behavior. Add operator warnings and manual fallback. Security reviewer checks both operating systems.
- [x] 2.2 After 1.3 and 2.1, terminal owner adds interruption and recovery guidance and any demonstrated fixes in the existing publisher. C5 checks in `index.test.mjs`, `onboard.test.mjs` and `cli-search.test.mjs` cover races, missing companions, interrupted retirement, safe retry and clean equivalence. Update the refresh walkthrough. Regression reviewer verifies no reactivation.

## 3. Review sources in the paired workspace

- [x] 3.1 After paired contract approval, session owner extends `agents/sources.mjs`, `connected.mjs` and `workspace-openapi.json` for opt-in review. W1 tests in `sources.test.mjs` and `connected.test.mjs` reconcile classifications and active counts, prove legacy schema equality and reject unauthorized clients. Document the two shapes. Engineering reviewer checks real HTTP.
- [x] 3.2 After 3.1, session owner guards worker completion and invalidation in `agents/sources.mjs` and `connected.mjs`. W2 tests in the same suites prove cancel, withdrawal, expiry and identical-digest retry defeat delayed writes and disclosures. Update failure guidance. Security reviewer checks every interrupted state.
- [x] 3.3 After 3.2, frontend owner extends `workspace.html`, `workspace.mjs` and `workspace.css`. W3 in `workspace.test.mjs` and `sources-browser.mjs` proves keyboard review, warning, progress, stop, retry and withdrawal using real paired sessions. Update Nexus instructions. UX reviewer checks three rendered widths and focus recovery.

## 4. Demonstrate independent audiences

- [x] 4.1 After 2.2 and 3.3, integration owner extends default `parity.mjs` and related HTTP/MCP controls. P exercises short and long grants, denial during reads, explicit restart, correct raw citations, no stale results and audience independence. Document the replay. A fresh reviewer reproduces the whole route and checks all boundaries.
- [x] 4.2 After 4.1, lead runs G, reconciles the scoped trace matrix, records raw input hashes and redacted results under this change's `evidence/`, verifies disposal and requests independent regression review. Confirm strict change and tree validation and unchanged production gates.
