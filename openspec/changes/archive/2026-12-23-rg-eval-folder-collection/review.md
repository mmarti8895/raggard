# Review record for rg-eval-folder-collection

Prompt C only, 2026-12-22. Base `f28be323a61b50005e941f2bcc07c5a419c79f6a` plus the existing local lifecycle edits, section-index archive move and synchronized main requirement. Only this proposal directory is new. No lifecycle approval, live grant or prior download authorization carries forward.

## Reconcile the local scope

- Recomputed SHA-256 of [the lifecycle manifest](../rg-eval-catalog-lifecycle/evidence/inputs.sha256) as `153c4b0389265617f9ab915fc802d9444400122cbce3cb5349e5c8de6a42c917`. Verified every listed file against raw working bytes, 181 unique sorted paths including seven screenshots. The [original planning seal](../rg-eval-catalog-lifecycle/review.sha256) still matches `17919311450dd5e58b87a33a424ced06991d2f5042ee809bf8c615ff2a9626ef` after normalizing only completed task marks in memory. All ten are complete.
- [Recorded lifecycle evidence](../rg-eval-catalog-lifecycle/evidence/results.md) includes 385 tests at 100% line, branch and function coverage, 66 Windows and 63 Linux comparisons, browser review and a prior temporary checkout cleanup restriction. Those are prior observations. This plan neither reran the entire suite nor changed those worktrees.
- [Archived roadmap](../archive/2026-12-22-rg-eval-section-index/roadmap.md) row 3 follows the two completed evaluation journeys and lifecycle. At intake six active changes included lifecycle, Hermes stdio and four Phase 0 changes. None owns `nexus-folder-collection`. No delta edits to [tab import](../../specs/nexus-cw-import/spec.md), [privacy](../../specs/nexus-cw-privacy/spec.md), [paired sources](../../specs/nexus-cw-sources/spec.md), [retrieval](../../specs/nexus-cw-retrieval/spec.md), [CLI](../../specs/local-cli/spec.md) or [agent evaluation](../../specs/nexus-agent-eval/spec.md). Serialize edits to shared tests and READMEs. If lifecycle moves or any candidate input changes, reconcile the recorded mapping and authority before implementation.
- [Core](../../../PRD.md), [resource integration](../../../docs/requirements/resource-integration/PRD.md) and [workspace requirements](../../../docs/requirements/context-workspace/PRD.md) govern the [matrix](verification.md). Keep the [architecture](../../../ARCHITECTURE.md), [development plan](../../../DEVELOPMENT_PLAN.md), [security policy](../../../SECURITY.md), [definition of done](../../../DEFINITION_OF_DONE.md), [authority](../../../docs/adr/0003-authority-and-context.md), [recovery](../../../docs/adr/0006-persistence-and-recovery.md) and [interface contracts](../../../docs/contracts/interfaces.md). The [workspace roadmap](../../../docs/requirements/context-workspace/ROADMAP.md) and proposed [ADR 0013](../../../docs/adr/0013-local-workspace-evaluation.md) explain evaluation scope. Neither grants production authority.
- Leave the [RTM](../../../docs/traceability/RTM.md), [backlog](../../../tasks/backlog.yaml), [dependency graph](../../../tasks/dependencies.yaml) and [status](../../../tasks/STATUS.md) intact. [Phase 0 readiness](../../../docs/phase0/PRODUCTION_READINESS.md) remains blocked. Preserve the [security holds](../../../docs/phase0/SECURITY_REMEDIATION.md) and [verification gates](../../../docs/phase0/VERIFICATION_MATRIX.md). No production readiness or release claim.

First plan review. Distinguish browser-only import from grants, connected filesystem scanning and production registration. Reuse the current tab rather than copy the paired service.

Second plan review. Preserve stored versus enabled limits, pin exact byte offsets, require explicit approval, close stale views and withhold a partial group even under a smaller Studio limit. Keep the [decision trail](decisions.tsv) and [planning checklist](todo.md) separate from [implementation status](tasks.md).

## Observations from this checkout

Windows Node 24.14.0 and installed Chromium 148.0.7778.96. The following command passed 9/9 tests with zero skips. It exercised real synthetic Git and folder batches over a paired loopback workspace, refresh cancellation, stale rejection, legacy progress, opt-in review, expiry, single-file import and capacity. No new folder function was implemented or tested as working.

~~~powershell
node --test --test-name-pattern='^paired source review|^workspace OpenAPI|^confirm all Git|^cancel refresh|^later batch drift|^local documents|^admission and individual|^save preserves' nexus/tests/sources.test.mjs nexus/tests/dom.test.mjs
~~~

In a fresh Chromium context against [the static server](../../../nexus/server.mjs) on a random loopback port, used Ctrl+K, Add source and `#file` with synthetic brief.md containing “The kestrel arrives in April.” Saved, searched kestrel and opened the matching citation. Zero requests after opening the dialog. The native input had the directory property available, no directory attribute and multiple false. The current gap is reproducible. This probe did not select a folder or establish native chooser behavior. Browser and listener closed.

Independent native Codex reviews were read-only. No installed gstack equivalent was available. Architecture flagged the Studio prefix and distinct host policy. Security required rejecting visible ignore markers, excluding private children and preventing stale disclosure. UX required one group across the panel, counts and palette, explicit failure feedback and connected focus targets. Engineering independently reproduced the disabled-group loophole, verified the example hashes, five passages and both byte ranges, and requested serialized cancellation and ordinary-name compatibility. Regression independently verified five passages, both original byte slices and the refreshed hits with the existing engine. It added controls for two collections with equal bytes, zero reuse after interruption and a marker absent from the independent agent fixture. The design and planned checks incorporate these results. Folder UX and accessibility remain live verification work for D.

## Planning integrity

On Windows the direct planning self-test exited 1 with four PRD and snapshot mismatches. Git reported LF in the index and CRLF on disk for all four. The existing [planning input list](../../../scripts/sandbox.py) prescribes LF bytes. The following PowerShell replay passed all nine rejection checks and the 178-requirement, 67-task graph using the unmodified verifier and 24 verified inputs. It starts no sandbox and deletes only its temporary copy. Use the appropriate independently reviewed baseline if the repository advances.

~~~powershell
@'
from pathlib import Path
import runpy, subprocess, sys, tempfile
inputs = runpy.run_path('scripts/sandbox.py')['INPUTS']
with tempfile.TemporaryDirectory(prefix='rg-folder-plan-') as tmp:
    for name in inputs:
        path = Path(tmp) / name
        path.parent.mkdir(parents=True, exist_ok=True)
        data = Path(name).read_bytes().replace(b'\r\n', b'\n')
        assert data == subprocess.check_output(['git', 'show', 'HEAD:' + name]), name
        path.write_bytes(data)
    subprocess.run([sys.executable, '-I', '-B', '-X', 'utf8', 'scripts/verify_planning.py', '--root', tmp, '--self-test'], check=True, timeout=30)
assert not Path(tmp).exists()
print(len(inputs), 'LF inputs matched HEAD, temporary copy removed')
'@ | python -I -B -
if ($LASTEXITCODE) { throw 'Planning verification failed' }
~~~

OpenSpec 2.4.1 was already cached. The Windows prefix below uses no installation. Prompt C inspected help, schemas, list, status and instructions for each artifact and used `new change rg-eval-folder-collection --schema spec-driven` once. Baseline strict validation passed 29/29. After creation the change and 30/30 items passed strict validation. Recheck after any revision.

~~~powershell
$env:OPENSPEC_TELEMETRY = '0'
$env:DO_NOT_TRACK = '1'
function Invoke-LocalSpec { npm.cmd exec --offline --yes=false --package=@fission-ai/openspec@2.4.1 -- openspec @args }
Invoke-LocalSpec status --change rg-eval-folder-collection --json
Invoke-LocalSpec validate rg-eval-folder-collection --strict
Invoke-LocalSpec validate --all --strict
~~~

## Review and authorization

Approve only this local evaluation scope before Prompt D. Requested decisions are the bounded tab-only workflow, in-memory grouping, conservative browser exclusions, in-tab count reuse, suspension on refresh, documented new input ceilings and one exact static module entry under unchanged delivery controls. Authorize only reversible repository edits, synthetic directories, existing local tools, loopback tests, independent disposable browser and agent fixtures, controlled test interruptions, screenshots and cleanup. Decline implementation on unexplained planning drift. Separate decisions are required for a persisted index, durable identity, different public contract, additional asset or CSP access beyond this reviewed helper, security changes, extra permissions, new dependencies, external traffic, host changes or private data. No separate runtime dependency is proposed.

Before D verify [review.sha256](review.sha256) and all planning files. Exclude the manifest itself and future evidence/ only. Reject links, missing or extra files. Sort slash-separated relative paths by UTF-8 bytes. For each file hash its exact bytes independently. For the aggregate feed the UTF-8 path, one NUL, ASCII decimal byte count, one NUL and raw file bytes into one SHA-256 stream, with no other separators or newline conversion. The aggregate appears in the final manifest line. Freeze the record. For later recovery normalize only completed marks in tasks.md to the original unchecked form in memory. Verify implementation evidence separately.
