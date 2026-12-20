# Phase 0 execution register

[ADR 0014](../../adr/0014-phase-zero-tracks.md) records the boundary. Each change has a spec-driven checklist under openspec/changes. Verify a component with its tests, independent review and strict OpenSpec validation before recording completion.

| Change | Task | Requirements | Proof |
|---|---|---|---|
| rg-p0-tracks | RG-DEV-TRACKS | CORE-031, HUB-027 | Planning graph and negative checks |
| rg-p0-foundation | RG-P0-FOUNDATION local | CORE-001, CORE-002, CORE-004, CORE-023, CORE-028, CORE-029, HUB-001, HUB-002, HUB-003, HUB-025 | Private typed input and evidence tests, no promotion |
| rg-p0-local | RG-DEV-LOCAL | FR-01 through FR-04, FR-08, FR-09, CW-06 through CW-08, CORE-017 | Local ranking, live review, private PostgreSQL and integrated journey |
| rg-p0-platform | RG-EVAL-PLATFORM | CORE-010, FR-15, GOV-02 | Matched raw measurements and gate decisions |
| rg-p0-runtime | RG-EVAL-RUNTIME | FR-10, FR-11, WF-01 through WF-03 | Paired approval, accounting and recovery |

## Verification

Run from the repository root with Python UTF-8 mode on Windows. `python -B -m unittest scripts.test_tracks scripts.test_sandbox` failed four graph tests before the local edges existed. Two further tests showed that direct release dependency edits and phase changes needed explicit rejection. Independent Codex review identified a way for both mirrors to skip foundation or leave parts of the chain outside acceptance. Two additional failing tests reproduced it. The checker now requires foundation ancestry and acceptance coverage for each local component. All 13 tests passed after the fix. Strict OpenSpec validation passed 24/24. `python -I -B scripts/sandbox.py` verified 178 requirements, 64 tasks, both graphs, preserved PRDs, exact RTM and nine negative cases in the read-only sandbox. The local graph has 26 entries. It ends before full acceptance and release.

`uvx --offline coverage run --branch -m unittest scripts.test_tracks scripts.test_sandbox` followed by `uvx --offline coverage report -m` showed no missing changed lines or branches. The complete pre-existing planning checker is at 62% in this targeted run. Ruff lint and mypy 1.18.2 passed on the checker and new tests. Ruff formatting was checked on the new function and test file.

First review separated early component tests from final candidate qualification. Second review retained production dependencies and kept authorization and technical prerequisites on each local path. Compare independent local work in separate worktrees. Serialize shared graph and traceability edits through the lead.
