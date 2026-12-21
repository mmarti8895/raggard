# 1.1 Evaluation graph

An assertion requiring exactly RG-GATE-ARCH, RG-DEV-LOCAL and RG-DEV-CLI for the new leaf failed with `AssertionError: missing evaluation-only dependencies` (exit 1). All three prerequisites have completion evidence. Added one component record, mirrored dependencies, claimed the paths and ran `python -B -X utf8 scripts/verify_planning.py --render-rtm` (exit 0).

Rechecked both parsed JSON documents against `git show HEAD:<path>` after removing only the new leaf in memory. Both were identical. The RTM diff adds the component to FR-04, FR-08, FR-09, CW-04, CW-06, CW-07, CW-08 and GOV-02 only. G passed with exit 0 for all commands, 16 tests, 178 requirements, 66 tasks, nine negative controls and 28 strict items.

The [verified local candidate and remaining holds](../3.1/verification.md) cover this component only. See [review and correction](../results.md#31-independent-acceptance).
