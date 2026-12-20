# Local evidence-backed chat

## Task 1.1

At ff9fc07, the import, retrieval, budget and local generator prerequisites were verified. The owner approved the session-only chat API for a fresh authorized import, selected evidence, bounded history, Stop and Retry using the approved local Qwen model. Prior offline tabs remain isolated. Full production acceptance stays separate.

`node --test --test-name-pattern="preview, ask|withdrawing the file|stop discards" nexus/tests/sources.test.mjs` reproduced all three missing scenarios. Each preview returned 400 instead of 200. Three new UI tests failed because the paired workspace had no chat form after local selection and indexing. The turn tests found no planner module. Strict change validation passed.

## Task 1.2

From nexus, `node --test --test-timeout=24000 --experimental-test-coverage tests/turn.test.mjs tests/generator.test.mjs tests/sources.test.mjs tests/workspace.test.mjs tests/connected.test.mjs` passed 80/80. The changed product modules reached 100% line, branch and function coverage. Strict validation passed. A first offline integration run with the pinned Qwen runtime answered the release question, train follow-up and Git question using the authorized excerpts. Observed token counts stayed within the conservative byte counts and 32-token reserve.

Each workspace holds one latest preview with a one-use turn ID and at most one prior supported question and answer. The current selection and source must still match before dispatch, on return and on citation access. Changes invalidate the turn. A fresh preview checks the same inputs after Stop. Model and file selection changes discard history. Only a whole matching evidence sentence is shown as supported, with surrounding double quotes or one trailing full stop allowed to differ. This provides extractive grounding. Relevance still needs human review.

Independent review caught missing usage for unusable completions and missing context on short follow-ups after Stop. Regression tests first returned an error for blank content and an empty plan for “Which one?”. Both pass with the reported counts retained and previous authorized retrieval repeated when the new question has no matches. A separate test reproduced a 409 when disconnecting the request beat the Stop message. Stop now acknowledges an already cancelled turn without interrupting a newer one.
