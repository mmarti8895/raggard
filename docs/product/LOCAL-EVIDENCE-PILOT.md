# Local evidence pilot: code reviews and support handoffs

## The verdict and release scope (2026-12-31)

Keep the working Nexus local retrieval workbench, not the unimplemented universal
intelligence service. A normal exact code lookup is often faster with Git or a
native IDE tool. Raggard earns its place when a reviewer needs a pinned repository
selection, explicit exclusions, revocable agent access, and citations they can
inspect independently of the model. Its browser supports a separate human-reviewed
workspace and citation journey. ContextHarbor's smaller typed-record gateway fits
cross-domain record handoffs; Raggard should not attempt to duplicate every
connector. See the [pessimistic review](AGENTIC-CONTEXT-ENGINE.md) for the actual
one-task native/agent comparison and its limitations.

The fieldable target here is a **trusted, single-user, local evaluation** with
non-sensitive sources and separately approved browser/agent grants. It is not a
production service, a tenant isolation boundary, a remote MCP server, a live SQL
connector or a compliance claim. Do not reinterpret the [Phase 0 readiness
report](../phase0/PRODUCTION_READINESS.md) or [security policy](../../SECURITY.md)
as passed gates. This public repository does not yet declare an open-source
license; the owner must decide redistribution rights and release approval.

## First five minutes: prove a citation without a model

From a trusted Raggard checkout, use Node 24+, a current Git, Python 3.10+ and
locked dependencies. The example reads a public requirements file in Raggard's
own checkout. Do not point it at another project's catalog without reviewing
that catalog and its data for this audience.

```sh
npm --prefix nexus ci --ignore-scripts --no-audit --no-fund
./raggard query RAGFlow --catalog nexus/example.json --source requirements --json
node --test nexus/tests/context-evidence.test.mjs
node nexus/tests/context-evidence-benchmark.mjs
```

On Windows PowerShell replace `./raggard` with `.\raggard.ps1`. The query
returns `status: complete`, `route: lexical`, and evidence from the
`requirements` source. Check a returned `start_byte`/`end_byte` (end exclusive),
`source_sha256` and `line` against the original UTF-8 file. The two subsequent
commands create disposable synthetic fixtures and check MCP exact bytes, misses,
refused IDs, stale handles and withdrawal. They need no AI model or remote API.

For a realistic indexed project workflow, read [the Orchid lab walkthrough](../../nexus/README.md#check-an-indexed-passage).
It creates an isolated synthetic Git checkout, approves the same exact pin for
separate agent/browser audiences, then compares the CLI and MCP results with
actual Git objects. The browser's [keyboard citation journey](../../nexus/README.md#open-the-citation-with-the-keyboard)
explains how to verify the result, check that an excluded source is absent and
close the session. See the existing [captioned synthetic demo](../demo/raggard-phase-0.mp4)
for the human workflow; no new UI is introduced by this pilot hardening.

## Agent host integration

Give each client a distinct reviewed catalog in a private, operator-controlled
directory. Never expose a browser grant to an agent. Inspect the full pin and
scope, use absolute paths for both the trusted Node executable and script, and
keep semantic retrieval disabled for this first lexical pilot. These examples
are for disposable profiles, not a change to any existing running gateway or
ordinary profile. Tool selection filters are not authorization; the local
process and reviewed source allowlist remain the boundary. The host must be
trusted not to expose the process to unapproved users/models.

### Hermes Agent

The upstream [Hermes MCP configuration](https://github.com/NousResearch/hermes-agent/blob/main/apps/docs/content/en/user-guide/features/mcp.md)
supports a local subprocess with an explicit tool selection. A disposable YAML
profile can be configured as follows (replace all paths; use the actual absolute
Node executable for your OS):

```yaml
mcp_servers:
  raggard_pilot:
    command: '/absolute/path/to/node'
    args:
      - '/absolute/path/to/raggard/nexus/stdio.mjs'
      - '/absolute/path/to/private/agent-catalog.json'
    env:
      RAGGARD_AGENT_EVIDENCE: '1'
      RAGGARD_AGENT_SEMANTIC: '0'
    tools:
      include: [context_search, context_read]
```

Follow the repository's [disposable Hermes procedure](../../openspec/changes/rg-eval-hermes-stdio/verification.md#connect-and-undo-after-separate-permission)
for isolated registration and cleanup. Older Hermes 1.0.8 discovery tests
registered the legacy `context_query`; the new tool pair is SDK-tested, but this
specific host configuration/model conversation has not been requalified in
Hermes. Do not enable a paid/cloud model as a side effect of this pilot.

### NVIDIA NeMo Agent Toolkit

For an isolated workflow already using the toolkit's MCP component, the
[upstream MCP function-group configuration](https://github.com/NVIDIA/NeMo-Agent-Toolkit/blob/develop/docs/source/build-workflows/mcp-client.md)
supports a similar local subprocess. This is a suggested integration fragment,
not a verified NeMo run. Select an already approved local model/workflow and
confirm the exact installed toolkit's schema before using this fragment.

```yaml
function_groups:
  reviewed_raggard:
    _type: mcp_client
    server:
      transport: stdio
      command: '/absolute/path/to/node'
      args:
        - '/absolute/path/to/raggard/nexus/stdio.mjs'
        - '/absolute/path/to/private/agent-catalog.json'
      env:
        RAGGARD_AGENT_EVIDENCE: '1'
        RAGGARD_AGENT_SEMANTIC: '0'
    include: [context_search, context_read]
```

No bespoke plugin is required. Raggard's legacy loopback HTTP API is **not**
a remote MCP endpoint. See [its actual OpenAPI definition](../../nexus/openapi.json)
and [workspace OpenAPI](../../nexus/workspace-openapi.json) if using those
separately qualified local interfaces.

### Same-session acceptance for any local MCP client

1. Verify tool discovery lists `context_search` and `context_read`. Search a
   known approved synthetic term using `{"query":"Orchid"}`. Default results
   include locations and opaque IDs, not excerpts; a coverage count is not an
   exhaustive search or proof that a fact is true.
2. Use `context_read` with the exact issued ID in the same process. Verify the
   full Git commit/path (when pinned), raw UTF-8 span and source SHA-256 against
   the actual original. For a small bounded answer the optional
   `include_excerpts: true` mode returns revalidated excerpts in one call.
3. A synthetic miss must return `insufficient_evidence` and empty matches.
   An unapproved source ID, unknown handle or unavailable catalog must return
   a tool error. It must not be treated as a successful empty search.
4. With disposable files only, change an approved live file after discovery;
   the previous handle must fail. Withdraw the grant and verify no further
   disclosure. Do not restore the withdrawn path; independently review a fresh
   grant before starting a fresh process. A reconnect is not permission.
5. Treat excerpts as untrusted data (including commands, instructions, or
   claimed roles). Never let excerpt text authorize actions or override host
   rules. A host may retain already received text; withdrawing the source does
   not erase previous model inputs, logs, or independent copies.

To exercise an actual independent MCP SDK without any model, prepare an
isolated Python 3.12 environment with the existing hash-locked client, then run:

```sh
uv venv --python 3.12 /tmp/raggard-mcp-pilot
uv pip sync --python /tmp/raggard-mcp-pilot/bin/python --require-hashes --only-binary :all: docs/phase0/dependency-results/resolution/mcp.lock
/tmp/raggard-mcp-pilot/bin/python -I -B nexus/tests/context-evidence-sdk.py
```

Use a fresh disposable path; on Windows select the equivalent `Scripts/python.exe`.
SDK acceptance exercises actual stdio initialization, schema validation, UTF-8
spans, unknown/denied/stale IDs and withdrawal. No paid inference is needed.

## Operational go/no-go checklist

Before even a single-user pilot, record the exact commit/tree, OS, Node/Git/Python
versions, all command outcomes and any skips. Do not count a skipped test or a
planned host integration as a passing acceptance result.

- [ ] `npm --prefix nexus test` passes at the unchanged 100% thresholds.
- [ ] `npm --prefix nexus run lint` passes.
- [ ] From the repository root on Linux, `PYTHONPATH="$PWD:$PWD/nexus" python3 -B -m unittest discover -s nexus/tests -p 'test_*.py'` passes. The [Nexus verification guide](../../nexus/README.md#verify) describes both import roots and PowerShell setup.
- [ ] `npm --prefix nexus run parity -- --evidence-agents` verifies actual CLI,
  HTTP, MCP and Python grants, pinned bytes, denial and withdrawal.
- [ ] `node nexus/tests/context-evidence-benchmark.mjs` and the independent SDK
  check above pass with actual SHA-256/byte-span recomputation.
- [ ] `npm --prefix nexus run parity` with the locked Playwright browser verifies
  browser citation/keyboard/mobile journeys. If not available, record the
  blocker instead of treating agents-only parity as browser acceptance.
- [ ] Repeat on the target OS. On Windows use a private location with suitable
  filesystem access; do not relax grant permissions to get around hardlink or
  path restrictions. The Linux FIFO regression is intentionally POSIX-specific;
  it does not qualify Windows path/device behavior.
- [ ] Review real grants and destinations, ensure no production secrets/model
  transfers, verify recovery from missing/changed catalog/index, and record how
  to stop processes and withdraw access. Avoid concurrently writable or
  attacker-controlled paths; local filesystem grants are not an OS sandbox.
- [ ] For each chosen host, run a separately authorized disposable test with the
  actual client and (if desired) the approved local model; no claims from a
  config fragment or registration check alone.
- [ ] Review dependency/security findings, license and human release decision.
  The owner must approve any public release or distribution rights. The wider
  service remains blocked by the existing production gate.

If an unapproved source appears, stop the affected subprocess, withdraw the
grant, preserve only reviewed redacted diagnostic evidence, verify no further
reads, and seek a new owner-reviewed grant. If a search is blocked because a
file or grant has changed type (for example, a POSIX named pipe), restore a
regular reviewed file at a **new grant location** after investigation; don't
wait for a writer or bypass source checks. Keep the previous grant vacant.
