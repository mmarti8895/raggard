# Local evidence-backed chat

## Task 1.1

At ff9fc07, the import, retrieval, budget and local generator prerequisites were verified. The owner approved the session-only chat API for a fresh authorized import, selected evidence, bounded history, Stop and Retry using the approved local Qwen model. Prior offline tabs remain isolated. Full production acceptance stays separate.

`node --test --test-name-pattern="preview, ask|withdrawing the file|stop discards" nexus/tests/sources.test.mjs` reproduced all three missing scenarios. Each preview returned 400 instead of 200. Three new UI tests failed because the paired workspace had no chat form after local selection and indexing. The turn tests found no planner module. Strict change validation passed.
