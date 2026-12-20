# First session with two sources

## Task 1.1

The owner approved a two-file preview for one explicitly selected pinned Git file and one folder file on December 20, 2026. The [sources](../2026-12-20-nexus-cw-sources/verification.md) and [chat](../2026-12-20-nexus-cw-chat/verification.md) prerequisites passed. The work starts at a7b0eef. Strict OpenSpec validation passed.

- `node --test --test-name-pattern "two approved|withdrawing the folder|joint request" nexus/tests/sources.test.mjs` returned 400 instead of 200 for the joint preview and offline recovery cases. It returned 400 instead of 409 for ineligible file pairs.
- `node --test --test-name-pattern "joint lookup|two-source answers" nexus/tests/sections.test.mjs nexus/tests/turn.test.mjs` selected three hits from file A instead of one each from A and B. A completion quoting both sentences was unsupported.
- In nexus, `node --test --test-name-pattern "Joint chat" tests/workspace.test.mjs` failed twice on the missing second selector at 0a107e6.
- `npm --prefix nexus run parity` at e0f2dde lacked a checked browser citation for orchid. The expected location was docs/guide-20.md line 2, bytes [11,25). The same pin includes excluded outside.md with the only zinnia hit.

Plan review separated retrieval from model output. Keep one matching excerpt per selected file in the existing shared budget. Do not silently drop either source. Recheck both before dispatch, after generation and on citation access. A second review restricted transport comparison to the common Git grant. Folder chat stays browser-only.

## Task 1.2

At f442a49, `npm --prefix nexus test` passed 239/239 with 100% line, branch and function coverage. Lint and strict change validation passed. `node tests/journey-browser.mjs --quick` from nexus passed on three Chromium layouts with the verified offline Qwen runtime. Each independent launch paired a fresh browser and disposable grant, indexed 156 eligible files, checked both original locations twice, stopped the model, withdrew the folder file and verified Git-only retry and cleanup. The first probe got 403 from a separate HTTP client. The revised check ran inside the paired browser and observed 200 on the original citation before withdrawal and 409 afterward. The UI also removed the old links.

Independent review identified a ranking defect. When the first file supplied 1,000 orchid matches the other file disappeared. The reproducer returned only “Orchid.” before 518b319. Each selected file now contributes its own highest ranked match before the joint input check. The regression and reversed selection checks passed. An initial Qwen run returned a partial answer which was withheld. The updated prompt requests both numbered quotes. The checker accepts the exact two passages in order with or without correct numbering. It rejects wrong labels, extra assertions and partial answers. A short follow-up sometimes produced dates only and correctly fell back to search.

The [operator guide](../../../../nexus/README.md#first-session-with-two-sources) documents the temporary stack. The Chromium and three agent comparison at a173102 passed the two common Git queries alongside 53 agent cases with `npm --prefix nexus run parity -- --workspace`. Agent interfaces do not accept folder chat. The four-way comparison excludes navigation, hybrid and ID-specific requests. No agent API, public dependency or persisted chat format changed.

## Task 1.3

Run `node tests/journey-browser.mjs` from nexus with the [verified runtime setup](../../../../nexus/README.md#first-session-with-two-sources). The test uses Windows, Node 24.14.0 and Chromium 148.0.7778.96 with a loopback workspace and the pinned Qwen CPU model isolated in Ubuntu 24.04 WSL. Each session creates a temporary checkout at cf7d96e1a4d3f6d33bf429cb44dc0ea4b386fa29 and a notes folder. Four exclusions include a synthetic private file and an ignored file. Automated checks cover 1440×900 desktop, 820×1024 tablet and 390×844 phone viewports. No physical device or screen reader speech testing.

[Evidence](evidence/) includes 27 screenshots and the [desktop recording](evidence/215363e-desktop.webm). The suffixes below apply to each size. No pairing values were retained. The real model generated the replies. The probe held one completed response for a deterministic cancellation check.

| View | Assertion and observation |
| --- | --- |
| [Before](evidence/f442a49-phone-before.png) and [after](evidence/215363e-phone-checked.png) | The first phone preview ran estimates together. Tests failed on the generic heading “This turn”. The revision separates the token counts, labels Git and folder passages and numbers usage by attempt. All sizes passed retest. |
| [Checked](evidence/215363e-tablet-checked.png) | Preview made no model call. The two lines in the reviewed request matched the one model call. Gitlast shipped Monday at z/README.md line 2, bytes [14,40). Orchid ships Friday at README.md line 2, bytes [14,37). Each checked version matched its source. Actual input/output was 79/19 tokens, within 380/32. |
| [Focus](evidence/215363e-desktop-focus.png) and follow-up | Enter operated the initial turn and exact-request disclosure with visible focus. Pointer actions completed the follow-up and both source checks. Prior verified history appeared once. Usage was 109/19 within 525/32. |
| Empty and stopped | A Git-only term could not send a partial pair. Stop hid late output and kept the question. |
| Offline, withdrawn and [retry](evidence/215363e-phone-retry.png) | After server shutdown both extracts remained available. Withdrawal removed chat output and invalidated the old link. A new Git-only preview and retry omitted the folder. Keyword search still verified Monday. The browser and model exited, listeners closed and temporary sources disappeared. |

The probe checked WCAG A/AA rules with axe, keyboard focus, visible status, empty pairing field, document width and unexpected page requests. All seven launches passed. On origin/develop fecd167 the connected launcher and this journey were absent. Five clean desktop runs at 215363e took 4,921, 4,173, 4,077, 4,223 and 4,095 ms from fixture creation through two opened citations. Median 4,173 ms, worst 4,921 ms, zero failures. The first run included video. Model processing took 394–466 ms. The remainder includes fixture creation, process startup, Chromium, import, retrieval, UI and verification. Tablet and phone took 4,146 and 4,640 ms. These development observations exclude model downloads and human reading time. They make no comparative speed or reference-host claim.

An independent Codex reviewer used the guide and a separate Chromium driver with `node -` from nexus. At all three sizes the reviewer completed pairing, import, the two checked citations, follow-up, offline fallback, withdrawal, Git-only retry, keyword check and session close. Token counts and spans agreed with the above. Desktop and tablet listeners refused connections after return. The reviewer noted that keyword results require opening the citation to see the full path. An interrupted driver experiment with `--input-type=module` failed indexing because the flag also reached file workers. The guide now specifies the working invocation. This was browser automation, without a physical device or screen reader test.

## Task 1.4

Final integrated checks on 9006e1a included the unchanged Nexus implementation from 215363e.

- `npm --prefix nexus test` passed 239/239, zero skipped, 100% lines, functions and branches. `npm --prefix nexus run lint` passed. This JavaScript package has no separate build or type-check script.
- `npm --prefix nexus run browser` and, from nexus, `node tests/bridge-browser.mjs` and `node tests/chat-browser.mjs` passed desktop, tablet and phone. The existing single-file flow still checked the answer, follow-up and retry.
- `npm --prefix nexus run parity` passed 25 + 4 + 14 agent comparisons. At Git pin 0f078b04f53d11cd9b3250b3fb01dac54f7006b2, Chromium matched the agents on the allowed orchid citation (docs/guide-20.md line 2, bytes [11,25)) and returned no result for excluded-only zinnia.
- A private Windows pseudoconsole smoke test of `node tests/journey-browser.mjs --manual` reached both Enter prompts and exited 0. First-use browser verification used separate fresh sessions with the same fixture. Redirected streams cannot run the interactive mode.
- `openspec validate nexus-cw-journey --strict` and `openspec validate --all --strict` passed (20 items). The [workspace contract](../../../../nexus/workspace-openapi.json) documents the optional second file. The agent contract is unchanged.

This qualifies a local evaluation with synthetic source content. A correct quote may still be irrelevant, and the small model may abstain. There is no hosted transfer, general multi-source synthesis, physical device certification or production approval.
