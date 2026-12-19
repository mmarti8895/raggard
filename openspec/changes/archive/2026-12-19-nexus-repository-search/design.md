## Context

Clients already use context_query, POST /eval/v1/query and a Python adapter. An indexed grant covers up to 128 files. Current queries select 1 to 20 IDs. The operator controls a trusted local grant and index.

## Decisions

Accept exactly query plus scope set to repository for keyword search. Never infer scope from missing or empty IDs. Reject unknown fields, mixed selectors, navigation, quoted exact phrases and backtick identifier requests. Tokenize underscores as word separators in this mode. Preserve all existing ID-based operations, limits and exact-search syntax.

Require an indexed Git catalog, complete verified counts and a single checkout and pin. Check the active grant before work and before release. Validate the object identities and regular modes of every granted path at the pin in a bounded Git metadata batch before ranking, including for misses. Use the verified index loaded at startup. Reject missing or stale coverage without a partial scan. Keep ordinary query fallback independent.

Reuse BM25 across all approved passages. Tie-break by catalog order then passage offset. Read only the files contributing the top three matches. Check their digests, offsets and term counts against real Git content. Preserve the existing four-second request budget and combined 100,000 character and 1,000 passage limits on materialized sources. Return ordinary lexical results including original lines, byte ranges, hashes and commits. No separate scores or new response fields.

## Failure behavior

Invalid requests and unsupported catalogs return validation errors. Unavailable, changed or inconsistent inputs deny the whole search. Valid misses return insufficient_evidence. The current local trust model, index limits and withdrawal procedure remain in force.
