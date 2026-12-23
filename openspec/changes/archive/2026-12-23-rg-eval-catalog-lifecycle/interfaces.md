# Proposed operator contracts

These examples specify future behavior. The [walkthrough](verification.md) distinguishes existing and proposed commands.

## Local CLI v1

Register one Node command in [the current menu](../../../nexus/cli.mjs). Resolve caller-relative paths. Require an explicitly designated trusted local grant file. Anyone who can read a grant may use it. Require exclusive operator control of the private parent for mutation. Local OS access is the trust boundary. A copied file, digest, bearer token or principal string cannot establish operator identity.

~~~text
sources --catalog FILE [--json]
sources --catalog FILE --include PATH ... [--exclude PATH ...] [--commit FULL_ID] [--json]
sources --catalog FILE --withdraw-to NEW_SIBLING_DIR [--confirm REVIEW] [--json]
~~~

These are mutually exclusive forms. Reject extra options, repeated singletons, wildcards and ambiguous selectors. No implicit default catalog. In an interactive terminal the withdrawal form without a review value first shows the preview, then requests explicit confirmation. Declining makes no change. In JSON or redirected mode the same form returns only the preview until the operator supplies `--confirm`. Redirected input never prompts. JSON success emits one object and newline. Errors emit a stable code and safe guidance to stderr with empty stdout. Human output discloses that verification reads approved data. Offer help on all launchers.

| Form | Closed v1 result and scope |
| --- | --- |
| Inspect | `v:1`, `operation:"inspect"`, `access:"read_only"`, `index` and `files`. Each row has source ID, kind, availability, and for Git only, approved relative path, full pin and HEAD comparison. Show authorized live files by ID only. No absolute path or username. |
| Compare | `v:1`, `operation:"compare"`, full `commit`, `files` with ID, approved relative path and change class, and selection `skipped` totals. Require the existing trusted checkout, literal proposal scope and optional exact historical pin. Default to HEAD once. No implicit save. |
| Withdraw preview | `v:1`, `operation:"withdraw_preview"`, `review` and `count`. The destination must be an unused sibling directory. Show audience, impact and private retention warning before interactive confirmation. No move on preview. |
| Confirm withdrawal | `v:1`, `operation:"withdraw"`, `status:"withdrawn"`, `reusable` boolean. Return true for reuse only after full verification. A successful verified move never starts a reader. |

Example results use synthetic Git IDs. Display comparisons as “Matches HEAD”, “Different commit” or “HEAD unavailable”. Use the latter on HEAD lookup failure when the pin itself is verifiable. Commit equality alone says nothing about local edits.

~~~json
{"v":1,"operation":"inspect","access":"read_only","index":"ready","files":[{"id":"guide_md-07fdd026b11c494c","kind":"git","path":"docs/guide.md","pin":"0123456789abcdef0123456789abcdef01234567","head":"different","availability":"verified"}]}
~~~

~~~json
{"v":1,"operation":"inspect","access":"read_only","index":"none","files":[{"id":"notes","kind":"live","availability":"verified","workingCopy":"unknown"}]}
~~~

~~~json
{"v":1,"operation":"compare","commit":"0123456789abcdef0123456789abcdef01234567","files":[{"id":"guide_md-07fdd026b11c494c","path":"docs/guide.md","change":"removed"}],"skipped":{"excluded":1,"ignored":0,"nonregular":0,"unsupported":0}}
~~~

- Inspect values are `head=matches|different|unknown`, `availability=verified|unavailable` and `index=ready|none|invalid|unchecked`. Report invalid index or unavailable approved entry as a completed diagnostic with readiness withheld. Unsupported semantic validation is unchecked. A missing or unauthorized catalog is an error. Every live row includes `workingCopy=matches_head_bytes|differs_from_head_bytes|unknown`. Compute the first two values only when a Git row in the same separately authorized mixed selection maps unambiguously to the exact same canonical regular file. Compare the approved live bytes with a verified HEAD blob only when that approved pin equals HEAD. Otherwise leave the comparison unknown. Never open an ungranted working file. Never expose data from a changed grant.
- Compare values are `added|changed|removed|unchanged`. The example has zero candidates. Return only rows authorized under the old grant or the operator's explicitly selected new scope. Use deterministic selection order, then prior order for removals. Limit each side to the corresponding grant cap. Compare complete Git selections only. Do not translate a bad path into a removal.
- Bind the review value to a versioned, unambiguous encoding of the actual source and target locations, file identity and original bytes, companion identity or absence and requested action. Use the existing SHA-256 helper. The 64 lowercase hex digits detect drift. Never accept a review value as permission or log it. Recheck before moving. Refuse invalid catalog shape, non-local paths, path traversal, symlinks, junctions, multiple hard links, unexpected types, insecure storage or changed identity. Automated comparison, withdrawal and proposed reuse require an operator-designated catalog matching the existing publisher, with a canonical absolute repository, one checkout, one pin and lexical Git entries only. The automated workflow covers `local-reader` only because the public publisher has no principal selector. Refuse to translate a nondefault principal. Check shape and generated IDs locally even when Git is unavailable. An ill-formed file is never moved. Live, mixed, relative or unsupported forms receive manual stop-reader guidance. Inspection never grants a right to relocate. A catalog file has no embedded audience proof. Require explicit operator selection of the agent grant, never guess its audience from a principal label.

### Example withdrawal

For a disposable lab only, review the scope on screen. In automation use the same absolute paths on both invocations. The following PowerShell commands show two separate steps. Wait for independent operator approval between them. The review value is sensitive local metadata and must stay out of transcripts.

~~~powershell
$review = .\raggard.cmd sources --catalog "$old" --withdraw-to "$lab/Retired A" --json | ConvertFrom-Json
if ($LASTEXITCODE -ne 0 -or $review.operation -ne 'withdraw_preview') { throw 'Stop and review the selected grant' }
~~~

After approval of the exact paths and preview, run the following once.

~~~powershell
.\raggard.cmd sources --catalog "$old" --withdraw-to "$lab/Retired A" --confirm $review.review --json
~~~

~~~json
{"v":1,"operation":"withdraw","status":"withdrawn","reusable":true}
~~~

### Mutation and retry

Before withdrawal, verify ownership and effective private access to the existing parent, grant and any companion to be moved. Use read-only local permission checks including Windows ACLs where applicable. Never repair existing permissions automatically. Verify new directory and moved file protections before declaring success. If uncertain before moving, refuse. If uncertain afterwards, report partial withdrawal and direct the operator to reconcile privately. The active grant can still be retired with no reusable companion. Do not follow or move suspect siblings.

Reserve a fresh directory with exclusive creation and owner-only access using the existing private-directory guard. A competing operation on the same source must fail closed. Serialize cooperating withdrawals by exclusive creation of a per-catalog private reservation beside the grant before final recheck. Never age out, steal or follow a lock. Release only one's own reservation. If a crash leaves it, stop and verify ownership and absence of an active writer before manual operator cleanup. No automatic cleanup of an unknown file. Keep external writers out by requiring the private single-writer precondition.

Move the catalog to `NEW_SIBLING_DIR/<original basename>` before its validated `.keywords`. No copy fallback, recursive moves, deletion or overwrite. An eligible grant can be withdrawn even if a source blob is missing or its index is damaged. Never move an unrelated companion. Report explicitly when protected remnants need manual attention. Reuse only verified same-principal, same-checkout records via existing `catalog --reuse`. Never start readers on the retained copy. Revalidate before publishing an approved replacement to an unused path. Separate approval binds the existing full commit, literal rules, principal and output. An explicit old pin is historical. If HEAD moves during a current-revision workflow, re-preview before approving. Never silently follow a moving ref.

| Exit | Stable stderr example | Retry |
| --- | --- | --- |
| 0 | No stderr. Includes an inspected unhealthy grant, valid empty comparison, and successful withdrawal. | Inspect the status before proceeding. |
| 2 | `INVALID Check the selection and full commit.` | Correct arguments or unmatched scope. |
| 3 | `REFUSED Catalog unavailable.` | Stop. Verify local operator authority. Missing, inaccessible and unsafe inputs disclose no inventory. |
| 4 | `UNAVAILABLE Check Git and local inputs.` or `TIMEOUT Check state before retry.` | Reinspect and reduce scope. Never replay a write on timeout. |
| 5 | `WITHDRAWN_NO_REUSE Grant withdrawn. Check retained files and rebuild cleanly.` | Leave the old path absent. Use a new output. |
| 6 | `CONFLICT Review the current grant and destination again.` | Recheck the selected paths. Never blindly repeat. |

A verified unindexed retirement reports `reusable:false` with success. A damaged or stranded companion produces exit 5. If the active file moved but retention protection or identity cannot be verified, return exit 5 with `WITHDRAWN_UNVERIFIED Stop old readers. Reconcile the destination.` Never report a verified pair. After an uncertain response, inspect the original and expected private destination under operator control. Absence alone never proves a successful move. Missing original plus a verified expected pair means stop, no second move. Both present, both missing or wrong identity require operator reconciliation. A repeated command with a missing source returns the same generic refusal as any missing source. Prompt cancellation before confirmation follows existing back/quit conventions. After rename report withdrawal even on interruption where possible. On process death reconcile on restart. No automatic retry. The reservation covers cooperating withdrawals only. Require one operator with no concurrent publication to the active path. Check again for path reappearance before success. If a racing publisher is detected, stop readers and report conflict without touching the competing file. A later manual restoration of identical bytes can revive a reader. Stop every old reader and prohibit old-path reuse throughout the replacement workflow.

## Paired workspace review v1

Extend [workspace OpenAPI](../../../nexus/workspace-openapi.json) only under explicit approval. Keep the existing closed `SourceState` schema. The request `POST /workspace/progress` with `{}` retains that exact response. A source session may opt into a distinct closed request `{"review":1}` and response `{review:1,state:SourceState,searchable:number,changes:null|{rows:Change[],removed:number}}`. Specify the two shapes with `oneOf` and request/response correlation tests. Keep exact origin, Host, JSON, session cookie and CSRF checks. No client-supplied root, revision override, path or grant selection here.

~~~json
{"review":1,"state":{"revision":"","active":"","roots":[],"files":[],"skipped":{},"bytes":0,"queued":0,"indexed":0,"reused":0,"failed":0},"searchable":0,"changes":null}
~~~

For a pending review, `changes` can be `{"rows":["unchanged","changed","added"],"removed":1}` with three corresponding files. Use one classification per `state.files` row in the same response and order. Never send the removed names or content digests. `searchable` counts the actual active files after pruning. With no pending draft, return null changes and only current active files. Treat an empty pending selection separately from a published selection. After preview, disable confirmation until a successful review matches that preview's revision, ordered IDs, row count and current UI operation. On mismatch or failure clear the review and offer fresh preview. Accept callbacks only for the current operation. Confirm through the existing batch revision. The revision authorizes the exact proposed file snapshot. It cannot distinguish identical approvals at the protocol level. Keep a single operator and one in-flight change per session. No additional replay guarantee. Keep all counts nonnegative and within existing scan caps. Retry reads once per explicit user action. No polling loop.

Use `400` malformed, `403` denied/expired, `409` stale and `503` busy under the current route guards. Body `{"error":"Request refused."}`. No inventory on any error. On an unsupported paired surface show the applicable read-only UI. Never retry a refused action using a different authority.

## Interaction sketch

~~~text
Review files                                  Session only
Searchable now   1 file from the previous revision
Proposed         1 added, 1 changed, 1 unchanged, 1 removed
Skipped          2 unsupported files
1. Guide lab     Pinned commit          [Revision details]
2. Notes         Folder snapshot        [Review files]
Changed files left search during preview. Cancel keeps them out.
[Index 3 reviewed files]  [Cancel]      [Close session]
~~~

Before Refresh preview, show “Changed or missing files leave search immediately. Cancel keeps them out.” Announce the actual remaining count after cancellation. Keep ordinary search prominent. In the expanded list give each item a root, relative label, status and “Withdraw from this session” action with the file in its accessible name. Disclose technical IDs and full pin on demand. Show mode, model destination if already configured and the citation link only when valid. Explain that changing a Git pin requires a fresh operator connection. Browser-only imports need reselection. Prebuilt pairs keep search and citation only.

Use a labeled progress indicator and polite status region. Announce state transitions and totals without reading every row. Keep Stop and withdrawal reachable while pending. On removal move focus to the next surviving control or review heading. On empty show Preview, on stale/partial show Review again, on offline or timeout name the distinct failure and show Retry when safe. On denial or expiry clear data and return focus to the existing pairing code input. Explain how to start a fresh operator connection. Require new confirmation after interruption. Keep visible focus, keyboard order, readable contrast and text cues through zoom and narrow reflow. Never infer success from a late message.

## Query clients and budgets

Keep `POST /eval/v1/query` with its existing bearer, Python `nexus_eval.query("Finalmarker", scope="repository", port=port)` and initialized read-only MCP `context_query` with `{"query":"Finalmarker","scope":"repository"}`. No new discovery, listing, management verbs or write tools. Preserve [query semantics](../../specs/nexus-agent-eval/spec.md). A verified miss is `insufficient_evidence` with empty claims and evidence. Refusal never becomes a miss.

Retain Node-only CLI startup, 20 files and 16 KiB ordinary catalog, 128 files and 128 KiB indexed catalog, 16 MiB companion, 128,000 lexical offsets, 100,000 UTF-16 units per file and combined winners, 1,000 shortlisted hits and three excerpts. Use one monotonic budget per CLI operation, 15 s ordinary or 60 s indexed, including comparisons. Git commands get at most 3 s and 400,000 bytes. No budget reset per row. Retain 4 s query, 500 question units and 16 KiB stdio frames. The workspace keeps its 900 s session, two roots, existing scan limits, 128-file batches, 4 KiB requests, 8 s scan, 9 s worker and 10 s client limits. Keep existing stricter mode-specific guards. Never raise a cap to pass a test.
