# Priority 1 verification checkpoint

- [x] Reconcile planning, current inputs and historical recovery without changing prior evidence.
- [x] Review the plan for scope. Limit the run to synthetic fixtures and the approved standalone surface. The two PostgreSQL changes require separate historical blobs for verification.
- [x] Review the plan for evidence. Separate actual speech from focus and live-region text. Check cancellation before and after releasing the late callback.
- [x] Complete the operator-supervised run from three to six sources. Close and verify disposal of the disposable session.
- [x] Review the indexing focus finding with an independent engineer. Reproduce it in locked Chromium at desktop and phone widths.
- [x] Run U, F, B and G. Review Windows control reuse with an independent regression verifier.
- [ ] Close SM07 only after the held-yield focus check and required listener observations pass together.
- [ ] Close 1.5 only after native Linux parity and prior disposal are verified. Keep later groups on hold.

## Proposed correction

Limit changes to nexus/source-manager.mjs and the two affected suites, nexus/tests/dom.test.mjs and nexus/tests/source-manager-browser.mjs, plus local evidence. Assert focus while the first indexing yield is held. Ensure Tab, Shift+Tab and Escape remain usable. Check repeated Enter does not trigger an unintended action when focus changes. Preserve cancellation, duplicate protection, atomic publication and the existing deadline. Require review, fresh affected checks and a new supervised check of any changed speech path.
