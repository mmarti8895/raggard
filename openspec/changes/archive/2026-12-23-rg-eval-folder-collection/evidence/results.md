# Local browser collection verification

Approved planning aggregate 0d00236db955f95f3639d5a05579fb276bf162a10549f73dbdc28b2c03b6c311. Ten raw files matched before edits. All 181 raw entries in the prerequisite manifest matched 153c4b0389265617f9ab915fc802d9444400122cbce3cb5349e5c8de6a42c917. Base f28be323a61b50005e941f2bcc07c5a419c79f6a includes uncommitted prerequisite edits. Keep those outside rollback.

Use [the matrix](../verification.md) for commands, linked requirements and exact fixtures. U1 and U2 are the two unit commands there with --experimental-test-coverage. Reproduce red with the original surface or minimal baseline described for each slice. Green runs use the same behavioral assertions. The lead owns all edits. Reviews are independent read-only native Codex checks. No gstack installation. Evaluation only.

### 1.1

Metadata baseline returned two bare README.md labels and missed label and size refusals. Three red cases. Fixed an accidental getter read in the test setup. U1 22 passed including five new cases. collection.mjs 100% lines, branches and functions. Security replayed five plus eight denied trees without reads. Strict change passed.

### 1.2

Metadata-only baseline missed revision, skip counts and read refusal. Three red. Engineering reproduced both hashes and caught a decoder fault marked binary. Added a fourth red case (missing rejection), now only invalid UTF-8 is binary and unexpected errors propagate. Node 24 lacks toHex so use portable hex. U1 27 passed, collection 100/100/100. Strict change passed.

### 1.3

Combined-only admission missed the disabled 1,001 passage rejection and scan accepted excess retained text. Both red cases passed after enforcing group and combined limits. U1 30 passed, collection 100/100/100. Engineering independently exercised 20 slots, 1,000 passages, storage and decoder fault. Strict change passed.

### 2.1

Folder choice absent (Chromium timeout), helper GET 404, no unsupported message. Added exact static entry, picker and scan preview. Follow-up reds covered blocked retry, a misleading 1,001-passage refusal and hidden consent on Escape. Fixed all. U1 30, U2 33, app and helper 100/100/100. Chromium offline selected fixture A with correct paths, 70 bytes, 14 remaining slots and no early save. Stock browser passed three sizes. UX independently ran axe, focus and rejection. Strict change passed.

### 2.2

Disabled confirmation and absent drift refusal failed first. Added atomic publication, bounded step waits, timeout, group toggle and palette controls. Engineering held WebCrypto over an identical retry and reproduced missing focus from Knowledge. Added a failing focus test, fixed fallback and post-capacity deadline. Combined U 68 passed with app and collection 100/100/100. B both passed including the three current layouts. Strict change passed.

### 2.3

Exclusive control missing in two red tests. Architecture reproduced old citations after deselection and a Studio prefix miss. Added red deselection test. Capture group identity with revision and exact path, clear views on deselection, reject source prefixes. Independent identical-content labels checked. U 73 passed, app and helper 100/100/100. B original byte slices [18,31) and [35,48) matched lines two and three, Spare hit and valid miss. Stock B passed three layouts. Strict change passed. Independent withdrawal is verified in 3.2.

### 3.1

Two red refresh-control failures. Chromium A to B showed one each added, changed, removed, unchanged, two indexed and one reused. Combined U 76 pass, 100/100/100 helper and app. Both B commands and strict change passed. Independent regression compared clean and incremental maps, six queries and last-child interruption, including disabled preference and a different root. Count wording refinement tracked under 3.3.

### 3.2

Three withdrawal cases red. Added confirmation and immediate invalidation. Security reproduced one late detached picker read, now zero after an added failing regression. Reviewer independently confirmed no restored retry entry, cross-tab transfer, storage or stale results on policy changes. U 81 pass, app and helper 100/100/100. Chromium withdrawal from open citation and refusal passed. Existing B three sizes passed. Strict change passed.

### 3.3

CW-08. A visible empty picker contradicted the reviewed files and forced a scroll at 390 px. Hid the unused selection controls until Choose again. Matched suspended counts. Keyboard replay exposed a second Enter action closing details. Prevented its default. First-time independent reviewer found chooser cancel emptied the dialog. Reproduced a bubbling cancel and fixed it. Retest with Chromium protocol cancellation at 1280 and 320 preserved name, consent and focus. Independent reviewer imported two schedule.txt files, found Moonbeam in South and verified withdrawal. U 83 pass, app and helper 100/100/100. B passed all three sizes. See [before](before-mobile.png), [after](review-390.png), [citation](mobile-citation.png) and [empty](empty.png). Axe and width checks covered both themes at normal and half viewports (200% reflow simulation). Keyboard, status, focus and recovery were checked at 1440, 820 and 390. No physical chooser, screen reader or device claim. Strict change passed.

### 4.1

The isolation harness first observed [] in place of before, during and after. The new [parity check](../../../../nexus/tests/parity.mjs) calls the [real Chromium flow](../../../../nexus/tests/collection-browser.mjs) and requires all three phases. Agent and paired browser grants remain separate in a synthetic repository. The static tab has no grant. CLI on both Windows launchers, POST /eval/v1/query, initialized MCP context_query and the Python SDK retained the two Git IDs, the Orchid hit and the Spare miss. A fabricated browser-folder ID was rejected. Agent management did not become available. Existing withdrawal, authorized recovery, section, navigation and mixed-source checks stayed in the same run. The earlier direct CLI probes also returned complete for RAGFlow and insufficient_evidence for the absent identifier.

Independent regression replay passed 17 helper and server cases and the browser workflow. A separate same-context tab had three starter guides while the original held four sources. Reload returned the original to three. Three page loads made 12 approved GETs each. The reviewer observed no unexpected transfer, logged disclosure, persistent storage, worker, cache, cookie or URL disclosure. No collection was visible in the second tab. The test listener closed and temporary fixtures were removed. These controls do not establish production tenant isolation.

## Reproduce the acceptance checks

Use [the exact U, B, P and G commands](../verification.md#run-verification-groups) from the repository root on Windows. Use a fresh temporary screenshot directory for live proof. The optional variable enables the larger boundary and interruption replay. Keep it unset during ordinary parity.

~~~powershell
$env:COLLECTION_SHOTS = (New-Item -Type Directory -Path (Join-Path ([IO.Path]::GetTempPath()) ([guid]::NewGuid().ToString()))).FullName
try {
  node nexus/tests/collection-browser.mjs
  if ($LASTEXITCODE) { throw 'Browser verification failed' }
  Get-ChildItem -LiteralPath $env:COLLECTION_SHOTS
} finally { Remove-Item Env:COLLECTION_SHOTS }
~~~

The demonstration command leaves captures in the printed directory for review. The fixture and browser are temporary. All measured inputs were synthetic. Fixture A and B in [the matrix](../verification.md#reproduce-the-synthetic-case) reproduce the expected three eligible, three skipped, 70 bytes and two repeated excerpts. A revision 73085735bae8f65d1ead297b98000b080501f70913a14264b6aecee4d12e5d5b. B revision e4b48f76a6d3ba078833fc0ca804c5d92b9f12fec36b55d17986c10283e6ecc8. See [desktop](review-1440.png), [tablet](review-820-dark.png), [mobile](review-390.png), [scoped search](search.png), [refresh](refresh.png), [held read](pending.png) and [denial](denied.png). A forced read failure was followed by a fresh successful review.

The first read instrumentation counted two reader lifetimes before loadend finished. Moving resolution to the next task after loadend reduced that count to one. A final reviewer independently reproduced peak one on both inputs. On Windows the lead and independent runs respectively observed A at 40/67 and 43/68 ms for scan/index. The 17-child selection filled 20 stored files, 100,000 UTF-16 units and 1,000 enabled passages. Its scan/index took 73/347 and 110/340 ms. Escape during a held read closed the dialog in 6 and 5 ms. These are end-to-end UI observations including automation and focus, not CPU or throughput estimates. Read counts were 5 and 17, 22 cumulative. The 2,048-entry and 8 MiB metadata ceilings were checked separately. For the ordinary import comparison the same Chromium used brief.md with the kestrel sentence in [the initial probe](../review.md). Serve the starting revision app.mjs for runs one and four via Playwright route, then current app for runs two and three. From setting the file through the inspectable saved row the observations were 47, 47, 47 and 46 ms. All four queries returned the exact sentence. Timing differences are inconclusive.

The extra zoom probe doubled device scale and halved CSS dimensions at all three target sizes. At 195 CSS pixels the composer overflowed by 55 pixels and the header by 7. At 410 pixels the decorative wave overflowed by 2. Wrapped controls and reduced small-screen header padding. Checked inner containers as well as document width. [Before](zoom-before.png) and [after](zoom-after.png) show the fix. Repeated axe and overflow checks for review, answer and citation passed in all nine combinations. The native directory input and Chromium chooser protocol were exercised. Physical OS chooser interaction, physical tablets, screen readers and other browser engines remain unverified.

## Integrated gates and custody

Windows used Node 24.14.0, Git 2.53.0.windows.1, npm 11.9.0, Python 3.10.11, Playwright 1.60.0, Chromium 148.0.7778.96, axe-core 4.10.3, Prettier 3.6.2 and cached OpenSpec 2.4.1 with telemetry disabled. No production model, provider or runtime dependency. The direct Windows starter probes used .\raggard.cmd. The [matrix](../verification.md#run-verification-groups) defines the full command arguments.

| Group | Result |
| --- | --- |
| U | 33 collection, engine and policy tests. 53 DOM, server, Explore and Studio tests. No skips. |
| B | Collection suite passed. Existing npm browser script passed desktop, tablet and mobile. Independent first-use and technical replay passed. |
| P | 93 sources, connected and workspace tests. 42 CLI search, HTTP and MCP tests. Both sources-browser and bridge-browser exited 0. SDK unittest discovery passed 20. Windows default parity passed 75 cases, including nine new comparisons in three phases. |
| G | npm test passed 426 and skipped zero. 100.00% lines, branches and functions globally and on app.mjs and collection.mjs. npm lint passed. No standalone typecheck or build script. scripts.test_tracks and scripts.test_sandbox passed 16. The unmodified planning self-test on 24 HEAD-matched LF inputs passed nine negative controls, 178 requirements and 67 tasks. No sandbox launched. |
| Governance | Strict change validation and strict tree validation passed 30 of 30. git diff --check passed with line-ending notices. No production gates changed. |

On Ubuntu 24.04 under existing WSL the default Git 2.43.0 rejected --no-lazy-fetch and Node was absent. Separate consent covered only [these two pinned archives and binaries](../../rg-eval-catalog-lifecycle/evidence/results.md#local-evidence). The first WSL invocation expanded a shell variable before Bash. The two downloads landed as root-owned mode 600 files in the Linux root and extraction failed. Verified single links, ownership, modes and both approved hashes, then moved those exact files to the empty test directory with no overwrite. Used direct wsl.exe --exec bash, verified the hashes again and checked both executable digests before execution. Package extraction reset the staging directory mode to 755. Restored 700 for the test directory. In future extract into a child directory beneath a private parent. No system installation. The exit trap removed staging. Independently verified both root files and staging absent, Node absent from the ordinary PATH and Git unchanged.

Native Linux used Node 24.14.0, Git 2.56.1 and Python 3.12.3. From nexus run `node --test tests/collection.test.mjs tests/engine.test.mjs tests/policy.test.mjs` (33 passed), `PYTHON=python3 node tests/parity.mjs --evidence-agents` (63 cases) and `node --test tests/index.test.mjs tests/cli-search.test.mjs tests/onboard.test.mjs tests/query.test.mjs tests/withdraw.test.mjs` (101 passed). No Linux browser claim. Linux ran before final Windows-only DOM and CSS refinements and import formatting. No additional Linux downloads are authorized.

Source edits in this candidate cover the two READMEs, nexus/app.mjs, app.css, collection.mjs, server.mjs and tests/collection.test.mjs, collection-browser.mjs, dom.test.mjs, engine.test.mjs, server.test.mjs and parity.mjs. No public request or response changes. The GET allowlist grew by one browser module. Existing CLI, HTTP, Python and MCP contract files remain unchanged. Preserve historical evidence as a record of the previous state. Nine of 181 baseline paths received authorized edits and the other 172 retained their exact hashes.

The candidate includes all listed lifecycle files at current bytes, the original lifecycle manifest, new Nexus files, related main specifications and this change with its proof except the candidate manifest itself. Recheck each UTF-8 sorted repository-relative path against its SHA-256, two spaces and LF. Compute the candidate digest over the raw inputs.sha256 file. Elsewhere retain the reviewed [planning algorithm](../review.md#review-and-authorization) and normalize only task marks in memory. No archive or release approval. The next proposal is a separately reviewed read-only PostgreSQL source.
