# RG-DEV-LOCAL 1.4 · Mixed-source keyword parity, 20 December 2026

From `nexus`, run `npm run parity` with the locked packages, Chromium, Git, Node 24 and Python installed. The [parity driver](../../../../nexus/tests/parity.mjs) builds a disposable checkout and notes folder with one file each. Chromium pairs with the loopback workspace, previews and indexes the two roots, searches for `orchid` and opens each original citation. An independent agent catalog grants the same two files to a synthetic reader. The workspace never receives the agent token.

The mixed query returned two lines in the same order. Both files use CRLF with non-ASCII characters before the hit. The driver checked source SHA-256, UTF-8 byte slices, lines, displayed citation fields and agent claim links.

| Catalog ID | Source | Line | Bytes, end excluded | Evidence |
| --- | --- | --- | --- | --- |
| code | Git `src/sample file.js` at `3a669835e770fdec4aaf087e55b9d64f29dfa88d` | 2 | 14–29 | Orchid shipped. |
| plan | Folder `notes/plan.md` | 2 | 8–22 | Orchid tested. |

After **Withdraw** in the browser and independently removing `plan` from the test catalog, each route returned just the Git excerpt for the remaining grant. The old pair was refused by HTTP and Python with 404, by MCP with a tool error, and by the direct catalog query with status 404. The agent services reopened the narrowed catalog. This test does not establish shared revocation across running processes.

The browser identifies a folder revision and path. The agent identifies the explicit file by source ID and digest. The test links them using the known fixture mapping and matching bytes. It invokes the existing `openCatalog().query()` via Node's command line. There is no dedicated query CLI in this test. Mixed-source vector search, chat, shared identity and database integration remain outside this result.

`npm run lint` and `npm run parity` passed. The latter exercised 43 existing agent cases and three mixed-source cases, with the Chromium citation checks above. No product code or API changed.
