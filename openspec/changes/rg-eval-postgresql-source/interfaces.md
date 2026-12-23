# Connect and inspect a source

These are proposed additions. Existing commands and responses retain their contracts. The test harness visibly says “Synthetic records. No database connected.” Only an independently approved live profile can report a real PostgreSQL connection.

## Start with the operator

Proposed private-terminal examples use a reviewed alias. The launcher path can contain spaces. Neither command accepts a password, path to a credential, host, port, connection string, SQL or a file grant.

~~~powershell
& 'C:\Evaluation Tools\raggard\raggard.cmd' workspace --postgres-profile lab-export
& 'C:\Evaluation Tools\raggard\raggard.ps1' workspace --help
~~~

~~~sh
'/opt/Evaluation Tools/raggard/raggard' workspace --postgres-profile lab-export
~~~

Use the existing argument parser and help. Accept one profile ID matching `^[a-z][a-z0-9-]{0,31}$` with exact approved lookup. Reject combinations with folder, repo, retrieval or model flags. Require interactive confirmation of the safe profile label, purpose, read-only scope and expiry before pairing. Startup does no source read. Preserve existing launcher behavior for other commands. Help, decline and orderly close exit 0. Invalid arguments, redirected input or unsupported workspace `--json` exit 2. Unavailable or unapproved profile exits 4 before pairing with one generic diagnostic. No sensitive echo. Keep existing JSON commands unchanged.

1. Pair once. Choose **Add PostgreSQL source**, enter **Lab notes**, review the fixed destination label and select **Test PostgreSQL connection**. Keep model controls absent. Show last checked time and “Search locally · No model · Browser session only”.
2. Choose **Reporting** → **Orders (via approved view)** → **Public notes**. A view without a table label can be selected directly. Show identity processing as required, with hidden keys explained. Select **Note**. Offer only combinations with an approved statement. Changing the selection discards the review.
3. Select **Preview records** after reading the scope and sample disclosure. Show observed time, permitted totals, sample limit, exclusions by safe category and each field under its label. Distinguish “No permitted views” from “No visible rows”. Offer **Approve and index for this session** only for a complete current review. No implied approval from a connection test.
4. Ask “Which note mentions Orchid?” in Search. Open **Inspect Note for Record B**. Verify the quoted field, row alias, view, source, version and check time. Show scope and freshness before technical details. Use a separate **Count visible records** action when allowed. Never offer generated answers.
5. Choose **Check for changes**. Review added, changed, missing from view and unchanged totals when permitted. Confirm the exact replacement. Cancel during processing to discard it. Retry only after confirmed cleanup. Recheck old citations after refresh.
6. Use **Withdraw access** even while another request is pending. Confirm the source name and effect on local evidence. Clear local content on confirmation. Show “Access withdrawn” only after acknowledgment, otherwise “Withdrawal unconfirmed” and **Check status**. Explain that external rows remain untouched. Close the workspace.

Use existing workspace HTML, CSS and modules. No second dashboard. Use labeled fieldsets, a logical heading sequence, native controls and a captioned table with a stacked narrow-screen equivalent. Announce phases and verified counts through a polite live region. Use an alert for blocked actions. Keep focus on the current step, focus the first invalid field on validation and return focus to the initiating control after closing details. Put cancel and withdraw outside disabled results. Neither may wait behind the normal busy guard. Show progress by named phase when totals are unknown. Use text plus icons, visible focus and copyable safe errors. Clear content from DOM, hidden details, announcements and memory on invalidation, tab restore or expiry. No browser storage, URL payloads, clipboard automation or background sync.

## Pair and issue one bounded operation

Extend [paired OpenAPI](../../../nexus/workspace-openapi.json) only with explicit permission. Keep POST /workspace/session and its existing code, cookie and CSRF exchange. Add an optional `postgres` object only on the new branch with `version: 1` and a safe profile label. Omit sources and generator there. Existing sessions return exactly their current fields. Never infer a capability from the UI.

Propose one exact POST `/workspace/postgres/v1` with a closed discriminated JSON object. No query string or other verbs. Require loopback, exact Host and Origin, same-origin browser checks, Secure HttpOnly SameSite=Strict workspace cookie, single CSRF header, current 900-second maximum paired lifetime, JSON with no content encoding, strict UTF-8 and 4096 request bytes maximum. Reject duplicate decoded keys including escapes, arrays at the root, unknown fields, duplicate field IDs, stale handles and wrong types before dispatch. Preserve existing bridge rejection responses before authentication. No CORS, caching or streaming of provisional evidence.

The following examples form one synthetic exchange. Each line of the table gives the exact additional request members after `op` and the success fields after `status: ok`. Use server-issued opaque handles scoped to this session and generation. Sample symbols in this guide abbreviate unpredictable handles. Use fixed labels from the reviewed profile. For new drafts accept trimmed 1–64 Unicode scalar display names without control or direction override characters. Treat every label and cell as literal text. Enforce protocol and byte ceilings after encoding.

| op | Request members | Success members |
|---|---|---|
| test | none | checkedAt, availability=available |
| discover | none | choices of approved schema, optional table label, view, column IDs, labels and allowed projections, permitted actions and public limits. Empty choices is valid. |
| preview | name, view, columns | source, review, observedAt, sample, next, actions, limits, exclusions by approved category and optional permitted total |
| page | review, page | sample, next (null at end). No client offsets. |
| approve | review | source, snapshot, observedAt, state=active, actions |
| search | source, snapshot, query | hits with excerpt, record alias, authorized field label and citation handle |
| cite | source, snapshot, citation | record, view, field, excerpt, range, snapshot, observedAt |
| count | source, snapshot | value, operation, snapshot, observedAt, proof handle for the bound calculation details |
| refresh | source, snapshot | review, observedAt, change counts when permitted. Confirm through approve. |
| status | none | state, phase, cleanup, checkedAt or null. Never samples, keys or evidence. |
| cancel | operationId | state=cancelled, cleanup=confirmed after completion |
| withdraw | none | state=withdrawn, cleanup=confirmed after retirement |

Include an additional client-generated random 128-bit lowercase hex `operationId` for every ordinary operation from test through refresh. Register it before work. Reject reuse, cancel only the matching session operation and remember early cancellation until expiry. Bound the registry, refuse further work on exhaustion and reserve control capacity. Disable conflicting edits before response. An authenticated withdrawal consumes the data capability and preserves only status, idempotent withdrawal and close. Withdrawal targets the single paired session even before a source ID exists or after a generation change. Keep a content-free terminal status while pairing remains valid. On a lost publication response withdraw and close the session before a fresh review. Never redisplay from status. Treat actions and limits as display hints and authorize again on every operation. Status is session-local and content-free. Repeated withdrawal may confirm the same tombstone. No automatic retries. A count proof is the opaque reference to the retained calculation binding. Present operation, scope, result and snapshot together without releasing input hashes.

~~~json
{"op":"preview","operationId":"00000000000000000000000000000001","name":"Lab notes","view":"notes","columns":["note"]}
~~~
~~~json
{"status":"ok","source":"s1","review":"r1","observedAt":"2026-12-22T12:00:00Z","sample":[{"record":"Record A","note":"Cedar"},{"record":"Record B","note":"Café. Orchid."}],"next":"p2","actions":["approve","page"],"limits":{"pageRows":2,"rows":4},"exclusions":[],"total":3}
~~~
~~~json
{"op":"approve","operationId":"00000000000000000000000000000002","review":"r1"}
~~~
~~~json
{"status":"ok","source":"s1","snapshot":"v1","observedAt":"2026-12-22T12:00:01Z","state":"active","actions":["search","count","refresh","withdraw"]}
~~~
~~~json
{"op":"search","operationId":"00000000000000000000000000000003","source":"s1","snapshot":"v1","query":"Orchid"}
~~~
~~~json
{"status":"ok","hits":[{"record":"Record B","field":"Note","excerpt":"Orchid.","citation":"c1"}]}
~~~
~~~json
{"op":"cite","operationId":"00000000000000000000000000000004","source":"s1","snapshot":"v1","citation":"c1"}
~~~
~~~json
{"status":"ok","record":"Record B","view":"Public notes","field":"Note","excerpt":"Orchid.","range":[7,14],"snapshot":"v1","observedAt":"2026-12-22T12:00:02Z"}
~~~
~~~json
{"status":"insufficient_evidence","hits":[]}
~~~
~~~json
{"status":"error","code":"STALE","retryable":false}
~~~

The citation range uses zero-based UTF-8 bytes with an exclusive end. Return 200 for successful operations and valid empty search. For authenticated operation errors return only the error envelope. Use 400 INVALID (correct input), 403 DENIED (including unknown or foreign capabilities), 409 STALE (review again), 409 BUSY (wait), 409 CANCELLED (start fresh), 413 LIMIT (narrow the selection), 503 UNAVAILABLE (check availability), 503 CLEANUP_UNCONFIRMED or WITHDRAWAL_UNCONFIRMED (check status), 504 TIMEOUT (check cleanup). Only BUSY, CANCELLED, UNAVAILABLE and TIMEOUT may indicate manual retry after safe cleanup. Never reveal object existence, raw errors or partial content. Withdraw and cancel take priority over BUSY. Expiry clears local data regardless of response.

## Leave independent surfaces intact

Use existing `query` and `sources` CLI behavior for independently granted files only. Agent HTTP POST `/eval/v1/query` and MCP `context_query` keep their existing query shape. Python callers use the existing client's `query("Orchid", ["guide"])` with its own catalog. Example independent payload follows.

~~~json
{"query":"Orchid","retrieval":"lexical","source_ids":["guide"]}
~~~

No PostgreSQL source publication to agents, new MCP tool, public REST operation, SDK method or unattended approval. Automation may run the synthetic checks under explicit test authority. Refuse invented source IDs and verify independent grants before, during and after browser use. No browser credentials on stdio. No new ambient authentication.
