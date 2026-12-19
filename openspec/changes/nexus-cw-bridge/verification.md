# Connected workspace verification

RG-EVAL-CW-BRIDGE covers local CW-04, CW-06 and CW-08. On 2026-12-19 the owner approved an isolated loopback API with expiring sessions, exact Host and Origin, and read-only access to one operator-approved Git catalog. [Privacy evidence](../archive/2026-12-19-nexus-cw-privacy/verification.md) is verified. Production acceptance stays separate.

## Baseline

At 749a11c, point the new connected test helper at the original static createServer with a dummy pairing code. Running `node --test nexus/tests/connected.test.mjs nexus/tests/server.test.mjs nexus/tests/http.test.mjs` passed all six existing isolation checks. The three new scenarios failed as expected. Pairing and the close/withdrawal setup got 404 instead of 200. Unpaired search got 404 instead of 403. Develop fecd167 also lacks this flow, so there is no comparable connected baseline latency.
