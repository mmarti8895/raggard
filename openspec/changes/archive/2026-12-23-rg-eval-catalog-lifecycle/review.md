# Review record for rg-eval-catalog-lifecycle

Prompt C only, 2026-12-22, Windows, Git base `f28be323a61b50005e941f2bcc07c5a419c79f6a` plus the uncommitted 02 archive, synchronized incremental indexing spec and README link. Proposed implementation status belongs to [tasks.md](tasks.md). No lifecycle feature is certified by this record.

## Reconcile the prerequisites

Both [01](../archive/2026-12-21-rg-eval-evidence-journey/evidence/results.md) and [02](../archive/2026-12-22-rg-eval-section-index/evidence/results.md) have their full added requirements in the main specs. Replaying the archived review records in manifest order, with completed task marks normalized to spaces only in memory, matched all 9 and 8 files respectively.

| Archive | Review aggregate SHA-256 | Recorded input manifest SHA-256 |
| --- | --- | --- |
| 01 | `69efe75a8637573b4d7b9deb8d9072438ed53931a5b915201eb83171b1cc71bf` | [Six inputs](../archive/2026-12-21-rg-eval-evidence-journey/evidence/3.1/inputs.sha256) · `19bb02ef3a48442485b78ba4bd4d5aaf92c9f06b1d7672ffe1f03531c6d1da65` |
| 02 | `f419b35445e8e402de2da15696751cf645d0b82484627c0e3887d3047f92e717` | [Forty inputs](../archive/2026-12-22-rg-eval-section-index/evidence/inputs.sha256) · `dda6fa86f59d5890b695ec1bb47e94c8c55577bc837c1a006cbe49670a5647f6` |

- 01 helper, test and lockfile match current bytes. Parity matches Git `9425d422ee`. The guides in that commit also include later client work. Reconstruct the historical versions in memory from `git show` with LF retained. Insert lines 13 through 20 of that commit's README after line 10 of `cc4dd04:README.md`. Insert lines 3 through 62 of its Nexus README after line 2 of `cc4dd04:nexus/README.md`. Both reconstructed SHA-256 values match the archived manifest. No guide was replaced.
- 02 has 39 exact matches after remapping the old change prefix to the dated archive. The remaining Nexus README matches Git `f28be323`. The working copy only adjusts the link to the archived walkthrough. Reuse the evidence, never its former permissions.
- Five active changes at intake concerned Hermes stdio and Phase 0 foundation, dependencies, platform and runtime. Their delta paths are disjoint from these two. Recheck before Prompt D. Stop for review if overlapping work or a changed contract invalidates this plan.

## Existing behavior checked

The lead ran these commands from the repository root using Python 3.12.10 in the existing virtual environment, Node 24.14.0 and Git 2.53.0.windows.1. The existing tests used disposable synthetic data and local evaluation processes.

~~~powershell
node --test nexus/tests/sources.test.mjs nexus/tests/connected.test.mjs nexus/tests/cli-search.test.mjs nexus/tests/evidence-journey.test.mjs
npm.cmd --offline --prefix nexus run parity -- --evidence-agents
.\raggard.cmd sources --help
~~~

The first command passed 71 tests, zero skips and exit 0. The second exited 0 with 58 comparisons (25 + 4 + 16 + 1 + 6 + 6), both native Windows launchers, HTTP, Python and MCP. The original pin `0f078b04f53d11cd9b3250b3fb01dac54f7006b2` returned line 2, bytes [11,25). The long fixture `bf81d1ba77236c48f41e500ecc6019669952d182` returned Finalmarker on line 1,001, bytes [13993,14005), across withdrawal and restart. Zero temporary parity roots remained. The third command returned the expected “Unknown command” and exit 2. This establishes the current CLI gap.

No fresh browser, Linux, full coverage or new feature acceptance run in C. The agent-only replay avoids overwriting earlier browser captures. [02's captures](../archive/2026-12-22-rg-eval-section-index/evidence/results.md) are prior evidence. The [interaction sketch](interfaces.md) requires real browser verification in D. No separate gstack review skill was available. Independent native Codex reviews were read-only. No external orchestration or skill scripts ran.

## Review disposition

| Reviewer | Finding | Resolution and check |
| --- | --- | --- |
| Architecture | Ordinary publication preserves existing grants. Saved selections omit include rules. | Explicit compare and retire actions, fresh literal selection, unchanged publisher. C3 and C5. |
| Security | Relative grants can retarget after a move. A directory guard cannot prove the existing files are private. | Require absolute publisher Git shape, verified private parent and file access before and after movement, manual fallback. C4. |
| Engineering | An old process compares original bytes. Identical restoration can revive it. Empty comparison differs from failed publication. | Exclusive operator precondition, separate output and no old-path reuse. Test reappearance and empty vs invalid. C3 to C5. |
| Security and UX | Reset or retry can reuse a digest. Preview prunes before confirmation. | Guard success and failure by operation identity. Warn before preview, match current review before enabling confirmation, restore focus to the pairing input on expiry. W1 to W3. |
| Fresh regression | Full Git roots would expose the excluded marker. The launcher cannot select an alternative principal. | Separate root fixture, scoped prebuilt browser, absolute retirement paths, publisher-generated IDs and default principal only. P and C4. |

## Authority and traceability

Review [the architecture](../../../ARCHITECTURE.md), [security rules](../../../SECURITY.md), [definition of done](../../../DEFINITION_OF_DONE.md), [development plan](../../../DEVELOPMENT_PLAN.md), [RTM](../../../docs/traceability/RTM.md), [backlog](../../../tasks/backlog.yaml), [dependencies](../../../tasks/dependencies.yaml) and [status](../../../tasks/STATUS.md) before execution. This local plan neither edits the global graph nor supersedes approved requirements.

- [Core requirements](../../../PRD.md) FR-01/03/08 and [resource integration](../../../docs/requirements/resource-integration/PRD.md) RIH-01/05/06 govern scoped access, withdrawal before refresh, evidence, operator review and health. FR-02/04/09 and RIH-04 constrain refresh, ranking, adapters and retry. See the [task matrix](verification.md).
- [CW-01/04/06](../../../docs/requirements/context-workspace/PRD.md) and [the existing roadmap](../../../docs/requirements/context-workspace/ROADMAP.md) constrain import, redaction, withdrawal and authorized retrieval. Preserve [onboarding](../../specs/nexus-repository-onboarding/spec.md), [privacy](../../specs/nexus-cw-privacy/spec.md), [agent evaluation](../../specs/nexus-agent-eval/spec.md) and [repository search](../../specs/nexus-repository-search/spec.md).
- Use [ADR 0003](../../../docs/adr/0003-authority-and-context.md), [0006](../../../docs/adr/0006-persistence-and-recovery.md), [0013](../../../docs/adr/0013-local-workspace-evaluation.md), [0014](../../../docs/adr/0014-phase-zero-tracks.md) and [interface](../../../docs/contracts/interfaces.md) and [connector](../../../docs/contracts/connectors.md) guidance within their recorded status. Proposed decisions grant no authority. [Release holds](../../../docs/phase0/PRODUCTION_READINESS.md), [security decisions](../../../docs/phase0/SECURITY_REMEDIATION.md) and [verification gates](../../../docs/phase0/VERIFICATION_MATRIX.md) remain unchanged.

Prompt D requires explicit acceptance of the proposed operator CLI, paired progress opt-in and scoped test-only filesystem changes. Approve only synthetic private fixtures, independent grants, separately authorized mixed live-file controls, controlled test interruptions, read-only local permission checks, paired loopback and existing test tools. Existing permissions cannot be changed. New synthetic private destinations may use existing protection mechanisms. No schema migration, new runtime, dependency, security exception, persistent registration or production access. A stronger shared-writer guarantee, authenticated multi-user identity, new connector, additional host rights or a changed public contract needs a separate decision.

## Validation and approval digest

Run `$env:OPENSPEC_TELEMETRY='0'` and `$env:DO_NOT_TRACK='1'`. Replace `openspec` in the [verification commands](verification.md) with `npm.cmd exec --offline --yes=false --package=@fission-ai/openspec@2.4.1 -- openspec`. OpenSpec 2.4.1 reported 28/28 strict baseline items and 29/29 with this change. Strict change validation passed. Schema is spec-driven. Ten tasks are pending. The CLI's generated project default was removed to preserve the original workspace. Recheck the strict gates after every revision.

[review.sha256](review.sha256) records each file digest and the aggregate. Include every regular file below the change root except the manifest itself and the future `evidence/` directory. Reject unexpected files and links. Sort relative paths using slash separators in ascending UTF-8 byte order. For each, feed UTF-8 path, one zero byte, ASCII decimal byte length, one zero byte, then the exact raw file bytes to a single SHA-256 stream. No trailing separator or line-ending conversion. Check individual hashes too. Freeze the review record. Before first implementation verify raw inputs unchanged. For later recovery normalize only task completion marks in memory against the original and verify new execution evidence separately.
