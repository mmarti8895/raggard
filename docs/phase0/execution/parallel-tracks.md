# Phase 0 execution register

[ADR 0014](../../adr/0014-phase-zero-tracks.md) records the boundary. Each change has a spec-driven checklist under openspec/changes. Verify a component with its tests, independent review and strict OpenSpec validation before recording completion.

| Change | Task | Requirements | Proof |
|---|---|---|---|
| rg-p0-tracks | RG-DEV-TRACKS | CORE-031, HUB-027 | Planning graph and negative checks |
| rg-p0-local | RG-DEV-LOCAL | FR-01 through FR-04, FR-08, FR-09, CW-06 through CW-08, CORE-017 | Local ranking, live review, private PostgreSQL and integrated journey |
| rg-p0-platform | RG-EVAL-PLATFORM | CORE-010, FR-15, GOV-02 | Matched raw measurements and gate decisions |
| rg-p0-runtime | RG-EVAL-RUNTIME | FR-10, FR-11, WF-01 through WF-03 | Paired approval, accounting and recovery |

First review separated early component tests from final candidate qualification. Second review retained production dependencies and kept authorization and technical prerequisites on each local path. Compare independent local work in separate worktrees. Serialize shared graph and traceability edits through the lead.
