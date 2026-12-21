# Design

## Context

The reader needs to answer two questions. Which approved line supports the result? Can I still read it? [Card 01](proposal.md) uses a pinned Git revision for the first question and independent current grants for the second. A pin says nothing about today's checkout.

[Architecture](../../../ARCHITECTURE.md) keeps Raggard a provider-independent modular monolith. The [interface](../../../docs/contracts/interfaces.md) and [domain](../../../docs/contracts/domain.md) contracts guide parity and evidence checks. The evaluator has its own wire format. Do not send its repository selector to production v1. [ADR 0013](../../../docs/adr/0013-local-workspace-evaluation.md) proposes the split. [Architecture approval](../../../docs/phase0/execution/architecture-approval.json), the local scope in ADRs 0014 and 0015, and verified RG-DEV-LOCAL and RG-DEV-CLI establish the baseline. They do not approve this change.

The [four-client test](../../../nexus/tests/parity.mjs) already compares opened Chromium citations with loopback HTTP, Python and stdio on an indexed repository. Its indexed case passes the same path to both sides. The [mixed-source run](../archive/2026-12-20-rg-p0-local/parity.md) has distinct grants. Its direct call and the Python CLI do not exercise the checkout launchers. [CLI unit tests](../../../nexus/tests/cli-search.test.mjs) call the command dispatcher and the [archived CLI verification](../archive/2026-12-20-rg-local-cli/verification.md) exercises launchers separately. No observed query defect motivates a replacement engine.

## Goals / Non-Goals

Prove one result, two kinds of empty search and safe recovery with the real clients. Give a new operator a short route from selection to inspection without writing JSON. Keep scripts usable with redirected input. The [verification plan](verification.md) defines observable outcomes.

Exclude lifecycle automation, HEAD tracking, long-source changes, model use, hosted services, persistent memory, Hermes setup, public API or schema edits and production acceptance. Preserve the entire existing regression suite. The [roadmap](roadmap.md) assigns those decisions to later reviews.

## Decisions

### Use the existing Git path

Use the disposable repository from `nexus/tests/repository.mjs` and the 21 approved files in the indexed case of `nexus/tests/parity.mjs`. Record the actual fixture commit, never the working repository HEAD as the fixture version. Keep the match beyond the explicit 20-ID limit. An import in the offline browser alone cannot verify a Git revision or authorize an agent.

| Caller | Existing route to the same policy and ranking |
|---|---|
| Checkout launchers | `raggard`, `raggard.cmd` and `raggard.ps1` through `nexus/cli-search.mjs` |
| HTTP and Python | `nexus/http.mjs` on an assigned 127.0.0.1 port with an ephemeral bearer. `nexus/nexus_eval.py` calls that endpoint. |
| MCP | `nexus/stdio.mjs` and `agents/mcp.mjs` with a fixed operator catalog and no HTTP token |
| Connected Nexus | `nexus/connected.mjs` validates the browser snapshot. `workspace-worker.mjs` runs the query. `workspace.mjs` opens the checked citation. |

These paths converge on `nexus/agents/query.mjs` and `engine.mjs`. Keep the real transports. A mocked response would miss launcher quoting, permission checks and byte conversions. A second ranking service would introduce a new source of disagreement.

### Compare original bytes before presentation

Use the existing `docs/guide-20.md` blob with literal content `Résumé.\r\nOrchid blooms.` and no trailing newline. The full 25 bytes hash to `612648759f511e22cc41c413c296235bf5622750b880721fd8e67856b6ececd2`. Line 2 is `Orchid blooms.` at [11,25). Read raw Git blob bytes independently of the evaluator. Retain CRLF. Confirm the hash, line, byte boundaries, exact decoded slice, source ID mapping to path and full commit, rank and claim references. Comparing only clients could let a shared offset error pass.

Compare complete `nexus-eval/1` results for agent clients. Require both MCP text and structured success to agree. Match the opaque browser handle to the opened citation within the session. Compare its visible source fields and text, never equate handles with agent IDs. Open before the next search invalidates the handle. A keyword hit gives a verbatim match with a warning, no guarantee of truth. Use plain `NoSuchIdentifierQWZT99` for repository search. Keep the backtick identifier control on explicit IDs because `repositoryKeywords` rejects exact syntax.

### Require two positive grants and test withdrawal both ways

Preview the exact `docs` selection twice. Check the commit, paths, skips and counts before independently creating two new private indexed catalog and `.keywords` pairs outside the checkout. Use a synthetic operator, one project, one read-only purpose, no node expansion and local test clients only. Bind each process to its own audience. A browser-only grant must leave the agent without access. Paths, shared file contents and UI state convey no authority.

Run the connected workspace separately from agent processes. Use single-use private pairing, same-origin requests, session cookie and CSRF controls. Keep the bearer out of the browser, stdio, command lines and artifacts. Use a clean child environment with no generator or semantic opt-in. Allow only local traffic. Treat source text as untrusted data. Withhold before any unapproved transfer including logs, persistent history, providers and workers outside the existing local boundary. No receipts or actions. This is single-operator evaluation. Separate directories cannot prove tenant isolation.

### Bound the work

Preserve 128 indexed files, 128 KiB catalog, 16 MiB index, 100,000 UTF-16 units per file, 1,000 passages in the current bounded materialization, 500 question units and at most three ranked excerpts here. Keep the 60 s indexed validation budget, 4 s query deadline, 5 s Python HTTP timeout, 16 KiB MCP input frame and 15 minute session. Keep calls cancellable where supported. Bound subprocesses and UI waits independently, synchronize on readiness and close events, and permit one explicit retry after correction. Never extend engine limits to pass a test.

## Risks / Trade-offs

- **False parity** → Require every interface, both Windows entry points and Linux. A missing executable blocks that row. No in-process substitute counts.
- **Stale or ambiguous failure** → Test live withdrawal separately from startup. Some existing errors intentionally collapse denial, timeout or unavailability. Use controlled inputs to label the cause in test evidence only. No new wire codes or existence disclosures.
- **Permission drift** → Separate the two catalog pairs and confirm an unaffected positive read after each withdrawal. Stop if the reviewed file set, authority or contract changes.
- **Leaked fixture state** → Capture redacted synthetic results only. Never record tokens, pairing screens, absolute private paths, session IDs or raw traffic. Remove only owned temporary state after all clients exit.

## Migration Plan

No deployment, data migration or version change. After scope approval, extend existing tests and guides in the order in [tasks.md](tasks.md). Keep the unmodified clients as controls. On interruption stop owned listeners, discard temporary grants, invalidate incomplete observations and rebuild on a fresh pin review. Roll back only this change's test and guide edits through review. Preserve previous evidence, approvals and unrelated edits. Recheck the original commands. A product failure requires a minimal reproducer and a scope decision before any change outside the listed paths.
