# E · Refresh and interruption

SECTION-INDEX/2.3, archived 2.3, RIH-04/05. Original scope: Cancellation, deterministic retry, edited/deleted/excluded refresh. Windows, section-index/v1. [Run inputs](../inputs.md).

`node --test nexus/tests/index.test.mjs nexus/tests/onboard.test.mjs` exited 0. [40/40](../results/E.txt), zero skips. An edited, deleted and excluded selection yielded one build, one reuse and two removals. Fresh approval with private compatible bytes matched a clean companion. The old reader remained denied with 404. The new hit was line 1001. Tests reject reuse across principals and checkouts and exercise ordinary catalogs.

Independent review identified missing prior-byte comparisons. [Supplement](../results/E-extra.txt), `node --input-type=module -`, exit 0. Retain a prior synthetic pair and publish a separate clean reference for the changed file. Interrupt a reuse build at checkpoint two using AbortController. In a separate run advance the injected clock by 61000 ms on the real local blob read. Each attempt refused and left neither output. Compare both prior files before and after each interruption and retry. Both stayed byte-identical. Both retried files matched the clean pair, including a verified line 1001 hit. Independent engineering review confirmed the observations. See [final disposition and cleanup](../review.md).
