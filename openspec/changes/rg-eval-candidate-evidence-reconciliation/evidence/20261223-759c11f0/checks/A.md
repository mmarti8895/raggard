# A · Complete passage coverage

SECTION-INDEX/1.1–1.2, archived 1.1, FR-02 and RIH-04. Original scope: 999/1000/1001 passages, exact offsets and heading groups. Windows, section-index/v1. [Run inputs](../inputs.md).

`node --test nexus/tests/onboard.test.mjs nexus/tests/sections.test.mjs nexus/tests/cli-search.test.mjs` exited 0. [48/48](../results/AB.txt), zero skips. The onboarding assertion compared each of 3000 stored UTF-16 starts with its independently calculated position in repeated CRLF text. Heading tests checked 330, 333 and 2 passages with astral characters and text slices. The original failing result remains historical.

[Supplement](../results/A-extra.txt) ran via `node --input-type=module -`, exit 0. For each length, repeat a Unicode line with CRLF, end with Finalmarker and compare flattened sourceSections against all original lines and independently accumulated UTF-16 positions. Repeat with heading starts at lines 331 and 667. All six cases preserved the entire sequence. Maximum group length 333. An independent regression reviewer confirmed the group totals and the test assertions. See [final disposition and cleanup](../review.md).
