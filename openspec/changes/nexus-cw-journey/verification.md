# First session with two sources

## Task 1.1

The owner approved a two-file preview for one explicitly selected pinned Git file and one folder file on December 20, 2026. The [sources](../nexus-cw-sources/verification.md) and [chat](../nexus-cw-chat/verification.md) prerequisites passed. The work starts at a7b0eef. Strict OpenSpec validation passed.

- `node --test --test-name-pattern "two approved|withdrawing the folder|joint request" nexus/tests/sources.test.mjs` returned 400 instead of 200 for the joint preview and offline recovery cases. It returned 400 instead of 409 for ineligible file pairs.
- `node --test --test-name-pattern "joint lookup|two-source answers" nexus/tests/sections.test.mjs nexus/tests/turn.test.mjs` selected three hits from file A instead of one each from A and B. A completion quoting both sentences was unsupported.
- In nexus, `node --test --test-name-pattern "Joint chat" tests/workspace.test.mjs` failed twice on the missing second selector at 0a107e6.
- `npm --prefix nexus run parity` at e0f2dde lacked a checked browser citation for orchid. The expected location was docs/guide-20.md line 2, bytes [11,25). The same pin includes excluded outside.md with the only zinnia hit.

Plan review separated retrieval from model output. Keep one matching excerpt per selected file in the existing shared budget. Do not silently drop either source. Recheck both before dispatch, after generation and on citation access. A second review restricted transport comparison to the common Git grant. Folder chat stays browser-only.
