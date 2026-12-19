# RG-EVAL-CW-PACKING verification

Local evaluation only, 19 December 2026. CW-02 and CW-08 component evidence. The owner authorized the local roadmap. RG-GATE-ARCH has [recorded approval](../../../../docs/phase0/execution/architecture-approval.json). No dependency, endpoint, credential, UI or production gate changed.

## 1.1 Baseline

The initial checkout 0a6b2b6 passed all eight existing query tests. Running the three new scenarios against the existing engine failed three times with `packing.packEvidence is not a function`. The new pure module supplies this behavior. The inputs are trusted, current, policy-approved query excerpts. Pass only allowed spans with masked text already applied. Never use a raw copy as the fallback. Omit excluded spans. Policy and final authorization remain caller responsibilities.

## 1.2 Compact evidence

At bbc73b6, each output entry references a dictionary keyed by source ID, digest and optional Git location with full revision. File digests serve as content versions. Original UTF-8 ranges stay attached to each excerpt, including overlapping citations. Duplicate citation IDs fail. The projection deliberately leaves unrelated metadata behind. Explicit `prose` and `json` formats permit compacting. Other formats stay verbatim. JSON syntax validation never supplies the output values. Each numeral and quoted string comes directly from the approved text. The same supplied counter measures both full serialized candidates. A missing counter yields null token values.

Run from `nexus` with Node 24.14.0.

```sh
node --test --experimental-test-coverage --test-coverage-include=packing.mjs --test-coverage-lines=100 --test-coverage-functions=100 --test-coverage-branches=100 tests/packing.test.mjs tests/query.test.mjs
```

All 13 tests passed. Packing coverage reached 100% of lines, functions and branches. Checks include CRLF and LF, Unicode, quoted spacing, duplicate JSON keys, high precision numbers, invalid JSON, masked text, bounds and an unfavorable token comparison. Deterministic fixture counters prove the selection rule only.

## 1.3 Local browser and engine

The [trace](evidence/trace.json) records the synthetic source, request, actual query evidence, packed projection and raw timings. To repeat, save the decoded source as UTF-8 with the recorded CRLF in guide.txt beside a temporary grant file containing `{"principal":"reviewer","sources":{"guide":"guide.txt"}}`. Call `openCatalog(grantPath).query(trace.request)` from nexus/agents/query.mjs. Supply each evidence row with `format: "prose"` to `packEvidence` from nexus/packing.mjs. Compare the original digest and each half-open byte range with the source. Open the same file in Add source and search for kestrel.

The original agent excerpts occupied bytes [14,43) and [45,75). Each browser citation showed the exact original excerpt. The outgoing text collapsed two redundant spaces per excerpt while keeping those byte ranges. A single dictionary entry covered both citations. Serialized size was 341 UTF-8 bytes. No tokenizer or generator ran. The offline browser displays original extracts and does not dispatch packed prompts.

Actual static assets ran on ephemeral loopback ports using Playwright and Chromium 148.0.7778.96. No response interception or external requests occurred. At each size the probe compared both inspector texts to the query evidence, checked overflow and ran axe on the first inspector. No violations appeared under WCAG 2 A/AA, 2.1 A/AA and 2.2 AA rules. Screenshots showed visible focus and readable text with no clipped controls. No presentation edits were needed.

| Capture | Observation |
|---|---|
| [develop fecd167](evidence/fecd167-1440x900-regression.png) | Both matches agree with head. |
| [Desktop](evidence/bbc73b6-1440x900-desktop.png), [tablet](evidence/bbc73b6-820x1024-tablet.png), [phone](evidence/bbc73b6-390x844-phone.png) | Opened the first citation by keyboard. |
| [Focus](evidence/bbc73b6-1440x900-focus.png), [labels](evidence/bbc73b6-1440x900-labels.png) | Focus reached the citation and the second inspector identified its source. |
| [Empty](evidence/bbc73b6-1440x900-empty.png), [interruption](evidence/bbc73b6-1440x900-stopped.png) | No source produced guidance. Escape dismissed the import without adding anything. |
| [Excluded](evidence/bbc73b6-1440x900-denied.png), [retry](evidence/bbc73b6-1440x900-retry.png) | An unchecked source supplied no answer. Rechecking restored both matches. This checks selection only. |

On the same Windows host, the probe warmed both file catalogs and alternated five develop and head queries on the same 75-byte source. It timed packing separately after each pair. All outputs matched across trials. Query median and worst case in milliseconds were 1.683 and 1.863 on develop, 1.853 and 2.115 on head. The two query implementations were unchanged. The small file and local filesystem timing cannot establish a performance trend. Packing was absent from develop. Its median and worst case on head were 0.058 and 0.097 ms. No failures occurred. This measures only the two-excerpt fixture.

From the root, `npm --prefix nexus run browser` passed desktop, tablet and mobile. `npm --prefix nexus run lint` and `openspec validate nexus-cw-packing --strict` passed. An initial OpenSpec invocation inside nexus could not resolve the change, so validation ran again from the repository root. There is no build or type compiler for this JavaScript module.
`npm --prefix nexus test` passed all 99 tests at bbc73b6 with 100% reported line, function and branch coverage. Repeat after integration.

## 1.4 Integrated verification

At f7e1260, npm --prefix nexus test passed 119 tests with 100% lines, functions and branches. The lint and browser scripts passed all checked files and three viewports. Strict OpenSpec validation passed all 20 changes. There is no separate build or type compiler for these native JavaScript modules. The integrated adapter checks at 610680f passed 58 HTTP, MCP and Python parity cases with --workspace --semantic, plus 18 Python tests at 100% statement and branch coverage. A prior coverage attempt raced file integration and produced a mismatched report. A clean fixed-tree rerun passed.

Independent review led to BOM preservation, read cancellation checks, masking of pasted previews and prefixed credential assignments, accurate mask-marker labels and consistent passage wording. The two additional privacy regressions failed first and passed after correction. The packer assumes authorized input. Bounded retrieval can miss opposing evidence outside the three materialized files. No generator, connected browser or production approval is claimed.
