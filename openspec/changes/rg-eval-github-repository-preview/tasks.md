## 1. Preview a pinned checkout

- [ ] 1.1 GH01. After separate approval and an overlap review, define the private operator input and authority checks against nexus/agents/git.mjs and cli-sources.mjs. Test no local path or credential disclosure, unapproved roots, scope escape and missing commits.
- [ ] 1.2 GH01, GH02. After 1.1, implement a bounded read-only preview using existing Git primitives. Test regular-file policy, changes to local HEAD, clean separation from the working tree, duplicate basenames, deadline, oversized or incomplete trees and late results.
- [ ] 1.3 GH02. After 1.2, present eligible paths, subtree selection, Git-specific limits and an exact summary. Confirm no changes on cancel or success, no paired preview, no external request, no agent access and no implicit catalog creation.
- [ ] 1.4 GH01, GH02. After 1.3, run the Raggard case and deterministic synthetic controls from verification.md. Update help, documentation and traceability. Obtain security, architecture and regression review and strict OpenSpec validation.
