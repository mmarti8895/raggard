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

The upstream [Hermes MCP configuration at v1.1.2](https://github.com/NousResearch/hermes-agent/blob/v1.1.2/apps/docs/content/en/reference/mcp-config-reference.md)
supports local subprocesses and explicit tool selection. A **new disposable**
profile can be configured as follows (replace all paths; select a trusted Node
executable and separately reviewed agent catalog). Raggard implements the
legacy MCP initialization handshake, protocol `2025-06-18`, not a modern
stateless `2026-07-28` endpoint; the tested host setting is `protocol: legacy`.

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
    protocol: legacy
    timeout: 10
    lazy: false
    supports_parallel_tool_calls: false
    tools:
      include: [context_search, context_read]
      resources: false
      prompts: false
    sampling:
      enabled: false
    elicitation:
      enabled: false
    events: false
    trust: full
```

Full trust above is for this reviewed local executable and the two read-only
tools only, in a synthetic disposable grant. Do not assign trust to arbitrary
servers or disable the host's approval controls. `hermes mcp test raggard_pilot`
probes **server-advertised** tools (three here, including legacy `context_query`),
not the final agent registry. The actual registered allowlist must still be
verified; never interpret a connectivity check as authorization.

#### Actual Hermes model-free host acceptance (2026-12-31)

A real Linux Hermes Agent v1.1.2 official release checkout at
`d8778557d325ba4ad5c7da02ec9717c7e7b72e66`, Python 3.14.11, Node 24.24.0,
and locked MCP SDK 2.3.0 was qualified against the Raggard local tool pair.
The host was installed from the upstream frozen core + `mcp` extra (88 packages;
no optional providers, gateway bootstrap, paid model, or remote MCP). The
upstream lock SHA-256 is
`82157d14896c0cbef8887584ad78fc2972513415ea4abfb7d3c5778e9714e695`.
The actual run had a loopback-only network namespace, read-only Hermes and
Raggard source mounts, an isolated writable workspace and stripped environment;
no ordinary profile, credentials, provider or model access. The CLI version
report identified v1.1.2 and its update metadata lookup was blocked by the
network isolation.

- Official `hermes mcp test raggard_pilot` exit 0, actual stdio discovery;
  startup advertised the three server tools.
- The host's actual `discover_mcp_tools` and `registry.dispatch` registered
  exactly `mcp__raggard_pilot__context_search` and
  `mcp__raggard_pilot__context_read`. No legacy query, resources or prompts
  registered for this profile. This is a direct invocation of the pinned
  internal Hermes client path, **not** a model conversation or stable public
  Hermes programming API.
- Across two synthetic authorized files: metadata-only search, exact selected
  read, compact two-source excerpts with independent byte-range and digest
  checks, genuine miss, forged ID, denied decoy, stale changed file and revoked
  search/read all passed. The selected citation was line 2, UTF-8 bytes
  `[11,35)`, SHA-256
  `72999ac554cf47388860dbc231e84f6d443f1faec4be4c63563001452ae7e38a`.
- Actual tracked Node stdio child shut down; a fresh official CLI process
  rejected the withdrawn catalog, exit 1. No old grant was restored. No owned
  fixture process remained. The final repository harness also refused to start
outside its required isolation, exit 2 before creating a fixture, and removed
its entire ephemeral fixture directory after the successful run.

Use the optional [Hermes host smoke](../../nexus/tests/context-evidence-hermes.py)
to repeat this qualification: it creates its own synthetic notes, decoy, grant,
HOME and HERMES_HOME in a fresh private scratch directory. It does not install
Hermes, invoke a model, read an ordinary profile or start a gateway. It's
intentionally pinned to the reviewed release/source and SDK, requires its
supported Python 3.14 family (the actual run and recipe use 3.14.11), and fails
closed if environment, network or private PID-namespace validation fails.

Prepare a clean disposable Linux lab first. Download only official release
source and its frozen core-plus-MCP dependencies, with Python 3.14.11 already
available (a managed `uv python install 3.14.11` may be performed in the same
isolated lab for this purpose). For example, from a trusted Raggard checkout:

```sh
# Run in a new disposable lab shell; stop if a pin/check fails.
set -eu
RAGGARD=$(pwd -P)
LAB=$(mktemp -d)
chmod 700 "$LAB"
UV=$(command -v uv)
NODE=$(command -v node)
mkdir -m 700 "$LAB/home" "$LAB/python" "$LAB/uv-cache" "$LAB/scratch"
git clone --depth 1 --branch v1.1.2 --single-branch \
  https://github.com/NousResearch/hermes-agent.git "$LAB/hermes-agent"
HERMES="$LAB/hermes-agent"
test "$(git -C "$HERMES" rev-parse HEAD)" = d8778557d325ba4ad5c7da02ec9717c7e7b72e66
printf '%s  %s\n' '82157d14896c0cbef8887584ad78fc2972513415ea4abfb7d3c5778e9714e695' "$HERMES/uv.lock" | sha256sum -c -
(cd "$HERMES" && env -i HOME="$LAB/home" PATH="$(dirname "$UV"):/usr/bin:/bin" \
  UV_PYTHON_INSTALL_DIR="$LAB/python" UV_CACHE_DIR="$LAB/uv-cache" \
  UV_SYSTEM_CERTS=1 "$UV" python install 3.14.11 && \
  env -i HOME="$LAB/home" PATH="$(dirname "$UV"):/usr/bin:/bin" \
    UV_PYTHON_INSTALL_DIR="$LAB/python" UV_CACHE_DIR="$LAB/uv-cache" \
    UV_PROJECT_ENVIRONMENT="$LAB/venv" UV_SYSTEM_CERTS=1 \
    "$UV" sync --frozen --no-dev --extra mcp --python 3.14.11 --no-python-downloads)
```

Verify the release and dependency lock before use. The actual host test runs
with network isolation; use a disposable VM or filesystem sandbox that exposes
only the trusted source, executable, system runtime and the writable lab. On
a suitable Linux lab with `unshare` and `bwrap`, the equivalent isolated launch
is below. The smoke requires the loopback-only namespace and `bwrap` as PID 1
so child-process checks cannot inspect an ordinary host process list. It does
not mount the ordinary home directory. If these isolation
facilities are unavailable, stop and use a suitable disposable lab; do not relax
host permissions. Use an absolute Node 24+ executable and ensure its directory
is reviewed for the read-only bind (the exact test mounted its Node runtime).

```sh
NODE=$(realpath "$NODE")
unshare -U --map-current-user -n bwrap --unshare-pid --unshare-ipc --unshare-uts \
  --new-session --die-with-parent --ro-bind /usr /usr \
  --symlink usr/lib /lib --symlink usr/lib64 /lib64 \
  --symlink usr/bin /bin --symlink usr/sbin /sbin \
  --dev /dev --proc /proc --tmpfs /tmp --tmpfs /home --dir /etc \
  --ro-bind /etc/passwd /etc/passwd --ro-bind /etc/group /etc/group \
  --ro-bind /etc/os-release /etc/os-release \
  --bind "$LAB" "$LAB" --ro-bind "$HERMES" "$HERMES" \
  --ro-bind "$RAGGARD/nexus" "$RAGGARD/nexus" \
  --ro-bind "$(dirname "$NODE")" "$(dirname "$NODE")" \
  --chdir "$LAB" --clearenv --setenv HOME "$LAB/home" \
  --setenv PATH "$LAB/venv/bin:/usr/bin:/bin:$(dirname "$NODE")" \
  "$LAB/venv/bin/python" -I -B "$RAGGARD/nexus/tests/context-evidence-hermes.py" \
  --hermes-checkout "$HERMES" --node "$NODE" --scratch-dir "$LAB/scratch"
```

This qualifies Linux local host discovery and deterministic tool dispatch only.
Actual model tool selection/conversation, an ordinary configured gateway,
Windows Hermes and any maintained NeMo host remain separate acceptance work.
Older Hermes 1.0.8 discovery tests remain documented in the repository's
[prior disposable Hermes procedure](../../openspec/changes/rg-eval-hermes-stdio/verification.md#connect-and-undo-after-separate-permission).
No model or provider setup is required for this smoke.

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
for the full set of supported paths; Windows Hermes, actual model/gateway and
selected maintained NeMo host acceptance also remain open.

The public repository's existing Foundation pull-request workflow first ran
a narrowly scoped **Windows evidence (targeted)** job on the standard hosted
`windows-2025` image, with Node 24.14.0, a frozen npm install (no lifecycle
scripts), and disposable hardlink/junction probes before the same two test
files. This is a separate qualification path: a passing administrator VM is
not evidence of ordinary-user ACL behavior or a full Windows/browser pass.
A failed probe remains a job failure even if the targeted tests run. The job
has read-only repository permissions, no uploaded artifacts, no dependency
cache, and is scheduled only when the pull-request event reports a public
repository (standard hosted runner compute is
[free in public repositories][public-runner-billing]). Check the
actual job result on the exact candidate; this definition alone is not a pass.

The subsequent **Windows evidence and browser acceptance** job on the same
standard VM broadens that gate to the existing complete Nexus JavaScript
functional suite (without coverage; Linux retains its unchanged strict
threshold), Python 3.12.10 Nexus unittest suite launched from the repository
root with both import roots, and the lockfile-pinned
Playwright 1.60.0 Chromium headless shell 148.0.7778.96. It runs the actual
connected parity, source approval/recovery and offline sample workspace
journeys independently when their prerequisites succeed. The browser uses
synthetic local fixtures; screenshots remain on the disposable VM, not
uploaded. These are candidate checks, not claims of success before observing
their completed results.

Actual hosted administrator VM results:

- The [targeted run](https://github.com/mmarti8895/raggard/actions/runs/53046040178)
  on `6cf0c6afda20738154e8a139d621ea87c45d31fa` passed both link capability
  probes and 21 tests with one expected POSIX FIFO skip. It did not establish
  ordinary-user ACL behavior.
- The [expanded run](https://github.com/mmarti8895/raggard/actions/runs/53047836667)
  found 489 JavaScript passes, 44 failures and one POSIX skip. The
  temporary-directory alias and launcher with multiple Node executables were
  real portability issues. Fresh synthetic test fixtures now use a canonical
  temporary parent; production path and ACL checks are unchanged, with
  redirected-parent denial still tested. PowerShell selects the first Node
  application; the actual duplicate-executable regression passed.
- The [follow-up run](https://github.com/mmarti8895/raggard/actions/runs/53049209949)
  on `9ca8c19557fe634ffc83350b8dff5a4300e79955` confirmed the temporary path
  differed from its native path, 529 JavaScript passes, four failures and one
  POSIX skip, and all 272 Python tests passed. Connected source approval,
  exact citation, stale recovery and offline workspace Playwright journeys
  passed in desktop/tablet/phone viewports. CLI/HTTP/MCP/Python/Playwright
  parity advanced through pinned evidence, denial, withdrawal/reconnect,
  and long-section withdrawal/restart; **full parity failed** at the protected
  CLI `sources` lifecycle (return code 3 instead of 0). The four remaining
  JavaScript failures are the protected grant lifecycle and actual private ACL
  inspection cases, not isolated UI failures.
- Two bounded actual synthetic ownership diagnostics
  ([first](https://github.com/mmarti8895/raggard/actions/runs/53050258611),
  [corrected retry](https://github.com/mmarti8895/raggard/actions/runs/53051371874))
  did not yield ACL metadata. In the corrected retry the temporary fixture and
  protection completed, but the protected-directory metadata subprocess
  timed out at 10 seconds; cleanup completed. The owner/DACL cause remains
  unverified. The transient diagnostic was removed from the permanent job;
  the complete functional and Playwright checks remain required. No owner
  checks or ACL policy were relaxed.

**Windows protected grant retirement/reuse is not qualified.** A passing
browser workflow or targeted grant query must not be treated as full Windows
acceptance. Use Linux for the scoped pilot qualification path; do not deploy
or approve a Windows protected-grant lifecycle until its actual supported
user/ACL environment and all gates are verified.

[public-runner-billing]: https://docs.github.com/en/actions/concepts/billing-and-usage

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
- [ ] For Hermes local stdio, use the [optional isolated host smoke](#actual-hermes-model-free-host-acceptance-2026-12-31)
  for real discovery, filtered registry dispatch and revocation. For each other
  chosen host (or if testing actual model selection), run a separately authorized
  disposable test with the client and approved model; no claims from a config
  fragment or registration check alone.
- [ ] Review dependency/security findings, license and human release decision.
  The owner must approve any public release or distribution rights. The wider
  service remains blocked by the existing production gate.

If an unapproved source appears, stop the affected subprocess, withdraw the
grant, preserve only reviewed redacted diagnostic evidence, verify no further
reads, and seek a new owner-reviewed grant. If a search is blocked because a
file or grant has changed type (for example, a POSIX named pipe), restore a
regular reviewed file at a **new grant location** after investigation; don't
wait for a writer or bypass source checks. Keep the previous grant vacant.
