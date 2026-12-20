# First session with two sources

## Task 1.1

The owner approved a two-file preview for one explicitly selected pinned Git file and one folder file on December 20, 2026. The [sources](../nexus-cw-sources/verification.md) and [chat](../nexus-cw-chat/verification.md) prerequisites passed. The work starts at a7b0eef. Strict OpenSpec validation passed.

- `node --test --test-name-pattern "two approved|withdrawing the folder|joint request" nexus/tests/sources.test.mjs` returned 400 instead of 200 for the joint preview and offline recovery cases. It returned 400 instead of 409 for ineligible file pairs.
- `node --test --test-name-pattern "joint lookup|two-source answers" nexus/tests/sections.test.mjs nexus/tests/turn.test.mjs` selected three hits from file A instead of one each from A and B. A completion quoting both sentences was unsupported.
- In nexus, `node --test --test-name-pattern "Joint chat" tests/workspace.test.mjs` failed twice on the missing second selector at 0a107e6.
- `npm --prefix nexus run parity` at e0f2dde lacked a checked browser citation for orchid. The expected location was docs/guide-20.md line 2, bytes [11,25). The same pin includes excluded outside.md with the only zinnia hit.

Plan review separated retrieval from model output. Keep one matching excerpt per selected file in the existing shared budget. Do not silently drop either source. Recheck both before dispatch, after generation and on citation access. A second review restricted transport comparison to the common Git grant. Folder chat stays browser-only.

## Task 1.2

At f442a49, `npm --prefix nexus test` passed 239/239 with 100% line, branch and function coverage. Lint and strict change validation passed. `node tests/journey-browser.mjs --quick` from nexus passed on three Chromium layouts with the verified offline Qwen runtime. Each independent launch paired a fresh browser and disposable grant, indexed 156 eligible files, checked both original locations twice, stopped the model, withdrew the folder file and verified Git-only retry and cleanup. The first probe got 403 from a separate HTTP client. The revised check ran inside the paired browser and observed 200 on the original citation before withdrawal and 409 afterward. The UI also removed the old links.

Independent review identified a ranking defect. When the first file supplied 1,000 orchid matches the other file disappeared. The reproducer returned only “Orchid.” before 518b319. Each selected file now contributes its own highest ranked match before the joint input check. The regression and reversed selection checks passed. An initial Qwen run returned a partial answer which was withheld. The updated prompt requests both numbered quotes. The checker accepts the exact two passages in order with or without correct numbering. It rejects wrong labels, extra assertions and partial answers. A short follow-up sometimes produced dates only and correctly fell back to search.

The [operator guide](../../../nexus/README.md#first-session-with-two-sources) documents the temporary stack. The Chromium and three agent comparison at a173102 passed the two common Git queries alongside 53 agent cases with `npm --prefix nexus run parity -- --workspace`. Agent interfaces do not accept folder chat. The four-way comparison excludes navigation, hybrid and ID-specific requests. No agent API, public dependency or persisted chat format changed.
