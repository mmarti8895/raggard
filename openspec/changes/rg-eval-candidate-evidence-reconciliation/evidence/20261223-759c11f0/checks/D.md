# D · Safe refusal

SECTION-INDEX/2.1–2.2, archived 2.2, FR-04/08. Original scope: Missing vs denied, damaged index, mid-read revocation and deadlines. Windows, section-index/v1. [Run inputs](../inputs.md).

`node --test nexus/tests/query.test.mjs nexus/tests/index.test.mjs nexus/tests/http.test.mjs nexus/tests/mcp.test.mjs` exited 0. [55/55](../results/D.txt), zero skips. Valid misses gave insufficient_evidence with empty answer, claims and evidence. Tests required invalid shapes to fail with 422. Absent or corrupted snapshots, changed grants during reads and injected 4100 ms expiry refused with 404. Explicit-ID behavior stayed independent.

An independent security reviewer requested two stronger observations. The [supplement](../results/D-extra.txt) ran via `node --input-type=module -`, exit 0. Stage src/other.md with Unrelated. and commit Orchid. using the synthetic builder. Verify a hit and valid miss first. Absent keywords with missing scope, invalid all scope or mixed source IDs each returned 422. Move only the nonwinning loose blob into private holding. Existing and fresh readers refused both the hit and the miss with 404. Restore the blob in a finally block and require the hit again. The security recheck confirmed the fixture object ID and results. See [final disposition and cleanup](../review.md).
