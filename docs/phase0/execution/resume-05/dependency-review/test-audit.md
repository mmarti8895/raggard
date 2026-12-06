PR type: application

# Scoped Test Audit — RG-P0-DEPS-REVIEW-05

Report-only audit of frozen native_notices/test_inventory.py (24 tests) and postgres_controls/test_qualify.py (13 tests), their evaluator owners, and the retained red/green evidence. Requirement references: CORE-009, CORE-011, CORE-012, HUB-024. Dependencies: RG-P0-DEPS-NATIVE-05 and RG-P0-DEPS-PG-05. No deletion or source edit was authorized or made. Discovery used two test files, below the 8-minute budget; subsequent live verification is separate from discovery.

Mechanical prefilter: 37 test methods, each with assertions; zero assertion-free, source-grep, export-inventory, duplicate-file, or suppressed candidates. See test-audit-prefilter.json. Full parent test reads supplement the fresh adversarial reader's summary-only fixture coverage.

Retain the native byte, archive, notice, parser, and CLI controls. They protect artifact-hash rejection, bounds, inert archive handling, evidence states, and exact-profile rejection before tool execution. The synthetic .deb test invokes real dpkg-deb/readelf on inert bytes; it does not load the ELF. The parser tests protect evidence interpretation, including direct/missing/ambiguous dependencies and dpkg diversions. None are merely assertion-free coverage or copies of implementation strings. No production-only seam is introduced.

Retain the PostgreSQL observation tests. The literal sample tables independently distinguish setup_failure, behavior_failure, and expected suite observations. They cover missing measurements, replacement backend invalidation, cancellation barriers, pending tasks, exact case completeness, and bounded process output. These tests are useful evidence-classification contracts; they do not prove driver behavior. The independent live suite supplies that separate proof. The new provenance and SIGTERM findings reveal missing boundary coverage, not grounds to delete these tests.

Validation actually executed:

- python3 -I -B -O /tmp/raggard-resume-05/native/evaluation/dependencies/native_notices/test_inventory.py: exit0, 24 passed.
- python3 -I -B -O /tmp/raggard-resume-05/postgres/evaluation/dependencies/postgres_controls/test_qualify.py: exit0, 13 passed.
- Original native pre-fix suite: exit1, 6 tests, 3 assertion failures for linked/oversized/traversal inputs; raw output retained in native-red-original.*.
- Native diversion regression against preserved pre-fix collector: exit1, 1 assertion failure; raw output retained in native-red-diversion.*.
- Frozen final native full collector: exit2, observed_with_unresolved_findings; 74 artifacts, 134 ELF members, 119 notices, 231 commands, 13 unresolved records.
- Frozen PostgreSQL live suite: normal sandbox exit2/setup_failure for denied Unix bind; explicitly scoped retry exit0, 13 expected observations, final owned PID/socket absent.
- Adversarial provenance probe and live SIGTERM probe: both reproduced concrete missing rejection/cleanup behavior. Repairs were not in this review scope.

Regression proof for the retained native tests: fails at preserved pre-fix source: yes; final source passes: yes; a base-branch control is unavailable for these new evaluation files. PostgreSQL historical red records were inspected and their retained evidence hashed; their old source executions were not independently repeated in this pass. Current live observations and oracle tests were independently replayed.

Candidates ready for retirement: 0. Production LOC removal: 0. Test LOC removal: 0. Retained false positives: direct evidence-parser and observation-oracle tests; their declared contract is evidence interpretation. Suppressed appendix: none. Follow-ups: repair the two PostgreSQL boundary defects, add meaningful rejection and interruption regressions, and independently rerun the corrected artifact.
