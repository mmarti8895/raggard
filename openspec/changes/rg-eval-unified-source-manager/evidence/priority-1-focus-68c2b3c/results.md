# SM07 accessibility checkpoint

**Keyboard focus defect closed.** The standalone Add Source dialog keeps focus on the indexing message when the submit button becomes disabled. Repeated Enter cannot trigger Cancel, and the next file respects the user's focus choice. See [the test results, screenshots and independent review](checks.md) and [completed work](todo.md).

The supervised walkthrough on the previous build is complete and accepted by the operator. The operator expressed overall satisfaction twice. The [listening protocol](../priority-1-picker/listening.md) distinguishes a general assessment from observed speech. The focus correction changes the screen reader's input. There is no post-correction listener observation of the first indexing message. In particular the possibility of a double announcement remains unverified. Browser assertions and images provide no speech evidence.

OpenSpec 2.4.1 reported spec-driven, ready, four planning artifacts done and 0/10 implementation tasks complete. Strict change validation and whole-tree validation passed with 33/33 items. git diff --check passed.

| Scope | Decision |
| --- | --- |
| 1.1–1.4 | Keep unchecked while the shared SM07 speech criterion is open. The keyboard defect has passed the focused checks and independent review. |
| 1.5 | Also needs native Linux parity and independent verification of earlier cleanup. Existing Ubuntu lacks the native tools required for parity. |
| 2.1–3.3 | Dependency and separate approval boundaries remain in force. No change to grants, security holds, PostgreSQL or production status. |

## Next verification

Use the existing synthetic [listening protocol](../priority-1-picker/listening.md) with a present operator on the corrected build. Establish what was heard for the disabled choices, folder guidance and approval, paste feedback, first indexing status, dismissal and final success. Distinguish the name of the returning control from any cancellation announcement. Record whether focus caused repeated speech. Only mark tasks supported by all applicable results. Preserve earlier evidence and use a fresh sibling. No further code changes, downloads, historical deletion, later groups or archive under this verification step.
