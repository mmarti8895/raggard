## Context

The shared engine discards case and punctuation during tokenization. A post-ranking filter loses matches outside the top results. The operator already controls the source set and the engine owns passage limits and offsets.

## Decisions

Plan once per question before tokenization. A lexical plan selects BM25 terms, an identifier, or a literal phrase. Preserve original text for exact comparisons. Bare identifiers containing underscores and whole-query backtick-wrapped identifiers require case-sensitive whole-symbol boundaries including Unicode identifier continuations, underscore and dollar. A single double-quoted phrase requires a case-sensitive substring in one passage. Use literal matching, never user regex. Mixed prose, unmarked names such as RAGFlow and other questions retain BM25.

Exact hits score 1 and misses 0. Apply the existing limits in source order and preserve byte offsets and digests. Use the existing evidence reason and warning strings to explain results, including strict misses. Keep the lexical route and transport contracts intact.

## Risks and limits

This is text search. References and definitions may both match. No cross-passage matching, automatic code parsing, vector search, external tools or relaxed fallback. Explicit quotes can recover substring searches. The production routing backlog remains blocked on its existing dependencies.
