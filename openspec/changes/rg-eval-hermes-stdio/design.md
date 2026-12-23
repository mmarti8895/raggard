# Design

## Context

[Card 01](../rg-eval-evidence-journey/evidence/3.1/verification.md) verified the local indexed journey at base `cc4dd04d3284f550206af38a1326a93bbb9369a3` with [six working inputs](../rg-eval-evidence-journey/evidence/3.1/inputs.sha256). Its two grants were temporary. Neither authorizes this work. Its [roadmap](../rg-eval-evidence-journey/roadmap.md) places this explicit read before automation. Card 03 is required for automatic freshness claims.

[FR-08 and FR-09](../../../PRD.md) cover evidence and interface parity. [SCN-07](../../../docs/requirements/resource-integration/PRD.md) covers authorized catalog access. Preserve the [interface](../../../docs/contracts/interfaces.md) and [domain](../../../docs/contracts/domain.md) boundaries, [local parity](../../specs/nexus-agent-eval/spec.md), [selection](../../specs/local-agent-retrieval/spec.md) and [launcher](../../specs/local-cli/spec.md) requirements. Follow [ADR 0014](../../../docs/adr/0014-phase-zero-tracks.md) and [ADR 0015](../../../docs/adr/0015-phase-zero-qualification.md). [ADR 0013](../../../docs/adr/0013-local-workspace-evaluation.md) is proposed. No credit for [DEPS 3.4](../rg-p0-deps/tasks.md) or the [15 production holds](../../../docs/phase0/PRODUCTION_READINESS.md).

### Observed on 21 December 2026

- Windows package metadata identified NousResearchInc.HermesAgent 2026.8478.2506.0. The bundled Python distributions report `hermes-agent 1.0.6` and `mcp 2.3.0`. Under the bundled site-packages, `mcp_types/version.py` includes 2025-06-18 in the initialize handshake list. `mcp/client/session.py` checks the negotiated value. The actual executable, selected environment and negotiated session require live confirmation. No Hermes executable resolved on the isolated Ubuntu 24.04 test PATH. That result applies only to this PATH.
- The [official MCP guide](https://hermesagent.com/docs/user-guide/features/mcp) describes a local command with separate arguments, filtering by server tool name, namespaced display names, testing and reloading. The [profile guide](https://hermesagent.com/docs/user-guide/profiles) explains why selecting a Hermes home alone does not isolate host credentials or the working directory. Confirm installed behavior before using either guide.
- [Raggard stdio](../../../nexus/stdio.mjs) accepts one catalog argument. [The MCP adapter](../../../nexus/agents/mcp.mjs) advertises the repository selector only for eligible catalogs, rechecks access and serializes frames. [Query policy](../../../nexus/agents/query.mjs) owns input checks, ranking and evidence. The [existing comparison](../../../nexus/tests/parity.mjs) already covers raw MCP, HTTP, Python, CLI and browser results. It cannot establish what Hermes called.

## Goals / Non-Goals

Make setup inspectable and reversible. Demonstrate a genuine tool result that a person can verify in Nexus. Keep the SDK example usable outside Hermes. Exclude installers, live profile management, hosted prompts, new listeners except the T-only provision below, ranking changes, provider-specific code, automatic retrieval or refresh, new persistence and production acceptance.

## Decisions

1. **Use the existing process boundary.** Hermes or the independent client starts an absolute Node executable with separate script and catalog arguments. The MCP server calls the existing query engine. A shell command string would introduce quoting ambiguity. An HTTP bridge or plugin would duplicate transport and authorization. Keep MCP optional and keep the Python REST client unchanged.
2. **Show a worked preview.** Extend `query --help` in [cli-search](../../../nexus/cli-search.mjs) and the existing Workspace guide in [app](../../../nexus/app.mjs). Use labeled synthetic examples, plain recovery steps and a link or local reference to the guide. The preview never inspects local paths. The operator checks actual resolved paths and pin privately before setup. A settings editor would give browser code unnecessary authority.
3. **Separate the three proofs.** A small external Python SDK example uses an already approved interpreter outside the Raggard runtime. Exercise the SDK bundled with or actually used by the tested client where independently invocable. Trace discovery in the disposable Hermes session, then require an observed tool call and returned evidence from a real turn. An SDK pass cannot substitute for either Hermes result. Keep separate Windows and Linux rows and identify WSL explicitly.
4. **Authorize before launch or transfer.** Use a fresh synthetic, read-only grant for one project, operator, purpose and bounded run. Check the commit, all 21 paths, index and destination before any client receives data. The operator must separately permit an isolated disposable Hermes profile. Require an already available, approved local model and zero paid usage for the turn. Disable fallback, external telemetry, background jobs, unrelated tools and memory export. Isolate the working directory, host home and inherited credentials. Permit only reviewed executables and required paths. If containment or destination cannot be verified, stop that stage. Never use the ordinary profile, even for discovery. Treat retrieved text as untrusted and forbid follow-on actions.
5. **Cancel at the client boundary.** The server awaits each request and has no cancellation acknowledgment. Bound the wait, invalidate the in-flight result, close stdin and observe exit. Terminate only the owned child after the cleanup deadline. Never deliver a late answer. Keep 16 KiB input frames, 500 question units, 4 s engine deadline, existing index limits and no semantic opt-in. The [test plan](verification.md) sets additional outer bounds.

### Task 3.2 only. Disposable local inference

FR-08/09 and SCN-07. P stays offline. T may use one separately approved external inference process inside each disposable boundary, one host at a time. This exception permits a single fixed guest IPv4 loopback listener only. Raggard remains provider-independent and MCP remains stdio. No bridge, host listener, external network, clipboard, GPU sharing, ordinary home or credential access. No application dependency or implicit permission to install or download.

Require separately reviewed stages. First prove containment with a synthetic non-model listener and deny controls. Before staging verify supplier, version, license, package digest, attestation where available, native dependencies and model/template provenance. Require explicit permission for acquisition, ephemeral staging, local listener and model load. Disable warmup, caches across attempts, side tools, proxy, automatic downloads, fallback and retries. Only authorized metadata reads before separate conversation approval of the observed runtime, served ID, exact destination, isolation and budget. Check effective context against the installed client floor. Fail closed on unknowns.

On Windows preserve the disconnected Sandbox with read-only staged inputs and a bounded untrusted report. On WSL use only private loopback in an isolated network namespace. Prove client destination and server ownership, no external routes and no network rights for the MCP child or Git. Keep other P controls, including capability drop and filesystem isolation. Require negative controls for other destinations and roles before sending data. Stop if constraints cannot be enforced.

Retain T and all existing deadlines. Revoke disposable grants separately, terminate only owned trees, verify removal and empty fresh discovery, listener closure, destruction of model state and disposal of the boundary on every exit. Report incomplete teardown immediately. Revert to P-only behavior by omitting this test provision. No live authority carries forward.

## Risks / Trade-offs

- A client may filter tool schemas, issue a newer discovery request or hide structured data. Check the actual negotiated protocol and displayed alias. Parse a complete equivalent JSON text result if necessary. A summary alone fails the evidence check. Stop for review before changing the protocol or adding compatibility code.
- The SDK may reject invalid arguments before transmission. Record client-side rejection separately and retain direct server controls. Cached listings do not establish current permission.
- A pinned citation identifies a historical snapshot. Check the selected pin on every retry. Withdrawn access requires fresh review. Preserve only sanitized synthetic observations and version information. Exclude raw prompts, session IDs, environment dumps, private paths and credentials.

## Rollout and rollback

Review the [tasks](tasks.md) as one local component. Serialize edits to shared guides and parity tests after 01. Before application and any later archive compare both deltas with the current canonical spec. Retain 01's requirements and append only these distinct requirement names. If 01 moves, update references and revalidate before proceeding. Material changes require renewed review.

Publish nothing during evaluation. Close the isolated session, remove only its test registration and verify removal as described in the [walkthrough](verification.md). If the example fails, existing clients stay available. Revert only this change's help, example and test edits through review. Preserve other edits, prior evidence and all grants outside the run. No migration or service rollback.
