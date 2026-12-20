# Run the local context workspace plan

Start with one README. Import it, ask about a command and follow the answer to its source. Keep that path working with the network off. Add a second path for approved repositories and folders, then join it with real local model chat.

**Current checkpoint.** L1 through L10 passed local evaluation, covering 40 of 40 OpenSpec tasks. See the [joint session evidence](../../../openspec/changes/archive/2026-12-20-nexus-cw-journey/verification.md) and [execution status](../../../tasks/STATUS.md). The platform, provider, credential, privacy and release reviews remain with their production owners.

## How to read this

Each row is a separately reviewable change. The linked OpenSpec tasks are the execution checklists. The [backlog](../../../tasks/backlog.yaml) records prerequisites and component ownership. The [production order](PRD.md#delivery-order) and all its release conditions still apply to full acceptance. See [ADR 0013](../../adr/0013-local-workspace-evaluation.md).

| Order | OpenSpec change | Needs verified evidence from | Outcome |
|---|---|---|---|
| L1 | [nexus-cw-import](../../../openspec/changes/archive/2026-12-19-nexus-cw-import/tasks.md) | Architecture accepted | Import a file and open its citation |
| L2 | [nexus-cw-privacy](../../../openspec/changes/archive/2026-12-19-nexus-cw-privacy/tasks.md) | Architecture accepted | Enforce local privacy settings and withdrawal |
| L3 | [nexus-cw-packing](../../../openspec/changes/archive/2026-12-19-nexus-cw-packing/tasks.md) | Architecture accepted | Pack compact evidence without corrupting originals |
| L4 | [nexus-cw-retrieval](../../../openspec/changes/archive/2026-12-19-nexus-cw-retrieval/tasks.md) | Architecture accepted | Find supporting lines across local catalogs |
| L5 | [nexus-cw-bridge](../../../openspec/changes/archive/2026-12-20-nexus-cw-bridge/tasks.md) | [L2](#privacy) | Connect an opt-in local workspace to the engine |
| L6 | [nexus-cw-sources](../../../openspec/changes/archive/2026-12-20-nexus-cw-sources/tasks.md) | [L5](#bridge) | Search a whole Git tree and a local folder |
| L7 | [nexus-cw-models](../../../openspec/changes/archive/2026-12-20-nexus-cw-models/tasks.md) | [L5](#bridge) | Test and disconnect a local chat model |
| L8 | [nexus-cw-budget](../../../openspec/changes/archive/2026-12-19-nexus-cw-budget/tasks.md) | [L3](#packing) | Show the budget before a turn |
| L9 | [nexus-cw-chat](../../../openspec/changes/archive/2026-12-20-nexus-cw-chat/tasks.md) | [L1](#import), [L4](#retrieval), [L7](#models), [L8](#budget) | Ask a local model and check its evidence |
| L10 | [nexus-cw-journey](../../../openspec/changes/archive/2026-12-20-nexus-cw-journey/tasks.md) | [L9](#chat), [L6](#sources) | Verify the complete local workspace |

L1 is the first user-visible fix. L2, L3 and L4 can start independently on fixtures using the current Nexus tools. L8 can run with a deterministic counter after L3. Prioritize L5 and L6 for model-free repository search. If the generator is unavailable, keep these paths moving. If folder access is delayed, L9 still delivers single-file chat. Only L10 needs both.

## Program checklist

### Arm the program

- [ ] Confirm the operator has approved the chosen scope. Check [current status](../../../tasks/STATUS.md), verify prerequisite evidence and claim the task before editing. A ready OpenSpec schema alone grants no permission.
- [ ] Read the [workspace PRD](PRD.md), SECURITY.md, AGENTS.md and the selected change's proposal, design, specs and tasks. Use Codex with Poteto Mode and the installed autopilot-stack guidance for ordered reviews. The operator retains merge authority.
- [ ] Inspect the next active change from the project root. Replace its name below to inspect another active row.

```powershell
python -I -B scripts/sandbox.py
openspec status --change nexus-cw-journey --json
openspec instructions apply --change nexus-cw-journey --json
```

Follow the [two-source guide](../../../nexus/README.md#first-session-with-two-sources) to reproduce the last session. To rerun the automated checks, omit `--manual` and run `npm run parity` from nexus after the session ends.

### Spawn owners

- [ ] Give each active change one owner. Keep at most four concurrent implementation agents in separate worktrees. Serialize edits to shared engine, UI, tests and documentation. Retest on the combined head.
- [ ] Start dependent work only against recorded, reviewed prerequisite revisions. Use the table above to decide what can proceed. Recheck evidence after prerequisite changes.

### PR mechanics, for every PR

- [ ] Use the existing GitHub review flow targeting develop. Describe the change, checks, measured coverage, limitations and documentation. Do not merge, archive, publish or deploy automatically.
- [ ] Before a commit, check scope, remove incidental edits and review the diff for correctness and readability. Keep verification evidence under the relevant change.

### Verdict and merge, for every PR

- [ ] Resolve independent review and repeat affected checks after any fix. Record the exact revision and disposition. Hold interaction changes for owner review of before/after screenshots and a short recording. A publication or release needs separate authorization.

### Boot recipe, for every live lane

Follow [Nexus prerequisites](../../../nexus/README.md#verify) with Node 24+, Git, Python and Chromium. From the root, run `npm --prefix nexus start` for the local static UI on 127.0.0.1:8766. Stop it with Ctrl+C. The browser suite launches its own ephemeral loopback server. L5 must supply and document the separate connected launcher before any connected test claims success. Keep offline mode available throughout.

## Review

Apply this checklist separately to every change. Tests alone are not sufficient verification. A PR is verified only when its unit, live, and perf boxes are all checked.

- [ ] **Unit.** Retain the failing case, fix it and run the commands in tasks.md. Require 100% changed-code coverage and relevant type, lint and build checks. Exercise the new behavior in the actual test commands. Existing green suites alone cannot pass a new scenario.
- [ ] **Live.** Use the ten checks below on the real head. Use Playwright through `npm --prefix nexus run browser` and the named per-change probe. Extend those tests as needed. For engine-only work, pair the unchanged UI regression with an actual engine or transport trace. Never represent a fixture or intercepted response as shipped behavior.
- [ ] **Performance.** Record the metric named for each change locally. Measure the develop baseline first. Alternate five baseline and head runs with the same machine, approved corpus and model. Report median, worst case and failures. Preserve existing deadlines and input bounds. Investigate regressions and retest against applicable limits. For a new flow, record baseline absence and time the added work separately. Never compare unlike runs.
- [ ] **Review gate.** Independently verify the results against CW-08. Record omissions and leave unverified tasks open. A local pass cannot satisfy a production acceptance test.

Save sanitized captures under the change's evidence directory. Prefix each filename with revision and viewport. Pair each with a redacted assertion or trace. Record fixture, browser, commands, connection type and observed outcome in verification.md. Keep credentials and private sources out of all evidence.

| Check | Capture | Pass condition |
|---|---|---|
| Regression against develop | regression.png | Repeat the same query. Preserve existing permitted evidence or document a missing baseline and prove the new result. |
| Desktop | desktop.png | Complete the row's live action at 1440×900 and inspect its result. |
| Tablet | tablet.png | Repeat at 820×1024 without hidden controls. |
| Phone | phone.png | Repeat at 390×844 without horizontal overflow. |
| Keyboard | focus.png | Operate without a pointer, with visible focus and predictable return. |
| Accessibility | labels.png | Check contrast, names and announced status with automation and manual inspection. |
| Empty state | empty.png | No sources or missing capability yields useful guidance and no invented metrics. |
| Denial | denied.png | A restricted or withdrawn fixture reveals no protected content. |
| Interruption | stopped.png | Cancel or dismiss safely. No stale result appears. |
| Recovery | retry.png | Repair the failed condition, refine the UI where needed and repeat the critical action successfully. |

<a id="import"></a>

## Import a file and open its citation (L1)

**Prerequisite** RG-GATE-ARCH is recorded as complete. [RG-EVAL-CW-IMPORT](../../../openspec/changes/archive/2026-12-19-nexus-cw-import/design.md) covers CW-02, CW-08.

- [ ] Follow the [file scope](../../../openspec/changes/archive/2026-12-19-nexus-cw-import/proposal.md#impact) and [build steps](../../../openspec/changes/archive/2026-12-19-nexus-cw-import/tasks.md). Use existing evaluation interfaces and dependencies. Seek approval before any new API, credential flow, stored schema or dependency.
- [ ] **Unit and outcome.** Verify all [three scenarios](../../../openspec/changes/archive/2026-12-19-nexus-cw-import/specs/nexus-cw-import/spec.md). The preview shows 600 of 1,000 passages and 400 left, saving succeeds and the Pixel7 search opens the exact command in that README.
- [ ] **Live.** Replay the two-file trial with the shipped assets and no response interception. Exercise an overflow and retry, then search and open the citation.
- [ ] **Performance and review.** Measure save to searchable result. Complete the [review checklist](#review).

<a id="privacy"></a>

## Enforce local privacy settings and withdrawal (L2)

**Prerequisite** RG-GATE-ARCH is recorded as complete. [RG-EVAL-CW-PRIVACY](../../../openspec/changes/archive/2026-12-19-nexus-cw-privacy/design.md) covers CW-04, CW-08.

- [ ] Follow the [file scope](../../../openspec/changes/archive/2026-12-19-nexus-cw-privacy/proposal.md#impact) and [build steps](../../../openspec/changes/archive/2026-12-19-nexus-cw-privacy/tasks.md). Use existing evaluation interfaces and dependencies. Seek approval before any new API, credential flow, stored schema or dependency.
- [ ] **Unit and outcome.** Verify all [three scenarios](../../../openspec/changes/archive/2026-12-19-nexus-cw-privacy/specs/nexus-cw-privacy/spec.md). Ignored content never reaches the parser, the preview and search show only masked values, and the sibling remains searchable.
- [ ] **Live.** Use synthetic files in the live browser. Tighten a rule after a synchronous search, withdraw a source and reopen an earlier run. Test the pending-delivery race with a controlled unit fixture and repeat it live in L5. Verify permitted sibling access.
- [ ] **Performance and review.** Measure policy save to stale result removal. Complete the [review checklist](#review).

<a id="packing"></a>

## Pack compact evidence without corrupting originals (L3)

**Prerequisite** RG-GATE-ARCH is recorded as complete. [RG-EVAL-CW-PACKING](../../../openspec/changes/archive/2026-12-19-nexus-cw-packing/design.md) covers CW-02, CW-08.

- [ ] Follow the [file scope](../../../openspec/changes/archive/2026-12-19-nexus-cw-packing/proposal.md#impact) and [build steps](../../../openspec/changes/archive/2026-12-19-nexus-cw-packing/tasks.md). Use existing evaluation interfaces and dependencies. Seek approval before any new API, credential flow, stored schema or dependency.
- [ ] **Unit and outcome.** Verify all [three scenarios](../../../openspec/changes/archive/2026-12-19-nexus-cw-packing/specs/nexus-cw-packing/spec.md). Every short ID resolves to the correct original byte span and version, commands and values survive exactly and duplicate metadata occurs once.
- [ ] **Live.** Run the serializer over the same permitted source as a real Nexus query. Match the digest and byte ranges to the agent query result and the visible excerpt to the browser inspector. Retain a sanitized trace.
- [ ] **Performance and review.** Measure projection time and serialized input size. Complete the [review checklist](#review).

<a id="retrieval"></a>

## Find supporting lines across local catalogs (L4)

**Prerequisite** RG-GATE-ARCH is recorded as complete. [RG-EVAL-CW-RETRIEVAL](../../../openspec/changes/archive/2026-12-19-nexus-cw-retrieval/design.md) covers CW-06, CW-08.

- [ ] Follow the [file scope](../../../openspec/changes/archive/2026-12-19-nexus-cw-retrieval/proposal.md#impact) and [build steps](../../../openspec/changes/archive/2026-12-19-nexus-cw-retrieval/tasks.md). Use existing evaluation interfaces and dependencies. Seek approval before any new API, credential flow, stored schema or dependency.
- [ ] **Unit and outcome.** Verify all [three scenarios](../../../openspec/changes/archive/2026-12-19-nexus-cw-retrieval/specs/nexus-cw-retrieval/spec.md). The proposed selection returns the FR-04 statement at PRD.md line 107 among the first three, with original provenance and no query-specific special case.
- [ ] **Live.** Run the pinned questions through actual local adapters. Inspect source lines, rankings and denial after withdrawal. Compare equivalent transport evidence and report unavailable model metrics.
- [ ] **Performance and review.** Measure query to verified top-three support. Complete the [review checklist](#review).

<a id="bridge"></a>

## Connect an opt-in local workspace to the engine (L5)

**Depends on** [L2](#privacy). [RG-EVAL-CW-BRIDGE](../../../openspec/changes/archive/2026-12-20-nexus-cw-bridge/design.md) covers CW-04, CW-06, CW-08.

- [ ] Follow the [file scope](../../../openspec/changes/archive/2026-12-20-nexus-cw-bridge/proposal.md#impact) and [build steps](../../../openspec/changes/archive/2026-12-20-nexus-cw-bridge/tasks.md). Obtain explicit approval for the separate local interface, session and authorization design before adding routes or changing contracts.
- [ ] **Unit and outcome.** Verify all [three scenarios](../../../openspec/changes/archive/2026-12-20-nexus-cw-bridge/specs/nexus-cw-bridge/spec.md). A same-origin session can search the pinned fixture and inspect an authorized citation without providing paths or agent credentials.
- [ ] **Live.** Start all three surfaces independently. Exercise an approved browser query, session expiry and a live policy change before delivery. Confirm agent parity and the static UI still works with the new launcher stopped.
- [ ] **Performance and review.** Measure same-origin request to checked citation. Complete the [review checklist](#review).

<a id="sources"></a>

## Search a whole Git tree and a local folder (L6)

**Depends on** [L5](#bridge). [RG-EVAL-CW-SOURCES](../../../openspec/changes/archive/2026-12-20-nexus-cw-sources/design.md) covers CW-01, CW-04, CW-06, CW-08.

- [x] Follow the [file scope](../../../openspec/changes/archive/2026-12-20-nexus-cw-sources/proposal.md#impact) and [build steps](../../../openspec/changes/archive/2026-12-20-nexus-cw-sources/tasks.md). Obtain owner approval for the connector scope, any new grant or index layout and local API changes before implementation.
- [x] **Unit and outcome.** Verify all [three scenarios](../../../openspec/changes/archive/2026-12-20-nexus-cw-sources/specs/nexus-cw-sources/spec.md). Counts reconcile, every exclusion has a safe reason and a unique term in the last eligible file of each fixture opens at the correct version and line.
- [x] **Live.** Use a temporary real Git checkout and a separate folder. Search the last file, inspect its location, change and withdraw files and reopen a saved citation with the model off.
- [x] **Performance and review.** Measure confirmation to last eligible file searchable. Complete the [review checklist](#review).

<a id="models"></a>

## Test and disconnect a local chat model (L7)

**Depends on** [L5](#bridge). [RG-EVAL-CW-MODELS](../../../openspec/changes/archive/2026-12-20-nexus-cw-models/design.md) covers CW-03, CW-04, CW-08.

- [x] Follow the [file scope](../../../openspec/changes/archive/2026-12-20-nexus-cw-models/proposal.md#impact) and [build steps](../../../openspec/changes/archive/2026-12-20-nexus-cw-models/tasks.md). Obtain owner approval for the specific local generative runtime, model, license, adapter contract and any download or dependency first. Keep live acceptance pending until available.
- [x] **Unit and outcome.** Verify all [three scenarios](../../../openspec/changes/archive/2026-12-20-nexus-cw-models/specs/nexus-cw-models/spec.md). The UI shows the destination, model identity, capabilities and a genuine generated response to synthetic input without any source content.
- [x] **Live.** Run a real approved generator offline. Compare the observed synthetic request with the UI, then exercise timeout, disconnect and a keyword search while the runtime is down.
- [x] **Performance and review.** Measure synthetic request to visible completion. Complete the [review checklist](#review).

<a id="budget"></a>

## Show the budget before a turn (L8)

**Depends on** [L3](#packing). [RG-EVAL-CW-BUDGET](../../../openspec/changes/archive/2026-12-19-nexus-cw-budget/design.md) covers CW-05, CW-02, CW-08.

- [ ] Follow the [file scope](../../../openspec/changes/archive/2026-12-19-nexus-cw-budget/proposal.md#impact) and [build steps](../../../openspec/changes/archive/2026-12-19-nexus-cw-budget/tasks.md). Use existing evaluation interfaces and dependencies. Seek approval before any new API, credential flow, stored schema or dependency.
- [ ] **Unit and outcome.** Verify all [three scenarios](../../../openspec/changes/archive/2026-12-19-nexus-cw-budget/specs/nexus-cw-budget/spec.md). The preview shows 3,584 input, 4,608 allocated (56 percent) and 3,584 available without counting overlapping stores twice.
- [ ] **Live.** Open the disconnected UI, change the selection and observe recalculation. Verify the numerical example using an explicitly labelled fixture counter. Keep real usage pending for chat.
- [ ] **Performance and review.** Measure selection change to refreshed preview. Complete the [review checklist](#review).

<a id="chat"></a>

## Ask a local model and check its evidence (L9)

**Depends on** [L1](#import), [L4](#retrieval), [L7](#models), [L8](#budget). [RG-EVAL-CW-CHAT](../../../openspec/changes/archive/2026-12-20-nexus-cw-chat/design.md) covers CW-07, CW-03, CW-05, CW-06, CW-08.

- [x] Follow the [file scope](../../../openspec/changes/archive/2026-12-20-nexus-cw-chat/proposal.md#impact) and [build steps](../../../openspec/changes/archive/2026-12-20-nexus-cw-chat/tasks.md). Use existing evaluation interfaces and dependencies. Seek approval before any new API, credential flow, stored schema or dependency.
- [x] **Unit and outcome.** Verify all [three scenarios](../../../openspec/changes/archive/2026-12-20-nexus-cw-chat/specs/nexus-cw-chat/spec.md). A supported answer opens its actual line and version, the outbound context matches the preview and reported usage reconciles without double counting.
- [x] **Live.** Ask, follow up and open the citation in the connected browser with a real offline generator. Compare permitted evidence IDs and token counts. Revoke the file and retry with the runtime stopped.
- [x] **Performance and review.** Measure Ask to visible answer with a verified citation. Complete the [review checklist](#review).

<a id="journey"></a>

## Verify the complete local workspace (L10)

**Depends on** [L9](#chat), [L6](#sources). [RG-EVAL-CW-JOURNEY](../../../openspec/changes/archive/2026-12-20-nexus-cw-journey/design.md) covers CW-01, CW-02, CW-03, CW-04, CW-05, CW-06, CW-07, CW-08.

- [x] Follow the [file scope](../../../openspec/changes/archive/2026-12-20-nexus-cw-journey/proposal.md#impact) and [build steps](../../../openspec/changes/archive/2026-12-20-nexus-cw-journey/tasks.md). Use existing evaluation interfaces and dependencies. Seek approval before any new API, credential flow, stored schema or dependency.
- [x] **Unit and outcome.** Verify all [three scenarios](../../../openspec/changes/archive/2026-12-20-nexus-cw-journey/specs/nexus-cw-journey/spec.md). They can explain disclosure, check the budget, ask a cross-store question, verify both original locations and complete a follow-up.
- [x] **Live.** Have an independent reviewer complete the first session without developer assistance. Record outcomes at all three sizes, refine failures, retest and confirm teardown releases resources.
- [x] **Performance and review.** Measure clean launch to first verifiable cross-store answer. Complete the [review checklist](#review).

## Close the program

- [x] Reconcile OpenSpec tasks, verification records and the local backlog against the integrated revision. Record outstanding provider, platform, usability and security work. Keep full CW acceptance with the original owners.

## Appendix A. Prototype evidence

The [isolated trial](evidence/README.md) on initial-scaffolding at cdd3c1a reproduced the second-file failure and showed a working preview and citation. It intercepted browser code. L1 must prove the same result without interception. The trial did not prove large-file support, generation or first-use usability.

## Appendix B. Alternatives rejected

Removing release prerequisites from production would change the acceptance contract. Making local work depend on hosted credentials would also block offline search. The two paths share evidence fixtures and keep separate acceptance decisions.

## Appendix C. Risks

L1 must retain aggregate storage limits. L5 needs a reviewed browser trust boundary. L6 needs grant, index and folder decisions. L7 needs a qualified local generator. L9 defers streaming. Hosted credentials, provider transfers, OAuth, remote clones and production deployment need their own approvals. The release path still owns full PRD coverage.

## Appendix D. Links and reading list

Read the [development plan](../../../DEVELOPMENT_PLAN.md), [Nexus guide](../../../nexus/README.md), [security rules](../../../SECURITY.md) and [execution record](../../traceability/execution-evidence.md). Use the installed how guidance for design decisions and interrogate for contested designs. Maintain a decision trail in the change's verification record. Use native Codex review throughout.
