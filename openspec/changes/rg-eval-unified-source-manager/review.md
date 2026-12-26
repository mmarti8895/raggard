# Review and approval boundaries

Prompt C, local evaluation, 2026-12-23. Initial worktree clean at `bb3a7a8a9e8e8aff50cfdea0ba3fcc06ff218719`. Only this change directory belongs to the proposal. No approval is implied by schema readiness.

## Reconciled prerequisites

Recomputed the planning records from the listed raw paths, restoring completed task marks to unchecked in memory only. All six matched. The last row uses the reviewed amended plan in `evidence/2.1-amendment/proposed.sha256`. Observations in this table are historical implementation evidence, not new product tests.

| Change and evidence | Planning files / tasks done | What can be reused |
|---|---|---|
| [Evidence journey](../archive/2026-12-21-rg-eval-evidence-journey/evidence/results.md) | 9 / 10 of 10 | Actual launcher, independent browser and agent observations, denied selection and recovery. Preserve parity. |
| [Section index](../archive/2026-12-22-rg-eval-section-index/evidence/results.md) | 8 / 7 of 7 | Bounded section coverage, citation and recovery checks. Existing index and local-first delivery remain in force. |
| [Catalog lifecycle](../archive/2026-12-23-rg-eval-catalog-lifecycle/evidence/results.md) | 11 / 10 of 10 | Recorded 385 tests and 100% coverage. Paired preview, progress, withdrawal and grant retirement are operator actions. |
| [Folder collection](../archive/2026-12-23-rg-eval-folder-collection/evidence/results.md) | 10 / 10 of 10 | Recorded 426 tests at 100% and Chromium proof of the named collection. Preserve identity, child citations and suspension. |
| [PostgreSQL source](../rg-eval-postgresql-source/evidence/results.md) | 10 / 11 of 14 | Offline fixture and UI only. No live reader, A/L approval or live workflow inferred. |
| [PostgreSQL authority](../rg-eval-postgresql-authority/evidence/2.1-q1-offline/decision.md) | 10 / 4 of 8 | Offline supervisor lacks authenticated operational custody. PA01 remains blocked. No qualification work here. |

Checked each raw entry in [source](../rg-eval-postgresql-source/evidence/inputs.sha256) (281, SHA-256 `452a38c87530e637534e52a6263b88955142195e07d03e6f7f7a979502b48493`) and [authority](../rg-eval-postgresql-authority/evidence/2.1-q1-offline/inputs.sha256) (359, SHA-256 `567d1b09e5b9370f9fa0e3d4b78ba16c144d0492ea274dea9e1c90523500b5e9`). For each, resolve 54 moved catalog and folder entries under the dated 2026-12-23 archive. Undo only the corresponding catalog interfaces link in nexus/README.md in memory. Read the two historical main spec blobs with `git cat-file blob` at `27b75a02bec3e01b6e14119c41c9bb2c1f8ac223`. Verified today's local-cli and nexus-cw-sources equal those originals plus the exact archived additions (3/11 and 2/6 requirements/scenarios), and nexus-folder-collection matches its delta (6/17) with the main heading. No file restoration or prior evidence edits.

The seven other active changes are the two PostgreSQL changes, held Hermes work and four Phase 0 tracks. No duplicate delta. Check again before implementation. Serialize any shared workspace changes and rebase for explicit review if assumptions or contracts change. Keep [RTM](../../../docs/traceability/RTM.md), [backlog](../../../tasks/backlog.yaml), [dependencies](../../../tasks/dependencies.yaml), [status](../../../tasks/STATUS.md), approved specs and [security holds](../../../docs/phase0/SECURITY_REMEDIATION.md) intact. No production edge or distribution claim.

## Independent native review

| Review | Finding | Resolution for implementation |
|---|---|---|
| Architecture | Paired root kinds unknown initially. A new source could accidentally clear Only. | Keep joint review separate and filter by stable identity before ranking. SM06, SM08–09. |
| Engineering | One-file append, name truncation and global dialog teardown cannot safely handle a batch. | Local event handling, explicit correction, inspected snapshot fidelity, one staged commit and combined checks. SM01–05. |
| Security | Preview can prune before confirmation. Refresh suspends at selection. Same-revision late events can escape. | Separate warned operations, identity checks on every callback, server-enforced grants and isolation negatives. SM04–06, SM09. |
| UX | Arrow changes can destroy drafts, old focus and live notice sit outside the active flow, “20 sources” is ambiguous. | Warn before switching or replacing, title first, local status, unique row names, focus fallback and precise slot counts. SM01, SM07. |
| Regression | Ordinary deselection preserves authorized history while folder deselection clears answers. Missing file sizes could fake race coverage. | Split assertions, ensure reads really start, exercise palette and migrate old invalid Save checks alongside the UI. SM02, SM06, SM08. |

The first three reviews examined existing code and constraints. UX and regression reviewed proposal artifacts. These are planning reviews, with native reviewers in place of unavailable separate gstack tooling. Implementation needs new reviews of actual code and browser evidence. The lead owns shared files, integration and verification. Assign disjoint changes only, at most four concurrent agents including lead. Reviews are read-only.

## Permissions

- Approve group 1 separately by digest to deliver the standalone chooser. Limit implementation to `nexus/app.mjs`, `app.css`, new `source-manager.mjs`, `server.mjs` for that exact static asset, `nexus/tests/` targets in group 1, root and Nexus READMEs, local traceability, task marks and evidence. Existing index markup, engine, policy and collection logic remain the baseline. Existing tools, local synthetic fixtures, separate test grants, actual Chromium, existing Windows and Linux launchers, loopback tests and test-owned cleanup suffice. This includes reviewing new loose-file batch bounds and the extra static path. No public API change.
- Groups 2 and 3 require later approval of their scoped UI and tests. Group 3 also maps the same static asset in the paired server. Recheck active PostgreSQL work before any paired edits. Existing fixture-only tests may run as regression controls.
- Separately approve new operations, persistent formats, security changes, grants beyond the test fixtures, new parser dependencies, downloads or infrastructure. Per-root Git preview would require a nonmutating scoped contract. Inline database review needs safe server-side discard. Live database, websites and persistence are separate decisions. No such work is needed for local Add.

## Planning integrity

Freeze the exact nine files including .openspec.yaml, this review, proposal, design, interaction, verification, tasks, todo and the one delta. Exclude only review.sha256 itself and the evidence directory. Reject links, duplicate paths and extra or missing inputs. Preserve LF. Sort change-relative slash paths by UTF-8 bytes. Record each SHA-256 and two spaces before its path. For the final aggregate concatenate each UTF-8 path, NUL, ASCII decimal byte length, NUL and original bytes without extra separators. Hash that stream with SHA-256. Verify before implementation. During later recovery normalize only completed task checkboxes in memory and verify candidate evidence separately. Changing planning text requires new review.

From the root in PowerShell with the installed offline CLI run

~~~powershell
$env:OPENSPEC_TELEMETRY = '0'
$env:DO_NOT_TRACK = '1'
function Invoke-LocalSpec { npm.cmd exec --offline --yes=false --package=@fission-ai/openspec@2.4.1 -- openspec @args }
$id = 'rg-eval-unified-source-manager'
Invoke-LocalSpec status --change $id --json
Invoke-LocalSpec instructions apply --change $id --json
Invoke-LocalSpec validate $id --strict
Invoke-LocalSpec validate --all --strict
~~~

See [execution record](evidence/results.md) for actual Prompt C checks and [the next prompt](evidence/next.md) for the proposed first approval.
