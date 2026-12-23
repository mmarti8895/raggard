# Tasks

Use the [acceptance groups](verification.md) and [ownership rules](review.md). Paths below are under nexus unless stated. Migrate affected locators and disabled-state assertions in tests/dom.test.mjs, tests/browser.mjs and tests/collection-browser.mjs alongside each UI change. Integrate the standalone entry points together after all three local types are ready. Each behavior includes red then green tests, relevant help, traceability, independent review and evidence. Keep shared files under one integration owner. Run G on every candidate and repeat all affected groups after fixes. The first group can ship locally without groups 2 or 3. No task grants permission.

## 1. Add local sources

- [ ] 1.1 SM01, SM07. After planning approval, implement the shared chooser, empty state, source switch and disabled reasons in source-manager.mjs, app.mjs, app.css and server.mjs. Verify U and B with source-manager.test.mjs, dom.test.mjs, server.test.mjs and source-manager-browser.mjs. Retain screenshots, zero-side-effect checks and UX review.
- [ ] 1.2 SM03, SM05, SM06. After 1.1, integrate Paste Text, the single explicit commit, invalidation, dismissal and focus handling in app.mjs and source-manager.mjs. Verify U and B in the chooser, DOM and browser tests with retained drafts, whitespace, stale events and duplicate activation. Record engineering review and before/after state.
- [ ] 1.3 SM02, SM05, SM06. After 1.2, stage independent Files atomically in source-manager.mjs and app.mjs. Verify U, F and B including privacy, fidelity, exact budgets, last-item failure, interruption and individual removal in chooser, DOM and Chromium tests. Record limits, citations and security review.
- [ ] 1.4 SM04–SM06. After 1.3, embed the existing new-folder review in app.mjs and app.css, retaining separate refresh. Verify F and B in DOM, collection-browser.mjs and chooser tests. Capture nested evidence bytes, cancellation races, refresh suspension and architecture review.
- [ ] 1.5 SM01–SM07, SM09 local boundary. After 1.4, reconcile the Sources, composer and command palette entry points, guide, README files and evidence. Verify U, F, B, W (unchanged controls), P and G on the integrated local flow, including browser.mjs, accessibility, scope preservation and transport isolation. Retain screenshot matrix, independent regression review, coverage and candidate hashes.

## 2. Manage sources

- [ ] 2.1 SM07–SM08. After 1.5, unify local source details, availability, inclusion and search-only controls in app.mjs and app.css. Verify U, F and B with DOM and chooser tests for precise scope, graph limits and insufficient evidence. Retain keyboard, narrow layout and ranking proof with UX review.
- [ ] 2.2 SM06–SM08. After 2.1, distinguish exclusion, discard, refresh and retry in app.mjs. Verify F, B, P and G with collection and chooser tests for before/after replacement, same-name reuse and stale disclosure. Retain diff, recovery, cleanup and independent security review.

## 3. Explain paired capabilities

- [ ] 3.1 SM01, SM07–SM09. After 2.2 and a fresh overlap check, reuse the selector presentation in workspace.html, workspace.mjs, workspace.css and connected.mjs. Retain separate joint review and search. Verify W and B with connected, workspace, sources and bridge tests for mixed roots, pin status, denial and expiry. Capture independent architecture and security review.
- [ ] 3.2 SM07, SM09. After 3.1, show truthful database availability and route only existing synthetic operators to their separate workflow in workspace.html and workspace.mjs. Verify W and B in workspace and postgres-browser tests. Retain simulation labels, test versus approval proof, absence of live calls and UX review.
- [ ] 3.3 SM01–SM09. After 3.2, exercise integrated workspace modes, independent grants, disposal and recovery. Recheck U, F, B, W, P and G. Retain independent regression review, final documentation, traceability, screenshots and candidate hashes.

## Workflow follow-up

Separate proposals are required for persistence, new connector operations, website ingestion, live database activation and extra file formats. They are outside this change.
