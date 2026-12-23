# Prompt A planning record

Local review notes only. The [implementation checklist](tasks.md) is separate. No component was claimed. This record describes the planning pass on 21 December 2026.

- [x] Read the Principles section of the poteto-mode skill.
- [x] Phase A: Frame
- [x] Phase B: Design the workflow
- [x] Phase C: Run the loop
- [x] Inspect the contract, approved sources, graph, active changes and archives. Run baseline probes before creation.
- [x] Review the plan twice. First, narrow 01 to the missing comparison. Second, check syntax and authority separately for the indexed browser and explicit agent selectors.
- [x] Write one spec-driven proposal, delta, design and checklist in the paths returned by OpenSpec. Link the [roadmap](roadmap.md) and [verification record](verification.md).
- [x] Phase D: Keep the audit trail
- [x] Phase E: Verify and hand back

## Scope and review

The test for completion was one proposal covering only the first demonstrated gap, a disposition for all 11 cards, both real query observations, strict validation and zero implementation approvals. The main risk was granting the browser and agent implicit shared authority. Three read-only native agents examined 01, 02 through 06 and 07 through 11 separately. A fourth synthesized the dependencies after they returned. One writer owned the change directory. This kept parallel reading independent and avoided conflicting edits.

Review pass one checked correctness, authority and failure behavior. An independent native engineering reviewer found that manual shutdown needs a separate process stop and that comparison controls must precede live client captures. Both were corrected. Pass two checked readability, traceability and command order. A fresh native regression verifier confirmed both corrections, fixture identity, card coverage and task ordering. No gstack skill was exposed. These reviews used the same model family and cover planning only.

Strict OpenSpec 2.4.1 validation passed for the change and all 28 items after creation. The four required artifacts were present. OpenSpec counted 0 of 10 implementation tasks complete. See [verification](verification.md) for the separate observed controls and [decisions](decisions.tsv) for evidence pointers.

- skip: No product prototypes, application edits, new grants, active profiles or dependency installs under A.
- skip: No external orchestration, skill scripts, project initialization, commits, PRs, archive, release or production work. The repository and selected prompt restrict this pass to planning.
- skip: No new empirical qualification or browser acceptance. Required browser availability and future approval are independent of schema validation.

## Review identity

[The baseline manifest](review.sha256) preserves individual file hashes and an aggregate digest. Include every file in this change directory at handoff, including hidden schema metadata, except the manifest itself. Sort change-relative forward-slash paths in ascending UTF-8 byte order. For each file append its UTF-8 path, one NUL byte, its decimal byte length in ASCII, one NUL byte and the exact file bytes to one SHA-256 stream. Do not convert line endings.

Before starting B compare the file set, each file hash and the aggregate to the reviewed values. Preserve this manifest separately from live checkboxes. On resumption verify the original task bytes by reversing only recorded checkbox changes in memory. Keep later results under `evidence/` outside the baseline. Recheck every completion claim separately. A changed scope or missing baseline requires a new review.
