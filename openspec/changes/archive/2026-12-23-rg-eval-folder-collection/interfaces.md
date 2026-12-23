# Select and manage a folder

This is the proposed interaction and acceptance contract for Prompt D. The current browser supports File and Paste.

## Operator walkthrough

1. Start the local workspace with `.\raggard.cmd open`, `.\raggard.ps1 open` or `./raggard open`. Follow the printed loopback address. No account, configuration file or model is required.
2. Select **Add source** from the composer, Sources or command palette, then **Folder**. Read “One-time copy in this tab. Reload clears it. Changes on disk require selecting the folder again. No model or agent access.” Enter **Field notes**. Acknowledge that the selection is a reviewed export with no links, repositories or inherited exclusions. Choose the synthetic **Orchid lab** directory.
3. Check the folder name, child paths, byte totals and exclusion reasons. Expand the two branches containing README.md. Choose **Index 3 reviewed files** once. Wait for **Ready**. **Cancel** remains available while reading and indexing.
4. Choose **Search only this folder**. Ask for `Orchid`. Check the second **south/README.md** citation against the original line below. Ask for `MissingQWZT99`. Expect a clear no-match state, no earlier excerpt and a focused question field.
5. Use **Refresh by selecting again**. Read “Choosing a replacement stops search in this folder immediately. Cancelling later keeps it unavailable.” Choose a fresh export, review the differences and confirm. Selecting the same name or root never proves continuity. Explicitly confirm the displayed replacement against the named target, even if all contents match.
6. Use **Remove folder**. Review the name, child count and effect on past answers, then confirm. The group disappears and old results cannot reopen. Focus returns to **Add source** or the next remaining source. No disk file changes. Close the tab and stop the local process.

A supported chooser is required for Folder. If it is unavailable, leave File and Paste usable and explain the limitation. Do not expose a fake control. No request for persistent filesystem permission. In contrast, `.\raggard.cmd workspace --folder "C:\Synthetic lab\Reviewed notes"` or `./raggard workspace --folder "/tmp/Synthetic lab/Reviewed notes"` runs the existing separate, interactive trusted-root workflow. Do not execute these examples without independently authorizing and staging that exact root. Never convert the browser's display path to either command.

## Review and status

Example for fixture A before indexing with the three bundled guides present. Show the operator's actual remaining capacity, including disabled files. Brackets here represent actions.

~~~text
Field notes                                      This tab only
Orchid lab                                       Snapshot awaiting approval
3 eligible files · 70 bytes · 3 skipped           14 document slots left after import
north/README.md                                  11 bytes
south/README.md                                  48 bytes
south/guide.txt                                  11 bytes
Skipped   1 unsupported · 1 binary · 1 private
[Index 3 reviewed files]  [Choose again]  [Cancel]
~~~

Show the proposed enabled passage count, storage used and remaining, active file count and revision separately. Expand **Details** for the full child and snapshot hashes. Once approved, display a single group with Include, details, explicit scoped search, refresh and removal. Expandable path rows are children, with no separate saved grants or loose-file mutation controls. Keep a visible **All selected sources** escape from exclusive search. Keep **Remove folder** available inside a refresh dialog and the child citation dialog. Move to an in-dialog confirmation with an explicit return action. Stop the pending review before showing it. Declining removal never restores a suspended selection. Never silently redirect a scoped question to other sources.

| Event | Visible feedback and next action |
| --- | --- |
| Inspect or index | Announce the phase, completed and total files and the next safe action. Show a labelled progress control and Cancel. Completed work includes reused rows. Never double-count them. |
| Nothing eligible | Explain exclusions by reason and offer another selection. Disable confirmation. A picker returning no entries is distinct from a completed scan with zero eligible files. |
| Capacity exceeded | Show the actual limit, used amount and correction. Suggest fewer files for storage, deselecting other sources for passage pressure or separately reviewing a connected folder. |
| Denied or unverifiable | Keep paths private. Explain why a reviewed export or different permission is needed. No hidden retry. |
| Invalid data, changed read, expired operation or interrupted publication | Show a copyable safe reason, current searchable count and **Select folder again**. Preserve a valid user-entered draft name while the dialog is open. Clear retained file content on failure. |
| Offline | Once the static app is loaded, adding, searching and removing a collection work offline. A lost static server cannot supply a new page. No background reconnect or fallback. |
| Withdrawal or tighter policy | Clear current and historical disclosures. Announce unavailability and focus the remaining safe action. No automatic reactivation. |

Use labelled native inputs, dialog title and description, live status and an alert for blocking errors. Focus the name on entry, then the first error or review heading on completion. Tab order follows the visual order. Enter on a form field must not bypass review. Escape cancels the pending operation and returns focus to the opener if still present. Closing a citation returns to its trigger or a safe fallback. Keep a visible focus indicator, text in addition to color, wrapping paths and reachable primary actions at 200% zoom. No hover-only details.

## Internal selection contract

These are design examples for tab memory only. No public JSON schema or transport is proposed.

- A selection is one complete browser-delivered list. Use only the provided relative path, file name, size and bytes. No inferred empty directories, absolute host paths, paths pasted as grant requests or disk freshness claims. A rescan always starts with an explicit fresh selection.
- Require a single exact root component and at least one descendant component. Require the final component to agree with the delivered filename. Reject malformed Unicode, absolute, drive, UNC, backslash, colon, control, bidi, empty, dot or parent segments. Reject ambiguous trailing spaces and dots. Apply the same checks after Unicode NFKC normalization. Reject normalization that introduces a separator. Inspect every component including the root under the mandatory name policy.
- Preserve original safe spelling for display. For collision checks compare NFKC followed by locale-independent lowercase per component. Reject equivalent full paths, conflicting normalized directory spellings and file/directory prefixes. Compare display names against existing ordinary names and groups with the same rule. A name is trimmed, nonempty, at most 120 UTF-16 units and a safe single component. Never truncate. Apply this check in either insertion order only when a collection, a child label or a reserved retry label is involved. Preserve ordinary-to-ordinary comparison exactly. Render untrusted strings as text.
- Check for `.git`, `.gitmodules` and `.gitignore` components throughout the list before filtering. Decline the whole selection on a visible marker or unsafe root. For structurally safe descendants count hidden, generated, private and unsupported paths as exclusions before reading. Accept only case-insensitive `.md` and `.txt`. Inspect child text with strict UTF-8 and the stricter folder policy even if optional tab masking is relaxed. Count invalid UTF-8 or NUL as binary. Skip confirmed binary, empty and private entries. An unexpected inspection error, failed read, timeout or size inconsistency blocks publication. Do not echo excluded data, raw errors or digests.
- Use deterministic order by UTF-8 bytes of the full safe path below the root. For a completed scan, delivered = eligible + skipped. Assign exactly one skip reason per rejected file. For refresh, eligible = added + changed + unchanged and previous = removed + changed + unchanged. Compare exact relative paths and child hashes. Renames count as a removal and an addition. Reuse is a subset of unchanged. Report removals by count alone.
- Hash the UTF-8 encoding of compact JSON `["folder-v1",[[path,bytes,lowercaseSha256],...]]` in the order above. Keep a separate non-repeating operation identity. Neither the digest nor the file name is a grant. A collection is bound to this tab, this explicit selection and current privacy decisions. Confirm only the current review. Changing a label or selection invalidates the earlier confirmation.
- Display a citation such as **Field notes / south/README.md**, line 3, bytes [35,48), **Orchid opens.** Show extraction as original UTF-8 text, snapshot time, retrieval time, mode, child hash and revision in details. The answer links to that exact occurrence.

## Interface compatibility

| Surface | Contract and examples | Refusal and verification |
| --- | --- | --- |
| Static browser | Local interactive management only. The app requests its existing assets and the one reviewed helper. No file submission. | No collection data in requests, URLs, console, persistent storage, logs, other tabs or exports. The server keeps rejecting writes. |
| Paired workspace | Host roots retain `POST /workspace/progress` with `{}` or `{"review":1}`. Prebuilt catalogs stay search-only. | No pairing code, CSRF proof, cookie or grant is issued from a picker. Test independent clients before and after tab removal. |
| CLI and automation | Existing `sources --catalog FILE --json` and `query TERM --catalog FILE --repository --json` operate only on independent grants. Scripted browser tests use synthetic selections. | No management command for a browser group. Assert redirected input terminates, one JSON result on success and empty stdout on refusal. Test spaces in paths. |
| REST and Python | Authorized `POST /eval/v1/query` with `{"query":"Orchid","scope":"repository"}` and `nexus_eval.query("Orchid", scope="repository", port=port)` see only their original grants. | Existing success and valid empty results stay unchanged. A browser-only ID must not disclose inventory. Unsupported fields remain rejected. |
| MCP | Initialize, list the read-only `context_query` tool, call with the same query and scope. | No browser group in discovery or access through a fabricated management tool. Stdio remains protocol-only. |

Use the [verification route](verification.md) to prove intentional differences. No new public operation, status code, credential, persistent identifier or API version.
