# Decide what the merge evidence proves

## Context

The [matrix](matrix.md) uses Git objects for the pilot. The proposal lives in a different worktree state. The reviewed plan and the files under test have separate identities. The archive's task marks describe an earlier evaluation. ADR 0013 is proposed. Phase 0 and the PostgreSQL authority decision at PA01 remain independent holds.

## Goals / Non-Goals

Give reviewers an auditable disposition for each original check, including an honest partial result. Preserve the search contracts and all original scores. Exclude product fixes, CI, new infrastructure, automated release decisions and a general evidence service.

## Decisions

1. **Use the exact merge.** A tree match with a parent does not establish a run on the merge. A clean detached replay protects existing work. A later broader suite, current HEAD or a patched checkout would answer a different question. Compare both Git object identity and platform-specific input bytes.
2. **Use a local review record.** Keep the source pilot immutable. Version the replay scope as `section-index/v1` using the archived matrix and the obligations in [verification.md](verification.md). Keep the exact pilot ID and original scope string alongside each row. F-WINDOWS and G contain historical counts in their labels. Record new counts separately. Require an explicit mapping of original behaviors and review any changed or missing cases. Never edit the old label to obtain a match. A revised scope needs its own review and cannot silently clear the old one.
3. **Separate the kinds of evidence.** A test can fail on the correct build. A passing test can belong to another build. Keep the run outcome, applicability and independent review in separate fields. Record all reasons for exclusion. Preserve failures until a reviewer resolves them with evidence. A missing tool blocks the affected run. A skipped assertion leaves the associated behavior unverified.
4. **Separate the decisions.** PatchProof schema 1 uses literal paths and operator declarations. Record its reported status as received. Decide local completeness from the actual evidence. An external report refresh is optional and outside this plan. Do not claim a new PatchProof result, hosted CI result, manual approval or release authority.

## Record format

Use a new private run ID under this change's `evidence/<run>/` only after approval. Keep temporary data outside the shared checkout. In the disposable clone allow only expected generated files such as the candidate's browser screenshots. Use project-relative display names. Preserve only redacted observations and digests.

| Record | Required content |
| --- | --- |
| `inputs.md`, `before.sha256`, `after.sha256` | Target, parents, tree, tested revision, platform, environment, tool versions and hashes, dependency locks, checkout rules, fixture pins, synthetic grant scope, input inventory and any drift. Prefix paths by platform. |
| `checks/<ID>.md` | Group, source task, requirement, original scope, replay version, platform, reviewer, run ID, exact command, exit, expected and observed results, counts, limits, cleanup and artifact links. Include every required subcase. |
| `controls.md` | Synthetic comparisons, expected classifications, observations and any mismatch. Never mix controls with real run results. |
| `review.md`, `artifacts.sha256` | Per-check disposition, four rollups, conflicts, owner, recovery, reviewer decision and separate sign-off state. Hash retained evidence after review, excluding the digest file itself. |

Use SHA-256 of raw bytes, two spaces, relative UTF-8 path and LF, ordered by path bytes. Keep separate attempts. Exclude outputs from the tested input set. Record any approved task mark separately from the immutable planning snapshot.

Example for D on the pilot: applicability `stale`, declared outcome `pass`, merge execution `not run`, independent review `pending`. A verified exact-merge disclosure instead yields `current`, `fail` and an open group. A check can pass only when all its required observations and cleanup are verified. Unresolved contradictory results block the group.

## Risks and recovery

Automatic promotion would conceal changed readers and fixture logic. Automatic refusal of all local work would obscure useful partial evidence. Preserve the unsupported rows and continue independent safe checks. Keep grants and browser profiles separate. If cleanup is uncertain, isolate the affected run, record the last known state and seek the operator's disposition before reuse.

Roll out as one advisory local review. To withdraw it, stop the replay, close owned listeners, revoke synthetic grants, verify cleanup and mark the record superseded with a reason. Preserve original records. No migration, rollback of application code or change to release policy follows.
