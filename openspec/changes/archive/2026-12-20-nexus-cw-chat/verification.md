# Local evidence-backed chat

## Task 1.1

At ff9fc07, the import, retrieval, budget and local generator prerequisites were verified. The owner approved the session-only chat API for a fresh authorized import, selected evidence, bounded history, Stop and Retry using the approved local Qwen model. Prior offline tabs remain isolated. Full production acceptance stays separate.

`node --test --test-name-pattern="preview, ask|withdrawing the file|stop discards" nexus/tests/sources.test.mjs` reproduced all three missing scenarios. Each preview returned 400 instead of 200. Three new UI tests failed because the paired workspace had no chat form after local selection and indexing. The turn tests found no planner module. Strict change validation passed.

## Task 1.2

From nexus, `node --test --test-timeout=24000 --experimental-test-coverage tests/turn.test.mjs tests/generator.test.mjs tests/sources.test.mjs tests/workspace.test.mjs tests/connected.test.mjs` passed 80/80. The changed product modules reached 100% line, branch and function coverage. Strict validation passed. A first offline integration run with the pinned Qwen runtime answered the release question, train follow-up and Git question using the authorized excerpts. Observed token counts stayed within the conservative byte counts and 32-token reserve.

Each workspace holds one latest preview with a one-use turn ID and at most one prior supported question and answer. The current selection and source must still match before dispatch, on return and on citation access. Changes invalidate the turn. A fresh preview checks the same inputs after Stop. Model and file selection changes discard history. Only a whole matching evidence sentence is shown as supported, with surrounding double quotes or one trailing full stop allowed to differ. This provides extractive grounding. Relevance still needs human review.

Independent review caught missing usage for unusable completions and missing context on short follow-ups after Stop. Regression tests first returned an error for blank content and an empty plan for “Which one?”. Both pass with the reported counts retained and previous authorized retrieval repeated when the new question has no matches. A separate test reproduced a 409 when disconnecting the request beat the Stop message. Stop now acknowledges an already cancelled turn without interrupting a newer one.

## Task 1.3

From nexus, set RAGGARD_TEST_RUNTIME as in the [offline setup](../../../../nexus/README.md#offline-generator-check) and run `node tests/chat-browser.mjs`. Windows 11 Pro, Node 24.14.0, Chromium 148.0.7778.96, loopback server and the same WSL Ubuntu 24.04 network-isolated CPU generator as [L7](../2026-12-20-nexus-cw-models/verification.md). The synthetic source grant used a 150-file Git fixture at cf7d96e1a4d3f6d33bf429cb44dc0ea4b386fa29 and six eligible folder files. The disconnected browser tab supplied no data.

The [captures](evidence/) pair these assertions with each viewport (desktop 1440×900, tablet 820×1024, phone 390×844). See the [desktop recording](evidence/6bbf3f7-desktop.webm). The probe waits for the visible Index files control before pressing Enter. Its first run attempted to focus a hidden control.

| Suffix | Observed result |
| --- | --- |
| [before](evidence/7a3c886-phone-before.png), [focus](evidence/6bbf3f7-phone-focus.png) | The initial preview buried excerpts in JSON. A unit test first failed for the missing meter. The revised view exposes line numbers, excerpts and a labeled budget meter. The exact message list remains keyboard accessible. |
| empty, [checked](evidence/6bbf3f7-phone-checked.png) | A fresh selection has no fabricated answer. Preview made no model call. Ask sent the exact messages, used 76 input tokens against a 359 upper bound and 8 of 32 reply tokens. The displayed total was 84. The citation resolved to line 2 of the selected folder README, “Orchid ships on Friday.” |
| [follow-up](evidence/6bbf3f7-tablet-follow-up.png) | The previous verified answer appeared in the next request. The train question opened line 3 of that same version, with 100 input and 9 output tokens. The selected evidence ID, line, text, revision and actual messages matched. |
| stopped, retry | The relay held a real reply. Stop cleared results, kept the question and recorded unknown usage. Retry previewed a fresh turn. Ask returned line 2 using 101 input and 8 output tokens. |
| withdrawn, [offline](evidence/6bbf3f7-desktop-offline.png) | Withdrawal during delayed delivery suppressed the answer and links. No previous excerpts or history reached the Git question. Gitlast returned Monday. After actual model shutdown the question remained with Search only, matching extracts and unknown usage. |

An independent reviewer inspected tablet captures and requested explicit pointer coverage. The final run used Enter for the first turn and pointer clicks for follow-up, cancellation, retry and citation inspection at all sizes. Axe WCAG A/AA checks, focus, visible status, blank pairing field, no horizontal document overflow and no unexpected page requests passed. No physical device or screen reader speech test.

There is no equivalent connected chat baseline on origin/develop fecd167. At 6bbf3f7, five desktop Ask-to-visible-checked-citation times were 477, 443, 446, 454 and 443 ms with warm CPU runtime and disabled prompt cache. Median 446 ms, worst 477 ms, no failures. Model computation took 250–262 ms. Tablet and phone first checks took 435 and 448 ms. These final measurements supersede the preliminary 477 ms median. They include browser interaction, local transport, source checks and observation.


## Task 1.4

Final checks at 6bbf3f7 on December 19, 2026.

- `npm --prefix nexus test` passed 230/230 with 100% lines, branches and functions, no skips. Contract review reproduced HTTP 200 on a malformed Stop ID. It now rejects malformed IDs, arrays and extra fields with 400 while valid Stop stays idempotent. Three targeted regressions and the integrated suite passed.
- `npm --prefix nexus run lint` passed. No separate type check or build script exists for the native JavaScript modules.
- `npm --prefix nexus run browser` and `node tests/bridge-browser.mjs` from nexus passed the three layouts. `npm --prefix nexus run parity` passed 25 + 4 + 14 HTTP, MCP stdio and Python cases. This checks existing agent behavior. It does not establish cross-store chat or four-surface parity.
- `openspec validate nexus-cw-chat --strict`, `openspec validate --all --strict` (20/20), `python -I -B scripts/sandbox.py` (178 requirements, 60 tasks) and diff checks passed. The [operator example](../../../../README.md#ask-about-a-readme), [Nexus guide](../../../../nexus/README.md#local-chat) and [OpenAPI](../../../../nexus/workspace-openapi.json) cover disclosure, bounds and recovery.

The interaction is ready for owner review. The model only selects short excerpts, can miss relevant text and has no streaming or hosted fallback. The local chat assessment does not clear production, redistribution or first-use journey gates.
