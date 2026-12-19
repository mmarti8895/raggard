## Context

Git remains authoritative. Only an explicit operator flag permits indexing. Plain files and existing catalogs retain their limits. The local operator controls a trusted private directory.

## Decisions

- Add `--indexed` and optional `--reuse <prior-catalog>` to the existing preview and pinned write workflow. Keep 20 sources and 16 KiB by default. Indexed Git catalogs allow 128 entries and 128 KiB. This keeps the MCP ID list bounded and covers a medium directory. Retain the 400,000-byte Git command output cap. Allow 60 seconds for indexed validation across more files.
- Store a SHA-256 digest in the grant and a separate versioned file at the catalog path plus `.keywords`. Cap the derived file at 16 MiB. Stage both privately and create the new grant last without overwriting. No automatic activation. Never print terms or file contents in reports. Operators must protect the derived terms like source data.
- Use the Git tree blob ID to reuse ordered per-passage keyword counts for unchanged ID, path, principal and checkout. Track content SHA-256 for query verification. Rebuild changed and new entries. Omit removed entries and report built, reused and removed counts. Reject invalid explicit reuse. Empty scopes cannot create a grant.
- Recheck the active catalog before loading and before releasing results. Only selected current pinned bytes can supply evidence. Keep query limits, BM25 statistics over selected passages, exact and navigation behavior. A missing, stale or corrupt index falls back to normal search. Missing grants or sources fail closed.
- New snapshots are independent. Withdraw or replace the active catalog before refresh to revoke access. Stop old clients and restart for the new scope. No background revocation across independent processes or purging operator-owned historical files.

## Risks

Terms reveal information. Use non-sensitive material. A digest detects damage only with a trusted grant. Limits apply per invocation. No speed or production isolation claims.
