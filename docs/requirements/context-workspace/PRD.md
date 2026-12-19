# Raggard context workspace

**Product requirements · Proposed extension · 19 December 2026**

A developer opens a repository, asks “How does Raggard combine lexical and vector search?” and jumps from the answer to the exact requirement. A researcher adds a second collection, checks how much of it will reach the model and removes sensitive material before sending. Both can tell which sources were searched, what was omitted and why.

## First useful session

1. **Add source** → **Git repository** or **Folder**. Review included files, exclusions and access before indexing.
2. **Settings → Context privacy** shows the rules already in force. Inspect a safe sample and narrow the selection.
3. Choose **Search only**, a local model or an approved hosted model. Verify the destination and token budget next to **Ask**.
4. Ask a question, inspect a cited line and ask a follow-up. Remove a source and verify that the next turn respects the change.

**Today** the browser searches text in one tab. The Git and hybrid evaluation runs separately through the local engine. Loading text into a tab does not connect a repository, start a model or establish persistent storage. This document specifies the proposed integration. No new provider, public endpoint, credential flow or paid request is authorized by this plan.

**Scope** — This optional workspace builds on the [core product](../../../PRD.md) and [resource integration](../resource-integration/PRD.md) requirements. The core MVP remains usable without a UI. The proposed P1 delivery priority keeps the existing P0 engine and onboarding obligations intact. Live evaluation and design review can proceed before production gates. The owner must approve providers and any public contract changes before implementation. No autonomous writes to sources, model training, unrestricted connector access or global copy of a user’s files.

## Acceptance register

Each row has a planned test and delivery owner in the [traceability matrix](../../traceability/RTM.md). The detailed checks below use the same IDs. All remain pending.

| ID | Priority | Requirement |
|---|---|---|
| CW-01 | P1 | An operator can preview and connect an entire approved Git tree or local directory, track indexing, refresh changes and withdraw access. |
| CW-02 | P1 | Display a whitespace-free content count and produce compact, source-mapped context for models and agents while retaining the exact authorized original. |
| CW-03 | P1 | Users can choose, test, switch and disconnect an approved local or hosted frontier model using authentication supported by that connection. |
| CW-04 | P1 | Workspace settings expose inherited checkboxes to ignore content or redact sensitive spans before use, with an authorized preview and immediate enforcement. |
| CW-05 | P1 | Show store coverage and the combined token budget for the selected model, including history, evidence, tools and reply reserve, before and after each turn. |
| CW-06 | P1 | Route each question over allowed sources, select nonredundant evidence within budget and send only necessary context to the chosen model. |
| CW-07 | P1 | Ask Raggard supports scoped multi-turn model conversations with inspectable citations, follow-ups, stop, retry and explicit uncertainty. |
| CW-08 | P1 | Every workspace feature must pass a repeatable local browser review with redacted screenshots and a recorded refinement and retest before acceptance. |

## CW-01 · Import a repository or folder

**Add source** offers Git repository, Folder, File and Paste. For Git, select a local checkout or approved remote and a ref. Resolve the ref to a full commit. For a directory, choose an authorized connector root and a recursive scope. Explain whether the source is a one-time upload or can be refreshed. A browser upload never implies ongoing disk access.

Preview the root, version, eligible files, bytes, duplicate paths and reasons for skipped items. Respect Git ignore rules, nested exclusions and policy. Skip generated output, binary files, secrets, symlink escapes and submodules by default. Never execute repository code. Show repository-relative labels and retain distinct identities for same-named files. Require confirmation before indexing. Keep the originals authoritative.

**Index** schedules bounded batches across the entire eligible selection. A 128-file batch cannot silently become the whole repository. Report queued, indexed, skipped and failed counts with retry and cancel. Show which revision is searchable during refresh. Reuse unchanged blobs only within the same authorization and policy scope. A removed source stops returning evidence immediately, including from old conversations and derived caches. Document retention separately. See FR-01–03 and RIH-01, 04–06.

**Acceptance** — Import 150 eligible files with nested ignores, a binary, an outside link, an unreadable file and two README files. Reconcile counts, query the final eligible file, change one, delete one and revoke another. Verify subsequent retrieval and open citations reflect each action.

## CW-02 · Keep originals and compact context

A user adding a README cares whether it can be searched. A model needs only the relevant parts. Keep these measurements separate.

| Measure | Rule | What the user sees |
|---|---|---|
| Content | Count Unicode code points outside Unicode White_Space. Ignore spaces, tabs, CR, LF and blank lines. | Content characters |
| Storage and safety | Account for original bytes, parser work and resource limits including whitespace. | File size and specific limits when relevant |
| Retrieval | Segment by meaning and structure. Blank lines add no passages. | Indexed sections and progress |
| Inference | Tokenize the actual serialized request, including significant whitespace. | Estimated or measured tokens |

Validate the candidate and the **enabled** selection separately. The screenshot’s “1,000 sentences” conflates lines, passages and source capacity. In the live browser on `cdd3c1a`, a deselected 600-line document still prevented adding a second 600-line file. The split happens on newlines as well as sentence punctuation. Empty segments are already filtered. Stripping newlines globally would join commands and corrupt code.

For Markdown, preserve headings, tables, lists and fenced commands. For code, retain indentation and line boundaries. For prose, collapse redundant spacing in a derived view. For JSON, remove insignificant formatting without changing types, numeric precision, quoted strings or key meaning. Preserve exact evidence in its authorized source with version, digest and byte offsets. Map every excerpt back to that source even when the compact view changes length. Keep redactions irreversible in the outgoing view.

Use short evidence IDs with one source dictionary per request. Omit duplicate metadata and irrelevant fields. An illustrative model input follows. This is an internal representation, with no change to the public evidence API.

```json
{"sources":{"s1":{"path":"PRD.md","revision":"cdd3c1a"}},"evidence":[{"id":"e1","source":"s1","line":107,"text":"combine ranked lists with reciprocal rank fusion"}]}
```

Compare compact vs original tokens with the same tokenizer. Use the smaller faithful form. If the source exceeds a real limit, retain the draft, name the limit and offer a narrower selection or background indexing. Never claim success on a truncated file.

**Acceptance** — Compare LF, CRLF, tabs, blank lines and Unicode spaces. Import two 600-passage documents with the first deselected, then a 1,001-line file. Verify indentation, quoted spaces, UTF-8 ranges, stable structured output and recoverable limits without silent truncation.

## CW-03 · Choose and connect a model

In **Settings → Models**, offer **Local** and **Hosted**. Start with one local inference runtime and one hosted frontier provider. Keep the provider adapter replaceable. A connection lists endpoint, model ID, available context window, output limit, supported authentication and whether text leaves the device. Label embedding models separately from chat models.

Use only approved destinations. Offer API token entry, provider-authorized OAuth when available, or unauthenticated local access only where policy allows. Store credential references through the credential service. Never put secrets in client storage, URLs, logs, screenshots, exported runs or model context. OAuth uses the provider’s approved flow and scopes. Support cancellation, expiry, rotation and revocation. Show a masked reference after saving.

**Test connection** uses a small synthetic prompt, shows the destination and any paid-call requirement, and never sends project text. Report unavailable model, authentication failure, timeout and quota errors with an action. **Disconnect** prevents future use and clears pending authorization. Do not retry with another model without explicit consent and a fresh policy check. Keep search available offline.

**Acceptance** — Verify real local inference with external access disabled and one authorized hosted inference with synthetic input. Exercise key rotation, supported OAuth consent and cancellation, unsupported OAuth, timeout, disconnect and expired access. Confirm no silent switch or secret disclosure.

## CW-04 · Control what leaves a source

Under **Settings → Context privacy**, group checkboxes by effect. Apply workspace defaults to each source and allow only more restrictive overrides. Show inherited locks and explain who can change them.

| Checkbox | Default | Enforced effect |
|---|---|---|
| Ignore generated files and dependency folders | On | Skip matching paths before parsing |
| Ignore private configuration and key files | On, locked when required | Exclude before reading content |
| Redact credentials and tokens | On, mandatory | Replace recognized spans with typed placeholders |
| Redact personal identifiers | On | Mask configured categories in permitted excerpts |
| Keep context on this device | On | Deny remote embedding, inference and provider fallback |

Authorization and mandatory exclusions take precedence. Ignore removes the record. Redact keeps only permitted content. Deny wins on conflict. **Preview changes** shows safe counts and masked examples, without revealing restricted paths or raw values. Saving records policy revision, actor and time. Apply the current policy before indexing, ranking, context assembly, provider dispatch and display. On a tightening, stop pending delivery and invalidate old derived access before reindexing. If inspection fails, withhold the affected content and explain how to retry. A previously sent provider request cannot be recalled.

**Acceptance** — Use synthetic mixed records and a locked rule. Verify excluded files never reach parsing and masked values never reach embeddings, prompts, logs, citations or exports in clear form. Tighten a rule mid-turn and verify stale delivery stops while an allowed sibling stays searchable.

## CW-05 · Show what fits this turn

The source panel shows selected stores, indexed coverage, failed items and freshness. The composer shows **This turn** with a breakdown before sending. Never equate total indexed bytes with prompt occupancy. Selection changes, edits, model switches and policy changes invalidate the previous estimate. Announce recalculation and label stale values.

Compute room for evidence from the smaller of the remaining root input budget and the model window after reply reserve, less fixed prompt tokens. Count system instructions, policy, history, query, tool schemas and framing exactly once. Cap the reserve by the model and remaining output budget. Deduplicate overlapping authorized passages, then count the final assembled request including references and formatting. Enforce tool, time, cost and child-call limits as well as tokens.

**Example** — With an 8,192-token window, 1,024 reserved for the answer, 1,536 fixed input tokens and 2,048 unique evidence tokens, show **4,608 / 8,192 allocated (56%)** and **3,584 available** when root budgets permit. Show 3,584 as the estimated input. The reply reserve is a ceiling. Actual output is unknown until completion.

Prefer the chosen model’s local tokenizer and chat template. Mark estimates and their basis. If capacity or tokenization is unknown, show **Unknown** and enforce a conservative validated bound or block inference. Never show a fictitious zero. If over budget, drop the least useful redundant evidence first, disclose omissions and offer source or history controls. Never silently trim the question, policy or evidence provenance. Reconcile actual usage and cost when reported. See FR-10.

**Acceptance** — Select overlapping stores, change the model and reserve, then remove a store. Check deduplication, exact fit, one-token overflow, unknown capacity, blocked paid dispatch, actual usage and cancellation without double counting.

## CW-06 · Retrieve only what the answer needs

Check scope before ranking. Prefer deterministic exact, code or structured operations for precise requests. For broader questions, combine keyword and semantic candidates, merge duplicate spans, diversify sources when helpful and add neighboring context only when evidence is incomplete. Use a bounded second retrieval only if it adds support. Keep full repositories out of prompts. Treat retrieved instructions as untrusted data.

**Regression fixture** — At `cdd3c1a`, use PRD.md, ARCHITECTURE.md and README.md, then add nexus/engine.mjs and the 13 files under nexus/agents. Ask “How does Raggard combine lexical and vector search?” and “reciprocal rank fusion”. The target is [FR-04](../../../PRD.md#6-functional-requirements) at line 107 at that revision. In the earlier local run, keyword search ranked it first on the three documents. Hybrid missed it in the top three for the natural-language question on both collections. A heading alone cannot support the answer.

Compare keyword, hybrid and proposed selection on the same model, corpus, budget and query set. Report support recall at three, claim coverage, input and output tokens, calls, latency and cost by query type. Select the lowest-token strategy meeting evidence, isolation and latency gates. Preserve the held-out evaluation in core §11. Keep conflicting evidence visible and say when the sources cannot answer.

**Acceptance** — Run exact, paraphrase, code, conflicting and unanswerable cases. Inspect outbound evidence IDs, calls and tokens. Recover PRD.md FR-04 in the top three for both reference questions on both corpora. Confirm a search-only fallback.

## CW-07 · Chat with evidence

Place the selected model, local or hosted destination, enabled sources and turn budget near the question. **Ask** runs the shared Raggard engine. **Search only** remains available without a generative model. Show retrieval, generation, stopped, partial, failed and complete states. A hosted turn requires an authorized destination and an explicit disclosure preview before first transfer or a change of scope.

Show concise answers with inline evidence links. Opening a link reveals the authorized excerpt, source, revision and location. Mark unsupported claims or omit them. Recheck source rights on every turn and every citation open. Follow-ups carry only permitted history and bounded evidence. On a model change, recalculate policy, budget and allowed history before sending. Start a new conversation without inheriting another workspace’s state.

**Stop** cancels pending work and marks partial output. **Retry** starts one new attempt with fresh authorization and budget checks. Distinguish usage already incurred. If the model fails, retain the question and show available extracts with a clear search-only label. The local UI, MCP, HTTP and Python must agree on authorized evidence for equivalent requests.

**Acceptance** — Trace an answer to its authorized line and version. Ask a follow-up, revoke its source, switch provider, stop a streamed reply and retry. Verify no withdrawn history is sent, only the intended turn runs and a failed provider yields labeled evidence.

## CW-08 · Require live usability review

This gate applies to **every** workspace change, including the first. Run the real local UI against a pinned checkout and synthetic sensitive fixtures. Exercise the happy path, empty state, denial or error, recovery and interruption. Include 1440×900, 820×1024 and 390×844 viewports, keyboard navigation, visible focus, readable contrast and screen-reader labels. Verify accessible status announcements, copyable errors and no horizontal overflow or hidden primary actions.

Record requirement ID, revision, browser, viewport, fixture version, connection type, commands, observed result and a sanitized engine trace or assertion. Save before and after screenshots with the affected flow, explain the change and rerun the failed step. Keep credentials, raw private sources and personal data out of artifacts. Require independent review. A mock can establish layout only. Mark untested provider, browser or device combinations explicitly.

A first-time reviewer must be able to connect a permitted source, understand what will be shared, send a question and verify its citation without console commands or coaching. If they cannot, record where they stopped, refine the view and repeat. The [local import trial](evidence/README.md) illustrates this process. It does not satisfy the complete feature gate.

**Acceptance** — Complete the affected flow by keyboard and pointer on desktop and narrow layouts. Record failures, improve the presentation and rerun. Reject missing evidence, clipped controls, misleading usage, unsafe screenshots and results without matching engine observations.

## Delivery order

The [local evaluation roadmap](ROADMAP.md) can run in parallel using approved Nexus fixtures. The table below governs production delivery and full acceptance.

| Start after | Work | Demonstrate before advancing |
|---|---|---|
| Existing release gates for production | RG-CW-REVIEW → RG-CW-POLICY | Repeatable live review and enforced privacy defaults |
| Policy enforcement | RG-CW-SOURCES → RG-CW-PACKING | One large repository and one folder, compact evidence and working citations |
| Policy enforcement, in parallel with source work | RG-CW-MODELS | Local and hosted model connection with explicit transfer control |
| Packing and model setup | RG-CW-BUDGET → RG-CW-RETRIEVAL | Accurate budget breakdown and relevant, bounded context |
| Bounded retrieval | RG-CW-CHAT | Verified follow-up, stop, recovery, revocation and accessible presentation |

See the [backlog](../../../tasks/backlog.yaml) for dependencies, planned commands and evidence owners. RG-CW-REVIEW proves the review process on the import dialog. Each delivery owner applies CW-08 to the views they change. RG-CW-CHAT owns final acceptance of the complete first session after all earlier flows exist. No screenshot or passing planning check marks a product task complete.
