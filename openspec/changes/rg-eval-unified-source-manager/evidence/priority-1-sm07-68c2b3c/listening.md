# Supervised SM07 walkthrough

- [x] Complete the supervised walkthrough with the operator present. The operator accepted the run.
- [x] Exercise interrupted indexing and fresh approval. Confirm counts, focus after exit, and disposal.
- [x] Independently check focus inside the still-open modal at the indexing yield.

## Conditions

Windows Narrator 10.0.26100.10075 and Edge 159.0.4402.78. Used the [synthetic protocol](../priority-1-picker/listening.md) with Playwright, IPv4 loopback, a fresh foreground profile, an origin allowlist and offline mode after page load. The operator controlled Narrator. No audio captured. The driver supplied fixtures only to their intended file inputs. It held the first zero-delay loose-file indexing yield for listening within the existing deadline. No enlarged application timeout.

In the first attempt the folder chooser fired before the scripted picker step and the expected focus check failed. Cause unconfirmed. Closed that session, checked disposal and started fresh with a driver that checks for an already completed selection. No speech result from the first attempt.

## Second session, browser observations

| Operation | Count and observed state |
| --- | --- |
| Open from composer | 3, dialogTitle. No default choice. |
| Folder | 3. Requested a collection name and folder review, then only the review check after naming. Space on the review box enabled the picker. Tab reached directory. Enter supplied Orchid lab. |
| Review and approve | 3 at two-file review, 4 after confirmation. Focus on doc:3. The notice reported 2 indexed and 0 reused. |
| Paste Text | 4. With name Note and three spaces the status requested source text. With Lavender note. it reported readiness. Escape restored the add button. |
| Two loose files | 4. During the held yield the progress identified Guide.md, 0 processed and 2 remaining. The active element was BODY outside the modal. |
| Escape and late callback | 4. Focus returned to add. No additional workspace notice in the sampled state. |
| Reselect and confirm | 6. Focus on doc:5. The notice reported 2 sources added to context. |

The harness reported server closure and removal of the disposable profile and synthetic directory, exit 0. Narrator was still running immediately after browser close. A subsequent process check confirmed exit. No change to system settings. These observations do not establish what was spoken.

## Fixtures

Exact UTF-8 without trailing newline. The two README files each contain 19 bytes. Guide.md contains 13 bytes and Orchard.txt 14.

| File | Contents |
| --- | --- |
| Orchid lab/north/README.md | north orchid guide. |
| Orchid lab/south/README.md | south orchid guide. |
| Guide.md | Orchid guide. |
| Orchard.txt | Orchard notes. |

## Independent focus reproduction

On the unchanged candidate, use locked Chromium at 1440×844 and 390×844. Open Add Source from the composer using Enter. Choose Files and supply the two synthetic notes. Use the existing [browser test](../../../../../nexus/tests/source-manager-browser.mjs) first-yield control. Focus the enabled submit button and press Enter. Wait for indexing and two animation frames before checking modal.contains(document.activeElement). At both widths the page had focus but containment was false, with BODY active. Tab returned to Close Add Source, another Tab reached SUMMARY, Shift+Tab went back to Close Add Source. Escape returned to Add source. Releasing the callback left all three initial sources unchanged. Browser and server closed.

Independent engineering review confirmed the SM07 failure. The submit handler disables the focused button without transferring focus to another reachable control before yielding. The existing Chromium regression only checks focus after Escape. Synchronous abort restores the invoker, and the interaction contract requires a stopping state only during unresolved cleanup. No additional stop message is assumed.
