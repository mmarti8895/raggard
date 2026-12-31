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

## Recover when a live note changes after a search

Run the real, model-free connected-browser workflow in a disposable test
checkout with Playwright's locked Chromium shell installed:

```sh
cd nexus
node tests/sources-browser.mjs
```

This script uses independent synthetic Git and folder sources. It exercises the
actual loopback workspace in desktop (1440×900), tablet (820×1024) and phone
(390×844) viewports, including keyboard focus, preview/confirm, withdrawal,
index cancellation, offline recovery, and a stale-citation recovery journey.
The last journey uses the same keyword before and after an edit to avoid
accidentally treating a stale excerpt as a fresh match. The pointer-based
Refresh preview step also requires the actual HTTP 200 response. On a narrow
viewport, native focus can otherwise scroll the previously focused search field
between mouse-down and mouse-up, moving the button out from under the pointer.
The workspace defers this focus transition until the normal click action; the
keyboard path and non-primary mouse buttons are unchanged. The generated screenshot
files are `screenshots/sources/{desktop,tablet,phone}-stale-citation.png` and
`{desktop,tablet,phone}-refreshed-citation.png` in the test checkout.

Actual Playwright screenshots from the synthetic Linux Chromium 148.0.7778.96
run, with no pairing code or private data:

- [Desktop: stale citation refused, focus on Review again](screenshots/desktop-stale-citation.png)
- [Desktop: new citation checked against actual local file](screenshots/desktop-refreshed-citation.png)
- [Phone viewport: refreshed citation and review controls](screenshots/phone-refreshed-citation.png)

For a manual replay on a non-sensitive folder you control, connect and approve
a Git snapshot and a different local folder. Create a new reviewed note before
previewing. Search its distinctive keyword, change the note in a separate editor
without removing that keyword, and then use **Check citation** on the previous
result. A changed file is not current evidence. Search and citation should clear,
with focus returned to **Review again**. Preview and approve the changed revision,
search again, and inspect the new citation's file, line, UTF-8 byte range and
SHA-256. Check an unchanged pinned Git citation again; the folder edit must not
change that Git pin. This is a local test using files the operator controls; do
not manipulate live employer or private grants to reproduce it.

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

### NeMo clients: identify the exact host first

NVIDIA archived the [NeMo Agent Toolkit](https://github.com/NVIDIA/NeMo-Agent-Toolkit)
on December 9, 2026. Its historical MCP client supported subprocesses, but
this pilot does **not** recommend installing an archived dependency or claim
a qualified integration with it.

[NeMo Fabric's typed client configuration](https://github.com/NVIDIA/NeMo-Fabric/blob/main/docs/reference/api/python-library-reference/nemo_fabric.models.md)
describes a separate project with stdio support that depends on its adapter.
A specific Fabric release and adapter would need separate local-disposable
acceptance with the tool pair below. [NemoClaw's managed MCP capability](https://docs.nvidia.com/nemoclaw/v0/user-guide/deepagents/manage-sandboxes/mcp-servers/about-managed-mcp-servers)
accepts Streamable HTTP MCP endpoints, not stdio bridges. Raggard's local
stdio interface is not a qualified NemoClaw endpoint, and its legacy
loopback HTTP JSON API is **not** a remote MCP endpoint. See [its actual OpenAPI
definition](../../nexus/openapi.json) and [workspace OpenAPI](../../nexus/workspace-openapi.json)
for those separately qualified local interfaces.

The recommended host acceptance priority is Hermes's existing local stdio
client and the independent MCP SDK below, followed by whichever maintained
NeMo host the operator actually needs. Do not create an unauthenticated
remote service or install unrelated dependencies simply to match a name.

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

## Current Linux browser qualification (2026-12-31)

With the repository-pinned Playwright 1.60.0 and Chromium headless shell
148.0.7778.96, the connected `node tests/sources-browser.mjs` workflow and full
`npm --prefix nexus run parity` both passed on actual 1440/820/390px viewports.
The latter also checks synthetic browser-folder and browser-PostgreSQL isolation,
not a deployed database. The focused UI tests exercise keyboard and desktop
pointer input in these viewports, not physical touchscreen hardware.

### Offline sample browser: recover an oversized file draft

The earlier exact-head `npm --prefix nexus run browser` failed at
`nexus/tests/browser.mjs:246` during a 1,001-line Playwright `fill`. Actual DOM
visibility, editability, hit testing and a screenshot confirmed the editor was
visible and enabled. In a minimal synthetic Chromium reproduction, the driver
emitted 2,002 `insertText` events (one per line and newline), repeatedly
revalidating the same final textarea value. `fill` finished in 7.35 s with a
longer **diagnostic-only** timeout. In contrast, a real keyboard clipboard paste
emitted one trusted `insertFromPaste` event: 227 ms for the 1,001-line refusal
and 307 ms for the 599-line recovery in that controlled measurement. These are
single local measurements, not a universal performance claim.

The acceptance test now uses a synthetic clipboard paste in its isolated
headless browser context, with permissions limited to its loopback origin and
cleared after testing; no app code, capacity limit or timeout changes. Run it
only in an isolated disposable browser environment, not against a shared or
ordinary user clipboard. To repeat the human workflow without a model, start
with `npm --prefix nexus run start` in a trusted checkout, open the sample page,
and deselect all three sample guides in Sources. To mirror the capacity test,
import a synthetic 600-line `Archive.md` and deselect it too. Then choose
**Add source → Files** and import a synthetic `README.md` containing the sample
command `avdmanager create avd -n Pixel7 -k "android-34"` followed by 599 lines
of `Device checklist`; the command is citation text, not an instruction to run.
Paste 1,001 separate `row` lines into the reviewed text field. Confirm the message
tells you to shorten or deselect and the button remains disabled. Restore the
command plus 599 checklist lines (600 passages), check that 400 remain, then use
Tab to reach the enabled approval button and Enter to add. Search for the
emulator command and open its citation.

Run the complete automated journey with the repository-pinned Chromium:

```sh
npm --prefix nexus run browser
```

The complete offline sample suite now passes on Linux with the pinned Chromium
headless shell at 1440×900, 820×1024 and 390×844. The workflow also checks
privacy/masking, keyboard navigation, actual file admission, citation and no
off-origin requests. This is a local sample workflow, not a full physical-mobile
or production deployment qualification.

Actual browser screenshots show refusal and recovery after revising the synthetic
text (no private file or model data):

| Viewport | Refuses over-capacity draft | Enables corrected draft |
| --- | --- | --- |
| Desktop | [1,001 passages refused](screenshots/offline-desktop-capacity-refused.png) | [600 approved; 400 left](screenshots/offline-desktop-capacity.png) |
| Phone | [Disabled approval and clear reason](screenshots/offline-mobile-capacity-refused.png) | [Corrected draft ready to add](screenshots/offline-mobile-capacity.png) |

### Windows targeted qualification (2026-12-31)

On the earlier exact `a624e77ab84b2443307e20e796c5c5de82194477` source archive
(with 166 Git blobs independently verified), Node 24.14.0 on Windows ran
`node --test --test-concurrency=1 tests/query.test.mjs tests/context-evidence.test.mjs`
from `nexus`: 18 passed, 3 failed, 1 POSIX FIFO skip. Two indexed onboarding
cases failed because hardlink creation returned EPERM, and a redirected live
folder case failed because junction creation returned EPERM. Both filesystem
restrictions were independently reproduced on disposable fixtures; no permission
relaxation or substitution was performed. Actual non-indexed/mixed/UTF-8,
authority, and compact evidence controls passed. Windows remains unqualified
for the full set of supported paths; actual Hermes/selected maintained NeMo host
acceptance also remains open.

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
  browser citation/keyboard/mobile journeys. From `nexus`, also run
  `node tests/sources-browser.mjs` for the model-free approval, stale citation,
  refresh/reapproval, withdrawal and recovery journey described above. A real
  browser is required; record a blocker rather than treating agents-only parity
  as browser acceptance. Keep the actual generated screenshots as evidence.
- [ ] `npm --prefix nexus run browser` passes for the separate offline sample
  workspace in an isolated headless browser with a synthetic clipboard. Verify
  actual over-capacity refusal, corrected enabled approval and exact citation
  rather than bypassing the editor or loosening its limit.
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
