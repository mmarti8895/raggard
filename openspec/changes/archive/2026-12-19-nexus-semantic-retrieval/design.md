## Context

Build on nexus-repository-search at 1e42587. The operator controls a private, digest-bound snapshot and an explicit Git grant.

## Goals / Non-Goals

Find English paraphrases with CPU-only inference and keep lexical defaults. No model hosting, generated answers, vector service or unrestricted file access.

## Decisions

- Pin potion-base-8M and a JS tokenizer. Check sizes and SHA-256 before decoding data. Separate setup from offline use. Normalize pooled token embeddings. Cap passage input at 4096 UTF-16 units.
- Require --indexed --semantic. Keep model identity and vectors keyed by passage offset inside each private record. Bind them to the existing catalog digest and 16 MiB cap. Reuse only matching blobs, paths, grants and embedding version. Rebuild on mode change.
- Accept mode hybrid only with scope repository. Verify Git metadata before ranking. Fuse positive BM25 hits with cosine candidates by reciprocal rank (k = 60), preserve stable ties and select up to three. Report ranks and scores via evidence reasons. Recheck pinned bytes, counts, grant and deadline before release.

## Risks / Trade-offs

Static embeddings can confuse unrelated passages. Use a documented similarity floor and explicit uncertainty. Missing model or unusable vector data degrades to keyword ranking with a warning. Invalid grants, missing base indexes and stale Git objects remain unavailable. Rebuild without --semantic to roll back, then retire old private files.
