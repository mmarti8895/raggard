# Deliver a local Raggard command

Use the [design and command examples](design.md) and the [behavioral requirements](specs/local-cli/spec.md). These tasks are proposed. Do not start implementation until 1.1 passes.

For each behavior, reproduce the missing result in a failing test first. Implement the smallest change, run the relevant checks below and record evidence before checking the box. Update the relevant README examples in the same work item. Each group depends on the prerequisites named below. Review each change independently before merge.

## 1. Confirm the scope

- [x] 1.1 Record owner approval of the proposed local CLI, install behavior, temporary grants and command names under AGENTS.md. Map the approved work into the local backlog and traceability records under ADR 0014. Verify the production dependency graph and release gates are unchanged with `python -I -B scripts/sandbox.py`.
- [x] 1.2 After 1.1, record the baseline at the implementation base revision. Run the existing two README checks, the sample catalog query, a Git preview and the browser launch. Compare actual outcomes with the planning evidence in design.md. Keep private codes and inputs out of receipts.

## 2. Launch from a clean checkout

Requires 1.2. Covers first use and local prerequisites.

- [x] 2.1 Test and add the two checkout launchers and the shared menu in `nexus/cli.mjs`. Cover help, Back, Cancel, redirected input, missing Node, paths with spaces and quoted arguments on Windows and Linux. Verify the basic browser works with Node alone.
- [x] 2.2 After 2.1, test and implement read-only `doctor` with human and JSON output. Distinguish missing optional tools from failure of the requested feature. Verify no downloads, source reads or provider calls.
- [x] 2.3 After 2.2, test and implement consent-based `setup` and `setup --checks`. Exercise fresh, healthy, conflicting, concurrent, interrupted and offline installs in disposable checkouts. Launch from an unrelated project and try redirected install paths. Compare both projects' lockfiles and existing environments before and after. Verify repeat setup performs no install.

## 3. Replace the two piped JSON examples

Requires 2.3. Covers the candidate CLI boundary in FR-09 and SCN-07. No execution acceptance.

- [x] 3.1 Test and add guided and explicit `check query` and `check node run`. Compare both sample requests and normalized results to the original validator. Exercise separate field name and value prompts. Verify no network, node execution, source reads or generated answer.
- [x] 3.2 After 3.1, verify duplicate and unknown inputs, UTF-8 size boundaries, unavailable validator, timeout and cancellation. Confirm safe errors and exit codes on both platforms. Keep the original stdin command working.

## 4. Search approved files

Requires 2.3. Can proceed independently of group 3. Covers local FR-04, FR-07, FR-08 and FR-09 behavior.

- [x] 4.1 Test and add `query` over explicit catalogs. Compare terminal and JSON results against the existing client for source IDs, code navigation, indexed scope and supported ranking modes. Check line, version, excerpt, status and warnings.
- [x] 4.2 After 4.1, test no match, conflicting selectors, bounds, missing models, permission withdrawal and missing sources. Verify that explicit semantic failure cannot silently become keyword success. Confirm that denied output reveals no content.
- [x] 4.3 After 4.1, test and add Git catalog preview, confirmed save and refresh with reuse. Try changed HEAD, stale review, invalid destinations, interrupted writes and duplicate names. Query the saved selection and verify older catalogs remain independent.

## 5. Open the connected workspace

Requires 2.3. Independent of groups 3 and 4. Covers CW-01, CW-03 and CW-05 through CW-08 for existing local features.

- [x] 5.1 Test and add folder, Git and combined workspace launch. Add an opt-in close notification to `nexus/connected.mjs`. Exercise the private terminal, disjoint roots, revision pin, pairing expiry, changed grant, Ctrl+C and startup failure. Verify the close response completes and the port and grant disappear after Close session, revocation and expiry both before and after pairing. Verify agent permissions stay unchanged.
- [x] 5.2 After 5.1, connect prepared model and retrieval options. Verify keyword-only operation, unavailable embeddings and explicit local Qwen selection. Check preview, Ask, Stop, Retry and withdrawal in a real browser. Confirm no disclosure before Ask or after withdrawal.

## 6. Verify the complete user journey

Requires groups 3, 4 and 5.

- [x] 6.1 Replace the README's primary shell recipes with the verified short commands and menu steps. Keep advanced and legacy commands accessible. Run every new example from fresh Windows and Linux checkouts. Verify the two check examples require neither a pipe nor manual JSON.
- [x] 6.2 Conduct independent engineering and regression review of the final diff. Run the checks below. Fix defects and repeat affected checks. Record results, screenshots, recording, limitations and remaining blockers in this change's verification.md. Update traceability and task status without advancing production acceptance.

## Verification

Run these checks from the root after the relevant component exists.

- Run `npm --prefix nexus test` and `npm --prefix nexus run lint`. Include new CLI tests in the existing test glob. Require 100% changed line, branch and function coverage. Exercise both launchers in real shells.
- Run `npm --prefix nexus run parity` and `npm --prefix nexus run browser`. Use the [prepared two-source session](../../../../nexus/README.md#first-session-with-two-sources) through the proposed launcher. Verify the new entry point as well as the existing driver.
- Use the [foundation checks](../../rg-p0-foundation/qualification.md#reproduce) in the developer environment for validation parity, lint, type checks, coverage and wheel build. Preserve frozen inputs.
- Run `openspec validate rg-local-cli --strict`, `openspec validate --all --strict` and `git diff --check`.
- Compare base and candidate on the same host and fixture. Alternate the original and new paths. Record time to a ready browser and a cited query, prompt count, subprocess count and installation attempts. Fail if existing deadlines are exceeded, repeat setup reinstalls anything or a normal query starts an extra service.
- Record sanitized commands, exit codes, revision, platform and actual results. Capture the menu, first answer, source confirmation, denied request and recovery. Check desktop, tablet and mobile layouts, keyboard use and overflow. Redact private codes and paths. Record a short walkthrough for owner review. Keep merge, push, archive and release separate.
