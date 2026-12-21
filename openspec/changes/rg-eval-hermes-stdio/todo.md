# Prompt C review record

- [x] Read the Principles section of the poteto-mode skill.
- [x] Phase A: Frame
- [x] Phase B: Design the workflow
- [x] Phase C: Run the loop
- [x] Confirm card 01 evidence, grants, conflicts, baseline and installed package metadata.
- [x] Review scope twice. First, reuse the existing server and help surfaces. Second, separate a safe preview, a direct SDK call and an authorized Hermes turn. Block live steps when their prerequisites are missing.
- [x] Draft one change with a proposed operator walkthrough, test matrix and task dependencies.
- [x] Obtain independent review, resolve findings and validate the change and tree.
- [x] Phase D: Keep the audit trail
- [x] Phase E: Verify and hand back

The lead owns only this proposal directory. One reviewer can inspect it independently while the lead checks the artifact paths, links and validation results. The [future implementation checklist](tasks.md) stays unchecked.

skip: No code, profile operations, grant creation, external orchestration, commits or PRs in this planning pass.

## Checkpoint

On 2026-12-21 the baseline was `initial-scaffolding` at `cc4dd04d3284f550206af38a1326a93bbb9369a3`. Card 01's nine planning files and six candidate inputs matched the [review record](../rg-eval-evidence-journey/review.sha256) and [input manifest](../rg-eval-evidence-journey/evidence/3.1/inputs.sha256). No grant carried forward. The [design](design.md) records installed metadata and official references. Runtime version, profile isolation, live SDK calls and genuine Hermes turns are NOT RUN. The scope here permits planning only.

The existing Windows launcher returned the expected three RAGFlow citations at lines 286, 68 and 94. The explicit identifier miss returned `insufficient_evidence` with no claims or evidence. Current query help and the Workspace guide have no connection preview. No product failure is inferred.

OpenSpec 2.4.1 ran offline with telemetry disabled. Baseline strict validation passed 28/28. The lead checked schema and artifact instructions in dependency order. Strict change validation and 29/29 tree items passed. G's 16 planning tests and sandbox passed with 178 requirements and 66 tasks. No RTM regeneration or task claim. Diff check passed with existing line-ending warnings. Removed the default schema file generated alongside the change. The pre-existing working edits matched their captured hashes.

A native engineering reviewer found a forward dependency on recovery tests and ambiguous cross-client fixture histories. Split S1 and S2, fixed the per-host pin and selection, and specified the example's output and failure contract. A fresh regression verifier confirmed the corrections and no remaining proposal blocker. Both reviewers used the same model family. No gstack skill was available. This review covers planning only.

## Approval identity

The [manifest](review.sha256) covers every planning file including hidden schema metadata and this note. Exclude the manifest itself and later `evidence/` only. Sort change-relative forward-slash paths by UTF-8 bytes. Feed each UTF-8 path, NUL, decimal byte length in ASCII, NUL and exact original bytes into one SHA-256 stream. Do not normalize line endings. Verify the file set, individual hashes and aggregate before application. Preserve the original manifest. For later recovery reverse only recorded task checkbox changes in memory and verify results independently.

First pending decision is approval for reversible offline tasks 1.1 through 1.3 and 2.1. Task 2.2 needs a fresh scoped grant and approved SDK environment. Profile use and model disclosure remain separate decisions. Stop on a material scope change.
