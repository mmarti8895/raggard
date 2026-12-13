# Restore09 implementation plan

## Session pickup

1. Locate the prior trail. Completed by reading Recovery08 report, correction design, review and download receipt.
2. Reconstruct operational state. Completed; partial restoration and three exact retained archives are preserved.
3. Diff done vs pending. Source recovery is complete; data-only restoration is pending.
4. Route the remaining work. Implement the already reviewed extraction correction with behavioral TDD.
5. Verify inherited claims. Lead will reverify archives and inspect the restored real artifact after independent code review.

## Architecture and throughput checkpoint

The data shape is a combined map of normalized archive member names to immutable member records. Each record holds a directory, regular-file body or literal symlink target. The map owns conflict detection, link resolution and expected installed inventory. Separate archive records bind original bytes to the pinned manifest before decoding.

The worker is the sole repository writer for two new evaluation files and this task/plan/active status claim. Lead is read-only until handoff. No existing qualifier or test changes. Reviewers remain read-only. One implementation lane avoids shared-file conflicts; the critical path is synthetic tests, implementation, independent review, then lead integration and real restoration. Historical launcher implementation follows separately.

## Execution

- Add the original parent-relative symlink positive control and retain its failure against the old blanket policy.
- Implement the smallest stdlib-only restoration CLI and behavioral containment suite.
- Verify all synthetic outcomes and freeze the diff for independent review.
- Lead runs the exact retained artifacts after review, persists the receipt and updates canonical evidence.

No commit or PR is planned because the owner has requested local execution without publishing. All completed scope remains bounded to data restoration; OpenSpec 3.3 stays incomplete until its wider acceptance passes.
