# Local retrieval and live review, 20 December 2026

## RG-DEV-LOCAL 1.1

[Operator instructions](../../../../nexus/README.md#choose-how-the-workspace-searches) cover the default keyword method, vector-only mode, hybrid ranking and recovery. The process fixes one method for chat previews, preflight checks, post-generation checks, file search and citation checks. Browser requests cannot change it. No new endpoint, automatic model download, permanent vector store or agent permission is needed.

The approved batch generates normalized vectors relative to each section. The 16 MiB serialized index cap includes the vectors. They expire with the session. Distinct section IDs avoid collisions when different files contain matches at the same offset. The original file digest, folder stamp, visible source check and byte offsets still govern delivery. Vector-only search supplies no lexical candidates. Hybrid retains keyword hits for an unencodable query. Missing model files at startup, incompatible vectors and changed sources fail closed.

The initial three tests failed as expected. They exposed keyword results in vector mode, an accepted unsupported startup mode and acceptance of a prebuilt catalog for semantic workspace search. Review also found that a query with no usable embedding dropped a valid hybrid keyword match. The regression reproduced it before correction. We removed a misleading model reference from the general recovery message.

From `nexus` on Windows, Node 24.14.0 and npm 11.9.0

- `npm ci --offline --ignore-scripts` installed locked packages.
- `npm test` passed 242/242 with 100% lines, branches and functions in the configured Node suite.
- `npm run lint` passed. The workspace OpenAPI document parsed as JSON. This JavaScript package has no separate type-check or build script.

## RG-DEV-LOCAL 1.2

The baseline used `node tests/journey-browser.mjs --before` at c65cba4. To reproduce the final runs, use the [isolated model setup](../../../../nexus/README.md#offline-generator-check) and [Potion pins](../../../../docs/adr/0012-nexus-local-embeddings.md). In a fresh PowerShell at `nexus` set `RAGGARD_TEST_RUNTIME` to the verified Linux runtime directory. The test uses private disposable Git and folder data. It checks Qwen's digest, runs with only loopback in a private WSL network namespace and stops the server.

```powershell
foreach ($mode in 'hybrid','vector','lexical') {
    if ($mode -eq 'lexical') { Remove-Item Env:RAGGARD_RETRIEVAL }
    else { $env:RAGGARD_RETRIEVAL = $mode }
    node tests/journey-browser.mjs --quick
    if ($LASTEXITCODE) { throw "Journey failed for $mode" }
}
```

Save captures from `nexus/screenshots/journey` between runs. Quick mode skips the additional desktop repetitions.

| Chromium 148.0.7778.96 | Original preview | Hybrid refresh | Hybrid answer and checked citation |
| --- | --- | --- | --- |
| Desktop 1440×900 | [Before](evidence/desktop-before.png) | [Refresh](evidence/desktop-refresh.png) | [Answer](evidence/desktop-checked.png) |
| Tablet 820×1024 | [Before](evidence/tablet-before.png) | [Refresh](evidence/tablet-refresh.png) | [Answer](evidence/tablet-checked.png) |
| Phone 390×844 | [Before](evidence/phone-before.png) | [Refresh](evidence/phone-refresh.png) | [Answer](evidence/phone-checked.png) |

Both hybrid and [vector search](evidence/vector.png) matched `automobile` to `Vehicle.`, refused a citation after an edit, reused 155/156 files and then cited `Car.` from the revised file. Four files were excluded. The [default search](evidence/lexical.png) showed embeddings off and no synonym match.

All nine journeys passed. Each checked a two-source answer and both original citations, disclosed bounded history, verified follow-up, exercised empty results, Stop, offline recovery and Retry, then withdrew the folder file. A previously working chat citation returned HTTP 409 after withdrawal. Subsequent Git-only previews omitted the withdrawn text. Tests verified no off-origin browser requests, no private fixture values, visible keyboard focus, no horizontal overflow and no violations in the configured axe checks. The screenshots show mode disclosure and a focused citation action with original line, version, byte range and digest. These checks do not constitute a manual screen reader audit.

Qwen returned both quotes verbatim. The displayed totals matched observed server usage. Default and hybrid turns consumed 79 + 19 tokens at first and 109 + 19 on follow-up. Vector mode used 80 + 19 and 110 + 19. Its first question used different wording because the default query scored only 0.427 against the folder quote, below the 0.50 cosine floor. No comparative quality ranking was performed.

Scope ends at session retrieval. The agent catalog interfaces remain separate. This evidence cannot establish database integration, cross-transport parity, qualification or release acceptance.
