# Tasks

Prompt D requires explicit approval of the immutable [review](review.md) and [scope](proposal.md). Use the [requirements](specs/nexus-folder-collection/spec.md), [decisions](design.md), [interfaces](interfaces.md) and [verification matrix](verification.md). Every row there supplies the corresponding requirement IDs, red case, acceptance, evidence and independent reviewer. Paths below are relative to nexus. U, B, P and G refer to the exact commands in verification.md. Run applicable tests with every slice, including current interface controls before integration. Update README guidance with the behavior. Record evidence before checking a task. One owner at a time per shared file.

## 1. Inspect the delivered selection

- [x] 1.1 After approval, the browser domain owner validates the complete metadata set and identities in collection.mjs and tests/collection.test.mjs. U must prove zero content reads on a rejected tree and two distinct nested README paths. Document curated input constraints.
- [x] 1.2 After 1.1, the same owner applies existing privacy checks and bounded sequential byte inspection in collection.mjs. Add exclusion, decoding, privacy, denial and interruption controls to tests/collection.test.mjs. U must reconcile fixture A without excluded disclosure. Document supported files.
- [x] 1.3 After 1.2, the same owner computes remaining storage, isolated group and enabled passage limits with the current engine. Cover disabled and over-limit drafts in tests/collection.test.mjs and tests/engine.test.mjs. U must preserve all caps and ordinary behavior. Document narrowing guidance.

## 2. Add and search one source

- [x] 2.1 After 1.3, the frontend owner adds Folder and the reviewed preview through app.mjs, app.css and the exact server.mjs asset mapping. Extend tests/dom.test.mjs, tests/server.test.mjs and the proposed tests/collection-browser.mjs. U and B must show naming, hierarchy, capacity and accessible refusal without a write route. Update the walkthrough.
- [x] 2.2 After 2.1, the frontend owner connects one approval, indexing progress and atomic publication in app.mjs and collection.mjs. Add U and B controls for cancel, deadline, supersession and retry. Only a complete group may become selectable. Document operation states.
- [x] 2.3 After 2.2, the retrieval owner connects scoped selection, existing ranking, Studio limits and child citations in app.mjs and collection.mjs. Extend explore.mjs only if necessary for accurate labels. U and B must reproduce both original byte slices and a valid empty result without unrelated evidence. Document citation inspection.

## 3. Manage the collection

- [x] 3.1 After 2.3, the lifecycle owner adds re-selection, suspension, exact comparison and safe count reuse in collection.mjs and app.mjs. U and B must prove A to B clean equivalence and no restoration after failed or cancelled refresh. Document fresh approval and recovery.
- [x] 3.2 After 3.1, the lifecycle owner adds collection withdrawal, policy invalidation and stale-view cleanup in app.mjs and collection.mjs. U and B must verify hidden and open views, interrupted work, identical retry and unaffected unrelated selections. Document the distinction between deselection and withdrawal.
- [x] 3.3 After 3.2, the frontend owner finishes interaction and focus refinements in app.mjs and app.css with tests/dom.test.mjs and tests/collection-browser.mjs. Repeat U and B, record the CW-08 before/after review and an independent first-use retest. Update accessible instructions and limitations.

## 4. Verify independent audiences

- [x] 4.1 After 3.3, the lead integrates the browser boundary checks with existing tests/parity.mjs and tests/collection-browser.mjs, runs U, B, P and G, and reconciles root and Nexus README instructions. Require independent replay, unchanged agent authority, no retained fixtures, 100% unit gates, strict validation, traceability and a new candidate manifest before completion.
