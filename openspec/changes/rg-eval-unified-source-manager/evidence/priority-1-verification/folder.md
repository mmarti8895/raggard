# SM04 and SM07 follow-up on disabled folder selection

The operator reported a disabled Choose folder control. The supervised run did not log form values. Its precise field state is unknown. Two separate effects were reproduced using the sealed application in a disposable Edge profile with synthetic inputs.

1. The application disables the directory input until both a nonblank collection name and the reviewed-export acknowledgment are present. The footer says “Name your folder and review the export first.” even when the name is complete. It does not identify the missing checkbox in that state. Edge shows “Choose Files” inside the native control under “Choose folder”. This is a usability issue to review. Preserve the acknowledgment and the one-time copy boundary.
2. The test driver used in the listening window intercepted all file choosers and supplied two in-memory documents only for the loose-file input. Even after enabling the directory picker, that driver would not deliver a folder. This affects that test window after activation. It does not explain an already disabled control. A future supervised run should handle each input explicitly with its own synthetic fixture.

## Reproduction and actual results

Use the two [native zoom profiles](zoom.md). In each profile choose Folder from the composer. Test empty fields, acknowledgment alone, spaces with acknowledgment and a name alone. All four states kept the input disabled. Enter Field notes and press Space on the review checkbox. Tab reached the enabled directory input. Clearing the name disabled it again. Reentering the name with the checkbox still selected enabled it. Both input orders worked.

Activate the input with the supervised chooser handler attached. The event carried id directory, which failed the driver's file-only condition. The enabled input remained empty and no source was published. Using the same intercepted Playwright FileChooser, explicitly deliver the path of a temporary Orchid lab directory containing north/README.md and south/README.md with synthetic UTF-8 text. Expand both summaries before checking visible paths. Initially the closed disclosures showed only north and south. Both full paths appeared after expansion. Review kept three sources. Keyboard approval produced one additional collection, “Ready · 2 indexed · 0 reused”, with doc:3 focused at 100% and Sources at 200%. Both temporary profiles and the directory were disposed. These checks exercised the browser's directory input with synthetic data. No claim of manual Windows file-dialog selection or spoken folder output.

| Native zoom | Name only | Both prerequisites | Intercepted | Review | Result |
|---|---|---|---|---|---|
| 100% | [Disabled](folder-disabled-1.png) | [Enabled](folder-enabled-1.png) | [No delivery](folder-unanswered-1.png) | [Two children](folder-review-1.png) | [Added](folder-added-1.png) |
| 200% | [Disabled](folder-disabled-2.png) | [Enabled](folder-enabled-2.png) | [No delivery](folder-unanswered-2.png) | [Two children](folder-review-2.png) | [Added](folder-added-2.png) |

From the repository root, ran `node nexus/tests/collection-browser.mjs` under locked Chromium and again with process-local CHROME set to the existing Edge executable. Both exited 0. Each verified three eligible files, 70 bytes, three skipped, one approved collection, both original citation slices, a miss, refresh with one reused and two indexed, withdrawal and refusal. Keyboard, recovery, removal and focus passed at 1440, 820 and 390. These are browser checks only.

Independent engineering review confirmed the trimmed name and acknowledgment gate in nexus/app.mjs, the generic message and the similar appearance of the disabled and enabled native button. The operator's actual field state remains unknown.

Proposed separate correction within Priority 1 scope. Show the exact outstanding prerequisite adjacent to Choose folder and associate it accessibly. Test both entry orders, clearing a valid name and unchecking acknowledgment. Explain the native button label where necessary. Keep every security check and the single confirmation. No application fix authorized in this verification pass.
