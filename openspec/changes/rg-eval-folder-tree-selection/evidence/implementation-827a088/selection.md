# Selection and publication checks

24 December 2026, Windows, synthetic exports only. See [inspection](inspection.md) for the pre-edit baseline. The source-manager chooser and its showTree renderer remain shared and unchanged. The folder view adds native checkboxes separately from disclosure. A set of validated relative paths belongs to one review. The review keeps metadata, not a second collection of texts. Only one folder reader operates at a time.

## 1.2 FT01 and FT02 • PASS

Before wiring the picker, the initially empty approval test failed and excess cases lacked editable controls. Real Chromium failed the assertion “Nothing selected on arrival”. Before the review fixes the selected counter gave bytes without UTF-16 units. Closing a dialog during inspection still read three files in the controlled fixture. Singular corrections said “1 document slots”.

~~~powershell
node --test --test-name-pattern="initially empty folder|folder projection|large safe folder" nexus/tests/dom.test.mjs
node --test --test-name-pattern="native close during inspection|each folder limit|without active guides" nexus/tests/dom.test.mjs
node nexus/tests/collection-browser.mjs
~~~

These cases passed in the integrated suites. Closing during the first read now stops after one. With zero active guides, 1,040 passages failed and 994 and 700 fit. With 19 starter passages, 1,059 and 1,013 failed and 719 fit. Independent UI tests admitted exactly 20 slots, 100,000 stored UTF-16 units and 1,000 active passages, then blocked one over each without evictions. Unchecking a file restored approval. A five-byte file measured three UTF-16 units in a tab with 1,209 projected units.

Real directory input, 3 eligible files, 70 eligible bytes and 3 exclusions. Native branch and leaf controls showed mixed state. Selection survived collapse. Empty and excessive selections could not be submitted. Tested axe and overflow in light and dark themes at 1440, 820, 390, 640 and 320 CSS pixels, plus half-width and half-height cases down to 195 CSS pixels. Tab, Space, Enter, Escape and recovery were exercised. Native Edge zoom separately tested both themes at 100% and 200%. The checkbox kept focus clear of the footer, approval was reachable and one approved item became the fourth source. See [narrow tree](browser/review-320-dark.png), [excess](browser/over-budget.png), [one child](browser/subset.png) and [native zoom](browser/native-2-dark.png).

An extra 160 CSS pixel experiment (320 divided by two) found the background bar needed 171 pixels. This is below the required 320 reflow width. No change to the shared bar and no pass claimed at 160.

## 1.3 FT03 • PASS

Before adding the second read, a changed final file published a fourth source instead of keeping three. Before the close guard, a delayed reread could install a replacement after native dismissal. The test counts active source entries separately from the unavailable retry panel. The unguarded case was reproduced with an in-memory control.

~~~powershell
node --test --test-name-pattern="a changed last file" nexus/tests/dom.test.mjs
node --test --test-name-pattern="separates UTF|native close during|distinguishes omitted" nexus/tests/dom.test.mjs
~~~

Both groups passed in the integrated suites. Reread only north/README.md and south/README.md in canonical order. Expected folder-v1 revision a66e63cbdc7e4610f1f89941bccc7d994a9db5cf50147a07b4eafc531ce136a1 matched. Spare was absent. The browser chose only south/README.md in a separate rebuild, missed North and matched Violet at line 2, UTF-8 bytes [18,31), compared directly to the file. The complete collection also matched [18,31) and [35,48). Same-size substitution, partial or newly excluded text, expiry, stale selection, delayed cancellation and native close prevented late publication. No approved subset gained an unrelated sibling.

## Independent review

The architecture pass separated inspection, projection and approval. The security pass checked tree validation, exclusion privacy, revision and admission. The UI pass identified separate unit counts and the dismissal guard. Regression review requested zero-guide and isolated limit checks, a direct citation slice on the approved subset and an inspection-close check. All were addressed. The reviewer re-read the final changes, help, READMEs and native zoom evidence, independently passed the 46 cases below and supported tasks 1.2 and 1.3. Browser execution was by the lead.

~~~powershell
node --test --test-name-pattern='folder|active guides|native close|approval rechecks|last file|cancelled approval|refresh selection' nexus/tests/dom.test.mjs nexus/tests/collection.test.mjs
git diff --check
~~~

No spoken-feedback claim. The acceptance contract for 1.4 remains open.
