# Mixed-file retrieval parity

## Running locally

Use a private terminal and the [existing agent catalog and local model setup](../../../../nexus/README.md). The operator separately approves the catalog's explicit file IDs, the workspace roots and any local embedding use. The two grants never share a session or authorization. For semantic requests set `RAGGARD_AGENT_SEMANTIC=1` on the HTTP or MCP server before launch. Start the browser workspace with `RAGGARD_RETRIEVAL=hybrid` for the matching comparison. The keyword method needs no model.

In the client terminal with its existing loopback `NEXUS_EVAL_TOKEN`, substitute approved IDs and the port of your HTTP server. For example, from the repository root in PowerShell

```powershell
'{"query":"automobile","source_ids":["code","plan"],"retrieval":"hybrid"}' |
  python -B nexus/nexus_eval.py query --port 8767
```

Send the same JSON to HTTP `POST /eval/v1/query` or the MCP `context_query` tool. With the Python client use `query("automobile", ["code", "plan"], retrieval="hybrid", port=8767)`. Select `lexical` for keywords or `vector` for meaning alone. Omit retrieval for existing exact or navigation requests.

## Verification, 20 December 2026

From `nexus` run `npm run parity -- --semantic` after installing the pinned packages, browser and embedding files. The [driver](../../../../nexus/tests/parity.mjs) creates disposable Git and folder fixtures. It checks original citations through Playwright in Chromium, invokes MCP over stdio and compares the complete structured results against loopback HTTP, Python and the JSON CLI. No hosted model or shared browser token is involved.

On a6b6563, the initial explicit lexical query failed with HTTP 422 instead of 200. The older implicit query still passed. The changed agent interfaces reuse the existing workspace search and UI. See [before and after browser captures](../2026-12-20-rg-p0-local/ranking.md) for the layout review.

With JavaScript commits 05057c7 and 80e7398 and Python commit 93df80b, the final run passed 65 agent request cases, including 14 new explicit retrieval cases with the Python CLI. The browser checks compare the two-source and Git-only positive results for each method. `npm run lint` passed.

| Method | Query | Git text and byte range | Folder text and byte range |
| --- | --- | --- | --- |
| lexical | orchid | Orchid shipped. [14, 29) | Orchid tested. [8, 22) |
| vector | automobile | Car. [14, 18) | Vehicle. [8, 16) |
| hybrid | automobile | Car. [14, 18) | Vehicle. [8, 16) |

Lexical Git commit `3a669835e770fdec4aaf087e55b9d64f29dfa88d`. Semantic Git commit `9a686f57d5f3a610675380c7db7975c913009780`. All cited excerpts appeared on line 2. The test checks hashes, source IDs and paths against the fixture mapping, Git commit, byte slices, claim-to-citation links, advertised MCP methods and requested route. The folder snapshot ID belongs to the browser. The agent's explicit catalog entry and content digest identify that same file. A 128-character unencodable query kept the vector route in vector mode and reported a lexical fallback with a warning in hybrid mode. A keyword control on `automobile` found no matches in the semantic inputs.

Each browser session withdrew the folder file and retained the Git citation. The operator separately narrowed the fixture catalog and restarted the agent servers. Agent clients could still query Git alone. The old ID pair failed with HTTP/Python 404 and CLI exit 3. A disabled vector request produced 422 and exit 2. A separate empty model directory produced 503 and exit 4. MCP returned tool errors without structured evidence. Successful CLI calls returned the HTTP JSON and exit 0. Error calls emitted no stdout.

This demonstrates local retrieval. It does not establish shared grant revocation, database integration, chat parity, or production acceptance.
