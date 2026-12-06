# Architecture comparison and synthesis

Task RG-P0-ARENA. Scope was two independent usage-first designs against both PRDs. Both specialist runners read the complete source documents. They wrote isolated temporary artifacts. The lead read both designs end to end, then integrated the selected boundaries and reviewed grafts. A fresh native reviewer judged anonymous A/B paths without being told a preferred answer.

| Criterion, 0 through 5 | A, deep domain modules | B, immutable plan interpreter |
|---|---|---|
| Authorization and revocation | 4 | 5 |
| Context isolation/immutability | 5 | 5 |
| Contract depth/maintainability | 5 | 4 |
| Crash/budget/approval recovery | 4 | 4 |
| Minimal operations/replaceability | 5 | 3 |
| PRD coverage | 4 | 4 |
| Total | 27 | 25 |

These are the independent judge's design assessments, not measured product quality. The lead agrees with the base selection. Candidate A assigns invariants to deep domain owners and one common broker. Candidate B's universal plan language adds a compatibility surface without demonstrated need.

Grafts from B are current-policy admission and result-release ordering, conservative contributing-source lineage for summaries, and publication/import receipts tied to package/binding/policy/fixture hashes. The resulting contracts reject citation-only redaction, unsafe declarative imports and stale test receipts. The universal interpreter and platform-specific public types were rejected. No runner dropped out.

The judge found the approval-wait clock unresolved in both candidates. ADR 0004 now makes the proposed interpretation explicit and retains the literal root deadline until approval. The judge also found B's SQL controls underspecified; the selected connector contract retains approved views, parser/allowlist, database role, unsafe-function restrictions and row/time bounds from A.

Artifacts are [A](candidates/a.md), [B](candidates/b.md), [architecture](../../ARCHITECTURE.md) and [decision](../adr/0002-module-boundaries.md). These preserve candidate hypotheses, including rejected ideas, and do not override the synthesized contracts. Review outcome is specification-level. Executed platform, dependency and sandbox gates remain open.
