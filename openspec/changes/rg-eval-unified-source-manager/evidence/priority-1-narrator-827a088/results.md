# Priority 1 verification at 827a088

23 December 2026. The operator ended the Narrator work before the corrected sequence began. No new spoken observations. The [earlier walkthrough](../priority-1-sm07-68c2b3c/listening.md) and [keyboard repair](../priority-1-focus-68c2b3c/results.md) stand. No further listening session scheduled.

Verified the supplied [candidate manifest](../priority-1-focus-68c2b3c/inputs.sha256) SHA-256 `6b5eef81ef96968e17620c63e119e0e020690db4cce4830a8a8cfab44e523616`. All 499 ordered paths matched raw working bytes on clean initial-scaffolding at `827a0882c988234e37c5d1ce4e5f90f2626bfa90`. A native regression verifier independently confirmed exact membership, no links or duplicates, nine planning files and aggregate `c7157f04031507d3fa643c7c2b630fa480e77df1bc6b498c4512e316d2fcbd0f`. The only Nexus changes since 68c2b3c were the three documented focus correction files. No application edits this session.

OpenSpec 2.4.1 status and instructions apply reported spec-driven, all artifacts done, ready, 0/10. Rechecked the actual keyboard repair with both commands from the root.

~~~powershell
node --test --test-name-pattern="multi-file cancellation" nexus/tests/dom.test.mjs
node nexus/tests/source-manager-browser.mjs
~~~

One DOM test passed. Chromium keyboard, offline and axe passed. Both exited zero. The prior [U, F, B and G proof](../priority-1-focus-68c2b3c/checks.md) remains applicable to matching files. Strict OpenSpec change validation and 33/33 whole-tree validation passed. git diff --check passed.

A fresh Edge 159.0.4402.78 test window opened with three sources on the synthetic loopback page. The test supplied a synthetic directory to a picker event before the start shortcut. The sequence never reported START. Narrator 10.0.26100.10075 was installed and inactive when checked. No speech or audio collected. At the operator's request the verified test browser received a normal window close. The driver reported server closed and test directory disposed, then exited 1 on its early-close branch. Confirmed the dedicated browser process and temporary profile directory absent. No historical folders removed.

The independent review found tasks 1.1 through 1.4 otherwise eligible in order. The shared [SM07 speech criterion](../priority-1-picker/listening.md) remains unverified. No task marked complete. Task 1.5 also needs native Linux parity and verification of historical disposal. Both previously identified Windows directories were present on read-only inspection. [Minimal future approval](next.md) preserves the earlier removal rejection. No action on later groups, security holds, PostgreSQL, archive or publication.
