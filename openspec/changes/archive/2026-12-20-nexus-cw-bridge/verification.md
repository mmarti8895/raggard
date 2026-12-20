# Connected workspace verification

RG-EVAL-CW-BRIDGE covers local CW-04, CW-06 and CW-08. On 2026-12-19 the owner approved an isolated loopback API with expiring sessions, exact Host and Origin, and read-only access to one operator-approved Git catalog. [Privacy evidence](../2026-12-19-nexus-cw-privacy/verification.md) is verified. Production acceptance stays separate.

## Baseline

At 749a11c, point the new connected test helper at the original static createServer with a dummy pairing code. Running `node --test nexus/tests/connected.test.mjs nexus/tests/server.test.mjs nexus/tests/http.test.mjs` passed all six existing isolation checks. The three new scenarios failed as expected. Pairing and the close/withdrawal setup got 404 instead of 200. Unpaired search got 404 instead of 403. Develop fecd167 also lacks this flow, so there is no comparable connected baseline latency.

## Implementation and review

The original red tests are in d4210a0. The client tests first lacked workspace.html. At 3272c62 the three scenarios and client checks passed. The launcher validates one Git snapshot, rejects sources requiring masking and retains only the grant fingerprint for worker comparison alongside the server's original grant check. Invalid requests never run retrieval. Citation IDs refer only to the latest query. A worker rereads the pinned evidence and the server checks permission again before release.

Independent engineering review flagged redirected pairing output, unreadable assets and cancellation freeing a worker slot too early. The launcher now requires an interactive terminal, the server preloads its three public assets, and lookup waits for worker exit. Tests cover redirected output, nonlocal paths, concurrent and stopped work, synthetic private text, cross-origin requests, session expiry, access withdrawal and retry. Secure HttpOnly cookies worked on Chromium IPv4 loopback. Windows denied this runner's interactive terminal creation (OS error 5). The TTY output test used a simulated terminal. The README preview, fresh indexed catalog and real server factory also started successfully on the current checkout without printing any code.

## Live review and timing

Run `node tests/bridge-browser.mjs` from nexus after the [documented setup](../../../../nexus/README.md#verify). The probe uses Playwright Chromium 148.0.7778.96 over IPv4 loopback on Windows and ARCHITECTURE.md at cdd3c1a17984dd1655328ba09eb8929b6a2db2c1. All requests stayed on that origin. No model was involved.

[Before](evidence/ed93dea-phone-before.png), checking a citation repeated the same excerpt and left a redundant button visible. A Playwright assertion saw two visible excerpts instead of one. The new style hides the summary while the citation is expanded. Independent review confirmed the corrected display and checked the source bytes and digest against Git. The final probe at e8b848a added actual Tab navigation and a separate successful pointer flow. The captures at 3272c62 show the same UI. All three widths passed both flows.

| Capture | Verified assertion |
| --- | --- |
| [Desktop 1440×900](evidence/3272c62-desktop-checked.png), [tablet 820×1024](evidence/3272c62-tablet-checked.png), [phone 390×844](evidence/3272c62-phone-checked.png) | Searching for authoritative and checking the first match reproduced line 23, bytes [2660, 2718) and the full file SHA-256. One visible excerpt. |
| [Pairing](evidence/3272c62-phone-pair.png), [focus](evidence/3272c62-desktop-retry.png) | Labeled inputs and status, visible keyboard focus at the checked citation and focus restored on dismissal. No horizontal overflow or tested axe violations across 21 states. |
| [Empty](evidence/3272c62-tablet-empty.png), [error](evidence/3272c62-phone-error.png), [stopped](evidence/3272c62-desktop-stopped.png), [retry](evidence/3272c62-phone-retry.png) | Missing term, invalid quoted query, controlled in-flight cancellation and successful real retry. A synchronization barrier holds the interrupted request until browser abort. |
| [Withdrawn](evidence/3272c62-desktop-denied.png), [expired](evidence/3272c62-tablet-denied.png), [closed](evidence/3272c62-phone-closed.png) | Changed the actual grant after worker completion before delivery, advanced the injected server clock to expiry, or closed explicitly. All three removed results. |

Five desktop runs from Enter to checked citation took 535, 624, 402, 420 and 515 ms. Median 515 ms, worst 624 ms, zero failures. Tablet and phone single checks took 414 and 416 ms. This is a one-file observation. No speedup claim. Other browsers, physical devices, assistive technology and an uncoached first-time user remain unverified. The complete onboarding and chat journey belongs to L10.

## Regression results

- `npm --prefix nexus test` passed 144/144, no skips, 100% lines, branches and functions. The focused 17 tests also passed. Node 24.14.0 runs native modules directly. There is no separate build or type compiler.
- `npm --prefix nexus run browser` passed desktop, tablet and mobile on the independent static launcher after the connected instance stopped. Agent HTTP still rejects browser origins.
- `npm --prefix nexus run parity` passed 25 + 4 + 14 cases across HTTP, MCP and Python.
- `npm --prefix nexus run lint` and `openspec validate nexus-cw-bridge --strict` passed. [OpenAPI](../../../../nexus/workspace-openapi.json) describes the four POST routes. [Run and stop](../../../../README.md#search-a-git-snapshot-in-the-browser) from a private terminal.
