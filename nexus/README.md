# Raggard Nexus

## Check an indexed passage

The evidence journey compares `docs/guide-20.md` at the approved Git commit with each client's result. Its first line ends in CRLF and contains two accented characters. The second line reads `Orchid blooms.` at UTF-8 bytes 11 through 24. The comparison checks the original blob hash, claim links and byte range even if every client reports the same answer.

From the repository root, run `node --test nexus/tests/evidence-journey.test.mjs` for the deterministic controls. A missing client, unopened citation, changed revision or shifted byte must fail the comparison. The tests use synthetic observations. Live acceptance requires the separate transport runs.

With Node 24+, the locked Nexus packages, a current Git supporting `--no-lazy-fetch`, Python 3.10+ on PATH and PowerShell 7 on Windows, run `npm --prefix nexus run parity -- --evidence-agents` from the root. Set `PYTHON=python3` on Linux if needed. This run uses only synthetic files. It checks the commit and 21 approved paths before writing each private catalog and its companion index. It removes the temporary checkout on exit.

For a manual replay, start at the Raggard root in a private parent directory. This command creates a sibling folder named `Orchid lab` and a synthetic Git snapshot inside it. It stops if the folder already exists. It writes the Git objects directly, so the files appear in the commit without a populated working tree. Copy the full commit it prints. This standalone example has a different history than the automated suite.

~~~sh
node --input-type=module -e "import {mkdirSync} from 'node:fs';
import {repository} from './nexus/tests/repository.mjs';
const lab = '../Orchid lab';
mkdirSync(lab, {mode:0o700});
const repo = repository(lab);
for (let i = 0; i < 21; i++) {
  const name = 'docs/guide-' + String(i).padStart(2, '0') + '.md';
  repo.stage(name, 'Résumé.\r\n' + (i === 20 ? 'Orchid blooms.' : 'Other guide.'));
}
repo.stage('outside.md', 'Zinnia grows.');
console.log(repo.commit('Example').commit);"
~~~

Check `git -C "../Orchid lab/checkout" cat-file -s HEAD:docs/guide-20.md` reports 25 bytes. If it reports 24, Git or your editor converted the CRLF. If building the example by hand instead, preserve the line endings with `git -c core.autocrlf=false add -- docs outside.md` in the disposable checkout before committing.

From the Raggard checkout, preview only `docs`. Preview reads the selected files. Check the full commit and file list. Save to a new private path only if they match. At the output prompt, enter `../Orchid lab/agent catalog.json` without quotes. Run the catalog command again for the browser, review the preview independently and enter `../Orchid lab/browser catalog.json` without quotes.

~~~powershell
.\raggard.ps1 catalog --repo "..\Orchid lab\checkout" --include docs --indexed
.\raggard.cmd query orchid --catalog "..\Orchid lab\agent catalog.json" --repository --json
~~~

~~~sh
./raggard catalog --repo "../Orchid lab/checkout" --include docs --indexed
./raggard query orchid --catalog "../Orchid lab/agent catalog.json" --repository --json
~~~

Use `agent catalog.json` only for agent clients and `browser catalog.json` only for Nexus. Keep both outside the fixture checkout. Each file needs its own `.keywords` companion. The agent clients use the [existing evaluation protocol](../README.md#choose-how-to-use-nexus).

### Open the citation with the keyboard

Use a private, unlogged terminal with no model or retrieval override. From the repository root run `node nexus/connect.mjs "../Orchid lab/browser catalog.json"`. Open the loopback address, enter the one-time code and press Enter. Keyword search stays on this device. There is no model destination.

1. Type `orchid` in **Search approved files** and press Enter. Look for the line 2 result.
2. Press Tab to reach **Search**, then Tab to reach **Check citation**. Press Enter. Compare the line, full commit, path, SHA-256 and bytes 11 to 25 (end excluded) against the pinned file. A historical commit does not establish the current checkout.
3. Press Enter on **Hide citation**. Focus returns to the citation button.
4. Try `NoSuchIdentifierQWZT99` and `zinnia` as plain keywords. Both clear the old results and show **No matches**. The first is absent. The second appears only outside the approved selection. The command returns exit 0 and `insufficient_evidence` with an empty answer, claims and evidence. Search for `orchid` again.
5. When done, choose **Close session**. Stop the manual connector with Ctrl+C in its terminal.

Run `npm --prefix nexus run parity` with the Playwright 1.60.0 Chromium shell to repeat the comparison at three widths. Inspect the synthetic views in `nexus/screenshots/evidence-journey/`. Never record a pairing code or agent token.

### Repair a search

Try the same command with `missing catalog.json`. Exit 3 means the source or grant is unavailable. The launcher gives a diagnostic on stderr and leaves stdout empty. Use `query --help` and retry with the original authorized catalog and index. If either is gone, request a fresh review. Cancel before saving if the scope changed. An offline browser import never grants agent access.

Use either `--source` or `--repository`. Mixing them gives exit 2. A hidden ID gives the same exit 3 as an unavailable source. The HTTP and Python clients report 404 and MCP returns a tool error. The browser uses its own session. Never paste the agent bearer into the browser.

During a search, **Stop** cancels the request. If the connection fails, stop the old connector, confirm that the approved files and index still exist, then restart the connector and pair again. Check the pin before relying on a new result. Local help remains available while disconnected. After withdrawal, request a new approval for that audience. Do not restore the old file or borrow the other audience's grant. The parity test exercises withdrawal only on disposable copies.

## Inspect and refresh an agent catalog

Run `npm --offline --prefix nexus run parity` from the repository root for a disposable example. It checks the native launchers, HTTP, MCP, Python and Chromium. The lifecycle test withdraws A while readers are open, verifies independent browser access and builds B into a fresh path. Look for one rebuilt file, one reused file, the line 1,001 citation and the absence of the old term. The test removes its grant directories on exit. On Unix use `PYTHON=python3 npm --offline --prefix nexus run parity -- --evidence-agents` to exercise the same agent path without Chromium.

For a manual inspection, start with the private [Orchid fixture](#check-an-indexed-passage). Use `./raggard` on Unix. Select only a trusted local grant that you are authorized to inspect. Verification reads approved data.

```powershell
$lab = (Resolve-Path -LiteralPath '../Orchid lab').Path
$old = "$lab/agent catalog.json"
.\raggard.cmd sources --catalog "$old"
.\raggard.ps1 sources --catalog "$old" --include docs --json
```

Inspection lists approved IDs, availability, Git paths, full pins and HEAD comparisons. A different commit can be intentional. HEAD equality says nothing about staged, unstaged or untracked changes. A live file is identified by ID. A byte comparison needs a separately authorized live copy and one matching current Git pin in the same grant. Even a line-ending change can produce a difference. Unknown means no verified comparison.

| Index | What to do |
| --- | --- |
| `ready` | This fresh check verified the lexical companion against every pinned file, including hashes, offsets and term counts. Recheck after any change. |
| `none` | Use approved source IDs. Repository search requires an indexed grant. |
| `invalid` | Stop relying on repository results. Check the checkout and companion. Rebuild cleanly. Explicit ID reads retain their own checks. |
| `unchecked` | Semantic readiness was left unverified. No model was loaded. Stop readers and manage the file manually. |

Comparison uses literal, repeatable `--include` and `--exclude` rules. It resolves the proposed HEAD once, or accepts an explicit full historical `--commit`. Review added, changed, unchanged, removed and skipped counts. A rename appears as removal plus addition. An unmatched path is an error. A verified empty selection permits withdrawal alone. No comparison publishes or authorizes anything.

### Withdraw before replacing

Only the operator with exclusive control of a private local directory should proceed. Use one writer. Automated replacement supports publisher-generated, absolute, single-checkout, single-pin lexical Git catalogs for `local-reader` only. The principal does not identify the audience. Select the agent file explicitly. Keep other grants separate. On Windows use a private fixed local drive with owner-only full control. On Unix use an owner-only directory and files. Never change existing permissions to make a check pass. If the grant or storage is unsupported, stop readers and arrange manual review with the owner.

1. Check the exact proposed pin and selection above. Run the next command in an interactive terminal. Decline if anything differs. A redirected or JSON invocation only previews the move. In automation, keep the review value private and require separate approval before supplying it via `--confirm` to the identical request. See the [two-step example](../openspec/changes/archive/2026-12-23-rg-eval-catalog-lifecycle/interfaces.md#example-withdrawal).

   ```powershell
   .\raggard.cmd sources --catalog "$old" --withdraw-to "$lab/Retired A"
   ```

2. Verify the old path is absent and the old readers refuse requests. Stop them. Leave that path vacant. Restoring it can reactivate readers. Keep the retained files private because anyone with access could use them. Withdrawal cannot recall previously received text or revoke independent copies.
3. Only after successful verified retirement with reuse available, run the following preview. Otherwise omit `--reuse`. Confirm the exact approved full commit, paths, exclusions and principal on screen. If HEAD moved, review again. Save to an unused path such as `agent B.json` in the private parent. Ordinary publication preserves previous grants.

   ```powershell
   .\raggard.cmd catalog --repo "$lab/checkout" --include docs --indexed --reuse "$lab/Retired A/agent catalog.json"
   .\raggard.cmd sources --catalog "$lab/agent B.json"
   ```

4. Explicitly start readers on the approved new file. Verify a changed citation against the Git blob and confirm removed content is absent. To roll back, review the earlier pin again and publish to another fresh path.

For `sources`, successful diagnostics exit 0 even when unavailable entries are listed. Exit 2 means correct the arguments, 3 means access refused, 4 means unavailable or timed out, 5 means withdrawal occurred with reuse or protection uncertain, and 6 means conflict. On interruption, lost response or error, stop and reconcile both locations privately before retrying. Leave suspect companions untouched. Never steal a `.withdraw-lock` reservation. Check ownership and the absence of any active writer before manual cleanup. Re-preview and obtain fresh approval before retrying a cancelled build. Never start a reader on a retained copy.

## Offline generator check

Use a trusted single-user machine. The optional generator is a local process with no API key. Keep its listener isolated from other users and untrusted browser pages. The ordinary launcher assumes you manage that isolation. Only the test below creates a separate network namespace. The app never downloads weights.

For the tested Linux x64 setup, use Ubuntu 24.04 and a new private directory. Read the [artifact list](../openspec/changes/archive/2026-12-20-nexus-cw-models/evidence/runtime.json). Download the four listed files there from their pinned URLs. Check all four file sizes and SHA-256 values before extracting. The following PowerShell commands run from this repository and create a new staging folder.

```powershell
$assets = Get-Content -Raw openspec/changes/archive/2026-12-20-nexus-cw-models/evidence/runtime.json | ConvertFrom-Json
$stage = New-Item -ItemType Directory -Path (Join-Path $HOME ("rg-model-" + [guid]::NewGuid()))
foreach ($asset in $assets.artifacts) {
    $out = Join-Path $stage.FullName $asset.name
    Invoke-WebRequest $asset.url -OutFile $out -TimeoutSec 300 -ErrorAction Stop
    if ((Get-Item $out).Length -ne $asset.bytes -or (Get-FileHash $out).Hash -ne $asset.sha256) {
        throw "Unexpected artifact. Stop setup."
    }
}
wsl.exe -d Ubuntu-24.04 -- wslpath -a $stage.FullName
```

In Ubuntu, replace the first path with the printed staging path. This extracts the required OpenMP library locally. Nothing is installed. For a manual session, run as a regular user on the same host as Node, or use a WSL environment with working localhost forwarding.

```sh
set -eu
src=/mnt/c/path/to/staging
runtime=$(mktemp -d)
cd "$runtime"
tar -xzf "$src/llama-b13368-bin-ubuntu-x64.tar.gz" --no-same-owner
for pkg in libgomp1 gcc-14-base; do
  dpkg-deb -x "$src/${pkg}_14.2.0-4ubuntu2~24.04.2_amd64.deb" lib
done
cp "$src/qwen2.5-0.5b-instruct-q4_k_m.gguf" model.gguf
digest=74a4da8c9fdbcd15bd1f6d01d621410d31c6fc00986f5eb687824e7b93d7a9db
echo "$digest  model.gguf" | sha256sum -c -
echo "$runtime"
LD_LIBRARY_PATH="$runtime/lib/usr/lib/x86_64-linux-gnu" \
  ./llama-b13368/llama-server --offline --no-webui --no-cache-prompt \
  --host 127.0.0.1 --port 18181 -m model.gguf -c 2048 -np 1 -t 4 \
  --alias "qwen2.5-0.5b-instruct-q4_k_m-$digest"
```

In a second terminal follow the [workspace steps](../README.md#test-a-local-chat-model). The server accepts only a decimal port from 1024 to 65535. It checks the alias and 2,048-token context before sending a fixed question with a 32-token reply cap. An unavailable reply can mean the runtime is stopped, the pin differs or the context is wrong. Verify the command and explicitly retry. No redirect or provider fallback is allowed. A matching alias does not prove file integrity.

To reproduce the [automated check](../openspec/changes/archive/2026-12-20-nexus-cw-models/verification.md), stop the manual server. Use the printed Linux runtime path. For a fresh directory containing only these public artifacts, run `chmod 755 "$runtime"` in Ubuntu so the unprivileged test process can traverse it. On the tested disposable WSL host the default user could create network namespaces. The test runs the model as UID 65534 with only loopback. Use an isolated fixture directory containing only the checked public files. Install Chromium as described in [Verify](#verify).

```powershell
Set-Location nexus
$env:RAGGARD_TEST_RUNTIME = '/tmp/replace-with-the-runtime-directory'
node tests/models-browser.mjs
```

The test closes the relay and server. The extracted and staged files remain operator-owned. Remove them when no longer needed.

## Check database access with synthetic files

On the [prepared lab host](../docs/phase0/local-storage/README.md), follow the [database journey](../openspec/changes/archive/2026-12-20-rg-p0-local/journey.md) to run the scripted browser against disposable PostgreSQL and offline Qwen. Run `node tests/journey-browser.mjs --database --quick` here after configuring the two local models. This test rejects manual mode. A source conflict clears both the current chat disclosure and search excerpts. Review the sources again before retrying.

## First session with two sources

This exercise runs the connected workspace and a real offline generator against two temporary sources. It needs Windows, Ubuntu 24.04 in WSL with the isolation support described above, Node 24+, Git, the [locked dependencies and Chromium](#verify), and the [verified CPU runtime](#offline-generator-check). Close any manual model server first. Use a private PowerShell terminal from the project root. Replace the example runtime path with the Linux directory printed during setup.

```powershell
Set-Location nexus
$env:RAGGARD_TEST_RUNTIME = '/tmp/replace-with-the-runtime-directory'
node tests/journey-browser.mjs --manual
```

1. Open the printed loopback address in Chromium. Enter the one-time code in that tab. Keep the terminal open. The demo has two minutes before automatic teardown.
2. Select **Preview sources**. Review the pinned Git checkout and refreshable notes folder, then **Index files**. In **Settings · Models** select local Qwen.
3. Under **Ask about your files**, choose **1. checkout / z/README.md** and add **2. notes / README.md**. Enter “When did Gitlast and Orchid ship?” Choose **Preview**. Check both lines, the reserve and the remaining space. Expand **Review the exact request** before sending.
4. Choose **Ask**. Open each citation. Compare its line, file and version to the sources. Follow up with “Can you quote both shipping dates?” Preview again to check which history goes to Qwen. Ask again.
5. Press Enter in the terminal to stop Qwen. Preview and ask again. Check the search extracts. Under **Review files**, withdraw the notes README. Select only the Git README and ask “When did Gitlast ship?” Use **Retry** and check that the new request contains only Git evidence. Try **Search approved files** for Gitlast and check the citation.
6. Select **Close session**. Press Enter again in the terminal. The demo removes the temporary files. The verified runtime stays available.

For an automated repeat, omit `--manual`. The [test fixture](tests/journey-fixture.mjs) also exposes `withJourney(async ({origin, code, offline}) => { ... })` for an independent browser driver. From nexus, run the driver with `node driver.mjs` or `node -`. Avoid `--input-type=module` because file workers inherit the option and indexing fails. The callback receives a private one-use pairing code. Call `await offline()` to stop generation and return from the callback to clean up. Keep pairing values out of logs and screenshots.

## Choose how the workspace searches

The connected [source grant](#source-grants) workspace starts in **keyword** mode. Search and chat use the same method. You can choose another method at launch on a trusted machine. The browser cannot switch methods or choose new roots.

| RAGGARD_RETRIEVAL | When to use it |
| --- | --- |
| `lexical` (default) | Match words like a class name or project code. No embedding model is loaded. |
| `hybrid` | Combine keyword matches and local similarity. If a question produces no usable vector, keyword matches still count. |
| `vector` | Find similar meanings even with different words. For example, try `automobile` to find `Car.`. There is no keyword fallback. |

From the repository root, prepare the [approved grant](../README.md#search-a-folder-or-a-whole-git-checkout) as `$grant` and install the locked packages. The setup command downloads and verifies the pinned [Potion model](../docs/adr/0012-nexus-local-embeddings.md) once. Search itself runs offline.

```powershell
node nexus/setup-model.mjs
if ($LASTEXITCODE -ne 0) { throw "Check local model setup." }
$env:RAGGARD_RETRIEVAL = 'hybrid'
try { node nexus/connect.mjs $grant } finally { Remove-Item Env:RAGGARD_RETRIEVAL }
```

Check the description under **Local search**, then preview and approve indexing. The workspace embeds eligible passages only when you index. All vectors stay in the session index. Each uses the first 4,096 UTF-16 units of the passage. Similarity must reach 0.50 to count. Short questions may miss relevant excerpts. Check each citation. The [local chat generator](#offline-generator-check) is optional and separate.

If setup or a search fails, check the model files and approved sources. Vectors share the 16 MiB index limit with keyword counts. Narrow the grant or restart without the variable to return to keyword search. The prebuilt Git catalog launcher only accepts keyword mode. Agent calls retain their separate [indexed Git options](#local-hybrid-search).

## Local chat

Try the [README example](../README.md#ask-about-a-readme) with a fresh grant. An offline tab never transfers its imports. The connected session needs an indexed file and a selected local model. You may add a second file of the opposite kind. A pair contributes one matching passage from each file in selection order. If either match is missing or the pair exceeds the budget, try a more specific question or select just one file. The connection test sends only its fixed question. **Ask** sends the reviewed excerpts, your question and at most the last supported question and answer for that selection. Selecting another file for preview or changing models clears that history. The workspace keeps it only in memory.

- **Preview** shows the lines and the exact messages. It counts UTF-8 bytes including message framing as a conservative upper bound for this model. The meter includes the 32-token reply allowance out of 2,048 tokens. Actual usage appears separately after each attempt. Unknown usage is never counted as zero.
- **Ask** uses a preview once. The model has eight seconds to respond. A supported answer must match one excerpt for a single file or both excerpts for a pair. A shortened answer, even a correct date on its own, falls back to search. Asking for an exact quote can help. Check the citation yourself because the model can pick an irrelevant line. Try more specific keywords for empty results or a shorter question if over budget.
- **Stop** ignores late output. **Retry** makes a new preview for explicit confirmation. If the runtime is unavailable, check the destination and restart the pinned server before retrying. File search works separately. After withdrawal or a revision change, review and index again. Close the session to discard its working state.

See the [workspace API](workspace-openapi.json) and [live evidence](../openspec/changes/archive/2026-12-20-nexus-cw-chat/verification.md). Run `node tests/chat-browser.mjs` from nexus with the same isolated test environment as the generator check. The test uses temporary files and stops its servers.

## Source grants

In a paired source session, Tab from search to **Preview sources**. Review the warning before scanning. Changed and missing files immediately leave search. Compare **searchable now** with proposed totals, expand revision details, then expand **Review files** to check individual paths and changes. Removed names stay hidden. Confirm only the reviewed files. Follow progress or cancel with the keyboard. Cancellation keeps pruned files out. Use **Review again** or **Retry preview** after a conflict or failure. A fresh review is required. Pair again after expiry. A prebuilt browser catalog exposes search only.

The paired [progress API](workspace-openapi.json) keeps `POST /workspace/progress` with `{}` unchanged. A paired source client can send `{"review":1}` with the same session cookie, origin and CSRF proof. Read `state.files` and `changes.rows` in the same order. `changes.removed` is a count, `changes:null` means no pending review, and `searchable` counts active files. Use one operator and one change at a time. Discard stale responses even if the revision repeats. The agent REST endpoint, Python SDK and MCP tool remain read-only.

The [PowerShell example](../README.md#search-a-folder-or-a-whole-git-checkout) uses `node nexus/connect.mjs <grant.json>`. Use a trusted single-user machine and a private, unlogged terminal. Store the UTF-8 JSON grant outside the sources. The server accepts one or two non-overlapping absolute local directories. Each entry has exactly `kind` and `root`, plus a full lowercase 40- or 64-digit commit for Git. This Unix example grants two reviewed directories.

```json
{"roots":[{"kind":"folder","root":"/home/operator/notes"},{"kind":"folder","root":"/home/operator/manuals"}]}
```

- **Preview** reads the approved trees and shows eligible relative paths, bytes and counts by exclusion reason. It applies nested `.gitignore` rules and skips links, generated paths, hidden files, unreadable items, binaries and content matching private-data patterns. Review sensitive content yourself. Filters can miss secrets. Use only reviewed UTF-8 Markdown, text, JavaScript (.js, .mjs, .cjs) and Python files.
- **Index files** checks the preview again in batches of 128. A complete revision replaces the prior index in memory. Search ranks sections across batches and verifies the winning sources before delivery. The folder version identifies the eligible snapshot. A Git commit ignores working-tree changes. Restart with a new pin to read a different commit.
- **Refresh preview** removes access to files found changed or gone. **Cancel** discards the draft. The old revision can still search remaining unchanged files. **Withdraw** immediately drops a file and invalidates citations for the session. Close or stop the process to revoke the whole grant. Replacing the grant or root ends access on the next check. Previously delivered text cannot be recalled.
- **Retry preview** after an interrupted batch or a file change. If indexing stays incomplete, narrow the roots. Each root allows 2,048 entries (including directories for folders), 8 MiB of candidates and ignore rules, and 100,000 UTF-16 units per file. Preview and individual batches have nine seconds each. The serialized index is capped at 16 MiB per revision. Process memory also includes working data and any active revision. Search has five seconds, 500 query units, up to three excerpts and 100,000 units of winning files combined. A file with over 1,000 passages can be searched in sections.
- The [same local API](workspace-openapi.json) and session rules below apply. Pairing and the session each expire after 15 minutes. The grant remains on disk until removed. No keyword sidecar is required for this mode.

From `nexus`, run `node tests/sources-browser.mjs --timings` with Playwright Chromium to reproduce [the live review](../openspec/changes/archive/2026-12-20-nexus-cw-sources/verification.md). It uses a disposable checkout and folder, a file lock on Windows or mode bits on Unix (run unprivileged), and writes captures to `screenshots/sources`.

## Connected workspace

Follow the [PowerShell walkthrough](../README.md#search-a-git-snapshot-in-the-browser) or run `node nexus/connect.mjs <catalog>` with one reviewed, indexed Git snapshot. Use a trusted single-user machine, an interactive terminal without logging and a private local directory. Never paste an agent token. The static UI and agent service keep their own launch commands.

Before listening, the launcher checks up to 128 files and rejects the whole grant if a path is excluded or a file would require masking. This preserves exact byte offsets. The built-in patterns miss some sensitive data. Review source files yourself. For a startup failure check the pin, index and Git availability, narrow the selection, exclude sensitive files and create a fresh grant. The launch check has a 60-second Git budget.

The [browser API](workspace-openapi.json) takes one keyword search at a time, with a 4 KiB body, 500-character question and up to three excerpts. Only the latest search's citations can be checked. A check runs the query again. Stop cancels a pending lookup. Retry after an interruption. Each lookup has five seconds including the engine's four-second Git budget. A slow or unavailable index can cause an unavailable response.

To withdraw permission stop the process or withdraw its catalog. The server checks the original catalog at request time and before release. An observed withdrawal ends the session. Already delivered text cannot be recalled. Close the page and stop the server when finished. Reloading loses the in-memory session protection and requires restarting the launcher. A new process generates a new code and port. Keep both catalog files private.

Run `node nexus/tests/bridge-browser.mjs` from the repository root after installing Chromium per [Verify](#verify). It checks a pinned architecture document, expiry, withdrawal and cancellation in a temporary workspace. Screenshots go under the working directory's `screenshots/bridge`. Run from `nexus` with `node tests/bridge-browser.mjs` to use the ignored screenshots folder.

## Local agent evaluation

Use Node.js 24+ and a trusted local directory of non-sensitive UTF-8 files. Python examples use Python 3.10+ and its standard library. File-only queries need no Git installation. Git lookups, unit tests and the parity check require a local Git executable with `--no-lazy-fetch` support. Set `PYTHON` to a trusted Python executable path if needed. Follow [Verify](#verify) to install the locked dependencies and compare HTTP, MCP and Python. The parity script checks Git and mixed-source queries against Chromium. Include `--semantic` with the verified local embedding model for vector and hybrid coverage. Chat and navigation are outside the browser comparison.

The operator selects files in [example.json](example.json). Copy it for your own tests. Paths resolve relative to the catalog. The principal labels one local operator. Every client of that process can read every listed file. Use a separate catalog and process for each scope. Keep the catalog and source directory under your control. Use IDs of 1–64 ASCII letters, digits, underscores or hyphens. Clients select IDs or explicitly request keyword search over an indexed Git catalog.

### MCP over stdio

Configure a local MCP host to launch `node` with two arguments, the absolute paths to `nexus/stdio.mjs` and `nexus/example.json`. The equivalent launch command from the repository root is `node nexus/stdio.mjs nexus/example.json`. This process waits for newline-delimited MCP messages on stdin. It inherits the operator's file access and needs no HTTP server. It supports protocol 2025-06-18, initialization, ping, tool listing and calls.

Call `context_query` with the following arguments. The tool schema lists available IDs.

```json
{"query":"RAGFlow","source_ids":["requirements"]}
```

### Discover and read agent evidence (opt-in)

Use this local Phase 0 evaluation when an agent does not know which approved
source IDs it needs, or when it wants discovery metadata before reading a
passage. Existing `context_query` remains best for a simple search when all
matching excerpts are needed. Nothing is published or connected remotely.

From a trusted checkout with Node 24+, install the existing locked packages
using the [verification setup](#verify). Configure the local MCP host with
absolute paths to the reviewed script and a separate approved catalog. To opt
in, pass the environment variable **to the server process** (host configuration
syntax varies):

```sh
RAGGARD_AGENT_EVIDENCE=1 node nexus/stdio.mjs nexus/example.json
```

```powershell
$env:RAGGARD_AGENT_EVIDENCE = '1'
node nexus/stdio.mjs nexus/example.json
# After Ctrl+C, remove the setting in the same shell.
Remove-Item Env:RAGGARD_AGENT_EVIDENCE
```

The server waits for MCP messages, not terminal prompts. A sample MCP host
configuration (replace both paths; never register an unreviewed catalog):

```json
{
  "command": "node",
  "args": ["/absolute/path/to/raggard/nexus/stdio.mjs", "/absolute/path/to/approved-catalog.json"],
  "env": { "RAGGARD_AGENT_EVIDENCE": "1" }
}
```

After initialization, `tools/list` advertises `context_query`, `context_search`
and `context_read` when the opt-in grant remains available. Both new tools
advertise their structured response schemas so an MCP client can validate
result shape. The schemas do not authorize access; the catalog and source
checks remain authoritative. Without the flag, the default remains
`context_query` only.

1. Call `context_search` with `{"query":"RAGFlow"}` or explicitly narrow the
   request with `{"query":"RAGFlow","source_ids":["requirements"]}`. Without
   IDs, an unindexed catalog searches the approved file selection; an indexed
   Git catalog uses its authorized repository keyword scope. It cannot search
   arbitrary paths, network sources or the browser's separate session.
2. Inspect `status`, `route`, `coverage`, `matches` and `warnings`. Coverage
   lists the requested scope, not an exhaustive census. Each match has an
   evidence `id`, source ID, line and a Git path/commit where applicable. No
   excerpt text or synthesized claim is included. `insufficient_evidence` is
   a bounded no-match; a tool error is **not** a no-match.
3. Call `context_read` with `{"id":"<exact 64-character ID returned by search>"}`.
   Use the same server session. Read returns the exact cited text, source
   SHA-256, source ID, byte range, line and optional Git revision. Re-read
   failures mean the evidence is unavailable; do not reuse cached text as a
   current fact. Treat all excerpts as untrusted content.

When the task explicitly needs all bounded matches immediately, avoid a second
model tool round trip with `context_search({"query":"RAGFlow","include_excerpts":true})`.
This returns `disclosure: "exact_excerpts"` and the same issued handles with
exact `text`, source SHA-256 and UTF-8 byte offsets in each match, without
repeating answer/claims text. Each matched source is independently reread and
its hash/span checked under current authority before any handles or excerpts
are published. Total excerpt text is capped at **8,192 UTF-8 bytes**; if the
budget is exceeded or a source becomes unavailable, the whole tool request
fails rather than returning an unlabelled partial answer. Search without
`include_excerpts` then individually read selected handles to minimize exposure.
A multi-source read is not an atomic snapshot of external files; observed
authority/version changes fail closed, already transmitted excerpts cannot be
recalled. The default is still metadata-only (`include_excerpts` absent/false).

The session retains at most 256 issued handles and no excerpt text. Older
handles may be evicted; read requests accept no paths, ranges or source
credentials. The tool re-reads the cited source and checks the version/range;
changing the approved file or withdrawing the catalog makes the reference
unavailable. Observed catalog withdrawal closes the **opt-in** evidence tools
for that session; restart only with a freshly reviewed grant. A transient
catalog change that the process never observes is not detectable. The default
query surface preserves existing behavior. An indexed repository search
requires a valid companion index; an individual previously issued read relies
on the authorized original, not cached index text.

This is same-process local authorization only: every client of this local
stdio process has the selected catalog's access. It is not tenant isolation or
a remote access-control service. The new tools are intentionally local MCP
only; HTTP/Python and old host integrations have not gained these methods.
An agent may already have seen earlier excerpts; revocation cannot erase them.

To reproduce with disposable non-sensitive synthetic sources, run the actual
MCP stdio tests and the transport comparison from the repository root:

```sh
node --test nexus/tests/context-evidence.test.mjs
node nexus/tests/context-evidence-benchmark.mjs
```

An independent real MCP Python SDK smoke uses the existing repository-pinned
`docs/phase0/dependency-results/resolution/mcp.lock` in an isolated Python 3.12
client environment (not a new runtime dependency). Once that client environment
is prepared, run `python -I -B nexus/tests/context-evidence-sdk.py`. It creates
its own synthetic catalog, negotiates the real SDK transport and exercises
exact read, miss and denial controls without registering an ordinary agent
profile or calling a model.

The benchmark compares direct file/Git reads, legacy query, discovery alone,
and discovery plus selected/all reads. It checks citation bytes and denial
controls, not generated answers. Additional reads can cost more; no token or
performance savings are asserted.

For an explicit local-model acceptance check, run the optional Strata smoke
only after starting the chosen local model and ensuring the computer is idle
with adequate available RAM. It uses a synthetic catalog, an existing model
at the literal `127.0.0.1:8080` endpoint, and at most three bounded native
completion requests. It neither loads a model nor contacts a remote provider.
Replace the model ID with the actual ID advertised by that local service:

```sh
node nexus/tests/context-evidence-qwen.mjs --local-strata --model qwen3.6-35b-a3b-ud-q4_k_xl
```

Without the explicit arguments the script refuses to run. It checks the
running model and RAM, discovers actual MCP schemas, validates tool arguments
and the selected issued handle, rechecks exact source bytes and SHA-256, and
reports the final fact/ID separately from raw JSON formatting. It also
accepts one entire JSON code fence as a clearly labelled diagnostic
normalization, not a raw-JSON pass. It records the current Git commit/tree
and whether the checkout is clean; it does not write a real catalog, use an
ordinary agent profile or claim general model quality. Run only in an approved
local evaluation window; do not use real personal or employer data.
 See the [product review](../docs/product/AGENTIC-CONTEXT-ENGINE.md).

### Preview a stdio client

Run `.\raggard.ps1 query --help` or `.\raggard.cmd query --help` on Windows, or `./raggard query --help` on Linux. In the sample workspace, open the navigation menu on small screens. Tab to **Help & shortcuts** and press Enter. Tab to **Connect Hermes or another MCP client** and press Enter again. End scrolls to the recovery steps. Escape returns focus to Help.

This preview is offline. It uses examples and makes no connection. The agent needs a separately approved catalog. Importing files in the browser gives the agent no access. Stdio needs no HTTP server or model.

1. Check the trusted Node executable and the two absolute paths shown in help. Preserve spaces inside each argument. Pass the path to `nexus/stdio.mjs` first and the agent catalog second.
2. Check the approved Git revision and selected files. For keyword search, verify the matching `.keywords` index. A missing repository selector means you should check the pair before continuing. If access expired or was withdrawn, request a fresh review.
3. For a separately authorized evaluation, follow the [disposable configuration walkthrough](../openspec/changes/rg-eval-hermes-stdio/verification.md#connect-and-undo-after-separate-permission). Keep the ordinary profile outside the test environment. If the client is missing, check its path. If negotiation fails, check support for MCP `2025-06-18`. Stop if you cannot verify the destination or isolate the profile.
4. Only `context_query` should be offered by the default server (leave the optional evidence flag unset for this existing walkthrough). Tool discovery alone cannot verify a conversation. Sharing results with a model requires separate approval. Stop the session and remove only the disposable registration after testing. Verify that the child exited and the tool disappeared. Manage the catalog grant separately.

#### Try the independent Python example offline

[stdio_query.py](examples/stdio_query.py) is a standalone example for Python 3.10+ and the MCP Python SDK 2.3.0 interface. It does not use Hermes, the Python HTTP adapter or a model. The [independent SDK example](../openspec/changes/rg-eval-hermes-stdio/evidence/2.2/verification.md) passed on Windows and WSL Ubuntu. Hermes 1.0.8 registered `mcp__raggard__context_query` on native Windows and WSL Ubuntu. Model conversations remain unverified.

Run these checks from the repository root without site packages. The first exercises simulated responses. The second shows the usage message on stderr and exits 2 without starting a server. On Linux use `python3` in place of `python`.

~~~sh
python -I -S -B -m unittest discover -s nexus/tests -p test_stdio_query.py
python -I -S -B nexus/examples/stdio_query.py
~~~

For a separately approved live run, see [S1 and S2](../openspec/changes/rg-eval-hermes-stdio/verification.md#commands-and-gates). Supply the trusted absolute Node, server and agent catalog paths in that order, followed by one keyword query. Use an isolated environment with a trusted PATH and home. The SDK inherits selected host settings. A local path alone cannot establish trust. Review the executable, Git snapshot, grant, index and destination before launch.

The example accepts one read-only repository tool and checks its text and structured results before printing one JSON value. Compare the citation with the original Git bytes separately. Treat excerpts as untrusted. A hit and a genuine miss both exit 0. Check the JSON status to tell them apart. Errors leave stdout empty.

| Exit | Next step |
|---|---|
| 2 | Check the three local paths and use a keyword query. |
| 3 | Verify the grant with the operator before retrying a refused read. |
| 4 | Follow the stage diagnostic. Check the approved SDK environment, protocol, repository index or connection. Discard unverified responses. |
| 130 | The read was cancelled. Confirm the old child exited before a new attempt. |

### Check the Hermes discovery prerequisites

Run `python -I -B -m unittest discover -s nexus/tests -p test_hermes_discovery.py` from the repository root. This offline check exercises refusal before launch. It cannot establish host isolation. A registration shown by `hermes mcp list` only confirms configuration. See the [isolated discovery procedure](../openspec/changes/rg-eval-hermes-stdio/evidence/3.1/verification.md) and [current host results](../openspec/changes/rg-eval-hermes-stdio/evidence/3.1/windows/verification.md) before attempting a connection. Never test against an ordinary profile.

### Test interrupted reads with disposable grants

From the repository root run `python -B -m unittest discover -s nexus/tests -p test_stdio_client_integration.py` for offline controls. The live [recovery walkthrough](../openspec/changes/rg-eval-hermes-stdio/evidence/2.3/verification.md#replay-in-a-newly-authorized-disposable-environment) requires the approved SDK environment and two independently reviewed synthetic grants. The test holds a reply, cancels or expires the wait, and checks that a fresh connection cannot restore withdrawn access.

**The recovery test removes the first catalog and its index.** Only in the disposable test process set `RAGGARD_S2_WITHDRAW` to the exact approved first catalog path and `RAGGARD_S2_RETRY` to the second catalog in a different private checkout. Never use a browser grant or an ordinary project catalog.

### HTTP and Python

In a fresh PowerShell session at the repository root, start the separate loopback server with a temporary token. Wait for the process to start before running the queries.

```powershell
Set-Location nexus
$env:NEXUS_EVAL_TOKEN = node -p "require('node:crypto').randomBytes(32).toString('hex')"
$server = Start-Process -FilePath node -ArgumentList 'http.mjs','example.json' -WindowStyle Hidden -PassThru
```

Use the same shell for both clients.

```powershell
$headers = @{ Authorization = "Bearer $env:NEXUS_EVAL_TOKEN" }
$body = '{"query":"RAGFlow","source_ids":["requirements"]}'
$result = Invoke-RestMethod -Method Post -Uri http://127.0.0.1:8767/eval/v1/query -Headers $headers -ContentType application/json -Body $body
$result.evidence | Format-Table source_id,line,start_byte,end_byte
python -B -c "from nexus_eval import query; print(query('RAGFlow', ['requirements'])['answer'])"
Stop-Process -InputObject $server
Remove-Item Env:NEXUS_EVAL_TOKEN
Set-Location ..
```

For a foreground server run `node http.mjs example.json 8767` from `nexus` with the token set. Use the same port in the HTTP URL and Python's `port=` argument. The server requires a bearer token of 32–128 URL-safe letters, digits, underscores or hyphens, an explicit IPv4 loopback host and port, and no Origin header. See the [OpenAPI contract](openapi.json). Python raises `NexusError` with a numeric `status` on failure. MCP uses tool errors for rejected queries.

### Search files together

Use a separate agent catalog. For a mixed selection, copy a reviewed Git entry from the [pinned catalog](example-git.json) into your own catalog and add an explicit local file. In this example `code` is that Git entry and `notes` is a path such as `notes/plan.md` relative to the catalog. Resolve the Git repository relative to the new catalog too. Each granted file is readable by every client of the process. Grant only files you have reviewed. A browser session, its exclusions and its withdrawals never change the agent catalog.

Use the HTTP launch steps above with your catalog in place of `example.json`. For meaning-based search, [stage the pinned model](../README.md#search-by-meaning) first. In the launch shell set `$env:RAGGARD_AGENT_SEMANTIC = '1'` **before** starting the server. For MCP, pass the same setting to the stdio process. Keep it unset for keyword-only mixed retrieval. This setting is independent of the browser search setting.

From `nexus`, while the loopback server is running, use the same request for all four interfaces.

~~~powershell
$body = '{"query":"release schedule","source_ids":["code","notes"],"retrieval":"hybrid"}'
$body | python -B nexus_eval.py query --port 8767
Invoke-RestMethod -Method Post -Uri http://127.0.0.1:8767/eval/v1/query -Headers $headers -ContentType application/json -Body $body
python -B -c "from nexus_eval import query; print(query('release schedule', ['code','notes'], retrieval='hybrid')['answer'])"
~~~

For MCP call `context_query` with that JSON object. For the CLI pipe one UTF-8 JSON object up to 16 KiB and close standard input. Only the environment supplies the HTTP token. Exit codes are 0 for a result including no matches, 2 for invalid input, 3 for denied or hidden sources and 4 for an unavailable service. Errors use standard error.

- `lexical` matches keywords. `vector` uses local similarity alone. `hybrid` combines both and reports the lexical route with a warning when a query has no usable embedding. An unavailable model returns HTTP 503. Check the route and citations before using a result.
- Select 1–20 unique IDs, up to 100,000 UTF-16 units and 1,000 passages combined. The agent builds temporary sections only for the selection and checks the files and catalog again before returning up to three distinct excerpts. The four-second deadline is checked before release. Synchronous computation may continue until that check.
- For exact matching or code navigation omit `retrieval`. Do not combine it with `scope`, `mode` or `navigation`. The existing indexed repository mode remains separate.
- To withdraw access, remove the entry from the agent catalog. Existing processes refuse changed catalogs. Restart each with the narrower file list. Clear the semantic setting with `Remove-Item Env:RAGGARD_AGENT_SEMANTIC` if set. Stop the HTTP process and clear the token as shown above.

### Create a catalog from a repository

Run this PowerShell example from the repository root. Use a trusted checkout with a real `.git` directory. Review the full commit and selected files before granting access. The preview validates committed text and prints metadata only.

```powershell
$scope = @('--repo', '.', '--include', 'nexus/agents', '--exclude', 'nexus/agents/http.mjs')
$preview = node nexus/onboard.mjs @scope | ConvertFrom-Json
$preview.commit
$preview.sources | Format-Table id, path
$preview.skipped
```

After review, keep the same scope and write a **new** catalog in a private local directory. The full commit keeps the selection stable if the branch advances. Compare the printed selection with the preview before starting a server.

```powershell
$catalog = Join-Path $HOME 'nexus-agents.json'
node nexus/onboard.mjs @scope --commit $preview.commit --output $catalog
```

Start MCP with `node nexus/stdio.mjs $catalog`. For HTTP and Python use the same absolute catalog path in place of `example.json` in the HTTP launch instructions. Select an ID printed above in `source_ids`. For example, query `openGitFile` with navigation set to `definition` on the ID for `nexus/agents/git.mjs`. Clients cannot initiate discovery.

- Repeat `--include` and `--exclude` with literal, case-sensitive repository-relative paths using forward slashes. A directory includes its descendants. Exclusions win. Each selector must match a tracked entry in scope. Use `--include .` alone to consider the root. Wildcards, absolute selectors and traversal are rejected.
- Eligible regular files end in `.js`, `.mjs`, `.cjs`, `.py`, `.md` or `.txt`. Nexus skips hidden paths, symlinks, submodules and common generated or dependency directories such as `node_modules`, `vendor`, `dist`, `build`, `coverage`, `target`, `venv` and `__pycache__`. It also skips components named secret or credential, including plurals and extensions. **Review every grant for sensitive data.** Filename checks cannot detect secrets in source text.
- The default principal is `local-reader`. Use `--principal <id>` on both runs to change the label. IDs use the filename and a digest of the exact relative path. They stay stable across edits. The catalog contains the absolute checkout location. Create a new catalog after a move or to refresh the pin.
- Git discovery and validation share a 15-second budget. Each Git command has a three-second and 400,000-byte output cap. Select 1–20 files fitting a 16 KiB catalog. Each must be nonblank UTF-8 without NUL bytes and fit the engine's individual limits. A query must also fit the combined 100,000-character and 1,000-passage lexical limits. Narrow the scope if validation fails.
- The output directory must already exist and support hard links. The command links the completed file into place and refuses to replace an existing path. It never activates a catalog. Use a separate process per scope and restart to change grants.

### Search a long guide

For a committed file with more than 1,000 passages, preview with `catalog --indexed` and search with `query --repository`. A passage can be a sentence or a line. The lexical index splits at Markdown-style headings and at most every 333 passages. A hit still points to the original file, commit, line and UTF-8 byte range. The end byte is exclusive.

Run these commands from the project root using an approved local Git checkout. Substitute the two paths, a word in the selected files and the full commit from the preview. Review all selected paths before saving. The destination must be new and in a private directory.

~~~powershell
.\raggard.cmd catalog --repo "C:\Guide lab" --include docs --indexed --json
.\raggard.cmd catalog --repo "C:\Guide lab" --include docs --indexed --commit "<full commit>" --output "C:\Private lab\guide.json" --json
.\raggard.cmd query Finalmarker --catalog "C:\Private lab\guide.json" --repository --json
~~~

The human preview counts sections in newly indexed files and reports reused files separately. Reused counts retain their original file offsets. The JSON summary still reports `built`, `reused` and `removed`. If coverage is incomplete, narrow the selection with `--include` or `--exclude`, then preview again. Cancelling before confirmation writes nothing. A failed refresh never authorizes a replacement.

The lexical limit is 128,000 passages per indexed catalog including reused records. Each file must still fit 100,000 UTF-16 units, and all other byte and time limits apply. Ordinary catalogs, explicit source-ID requests and semantic indexing retain their existing limits. For a repeatable synthetic example see the [local verification guide](../openspec/changes/archive/2026-12-22-rg-eval-section-index/verification.md).

### Refresh and revocation

Follow the [indexed Git walkthrough](../README.md#index-a-larger-git-project) for a complete first run. Add `--indexed` to both preview and write to explicitly allow storing keyword counts for approved Git files. The default onboarding limits above still apply without that flag.

| Option or file | Purpose |
| --- | --- |
| `--indexed` | Allows 1–128 pinned Git files, a 128 KiB grant, a 16 MiB index and 60 seconds for validation. Each Git command and each client request retain their existing limits. |
| `--reuse <previous-catalog>` | Reuses counts for unchanged file IDs, paths and Git objects under the same principal and checkout. Requires `--indexed`. Omit it for a clean rebuild. |
| `--semantic` | With `--indexed`, add a local vector per passage. Requires model setup. |
| `<catalog>.keywords` | Private word counts, hashes and optional vectors, loaded when the server opens the catalog. Keep the file beside its catalog. Protect both like the source files. |

Clients use the same MCP or HTTP command with the new catalog path. For ID-based queries the server checks the selected files against Git and can still search if the companion file is missing or damaged. Repository-wide search and explicit reuse require a valid index. Rebuild with a fresh output name and omit `--reuse` if necessary.

**Revoke before refreshing.** Stop each server using the old grant or move the active catalog away from its configured path. An open reader rejects queries once the grant changes or disappears. Move the companion file with it if you plan to reuse unchanged entries from the withdrawn pair in a private directory. Never leave a second server using an older grant. A deletion in a later Git commit alone cannot revoke a historical pin.

Preview the new commit and exclusions, then write a new pair. Removed and excluded files leave the new index. If no approved files remain, keep the grant withdrawn. Restart with the reviewed catalog. Retire old copies under your retention policy. Nexus never deletes previous snapshots for you.

### Search the indexed repository

First [build an indexed catalog](../README.md#index-a-larger-git-project). Use its absolute path in place of `example.json` in your server command. The sample file-only catalog supports ID selection. The repository option needs an indexed Git catalog.

For **MCP**, run `node nexus/stdio.mjs "$catalog"` from the repository root. Call `context_query` with `{"query":"deadline","scope":"repository"}`. A server with an incomplete index omits the repository option from the advertised schema.

For **HTTP and Python**, follow [HTTP and Python](#http-and-python) with the indexed catalog. From inside `nexus`, in the same PowerShell session with the server running and the token set, run these before stopping it.

```powershell
$headers = @{ Authorization = "Bearer $env:NEXUS_EVAL_TOKEN" }
$body = '{"query":"deadline","scope":"repository"}'
$result = Invoke-RestMethod -Method Post -Uri http://127.0.0.1:8767/eval/v1/query -Headers $headers -ContentType application/json -Body $body -TimeoutSec 10
$result.evidence | Select-Object @{Name='File';Expression={$_.git.path}},line,text
python -B -c "from nexus_eval import query; print(query('deadline', scope='repository')['answer'])"
```

The keyword ranker compares all approved passages together. Repeated terms and the rarity of a term across passages affect its weight. Ties follow catalog order, then position within a file. The server checks every granted file's identity against the pinned commit and reads the original text of the winning files. Results include up to three passages with paths, commit IDs, lines, hashes and byte ranges. A valid search with no matches returns `insufficient_evidence`.

- Send `query` and `scope` for keywords. Optionally add `mode: "hybrid"`. Underscores separate keywords. For exact syntax or code navigation omit `scope` and `mode` and provide `source_ids`. Missing selectors, mixed modes and unsupported requests return 422.
- Missing or stale index coverage and withdrawn files block the whole repository search with 404. Rebuild from an approved commit and restart. The server loads the index at startup. To revoke access, withdraw the active catalog.
- The four-second budget includes Git checks. Winning files must fit 100,000 UTF-16 units combined. Repository search verifies up to 1,000 ranked candidates and returns at most three distinct excerpts. Narrow the selection if the combined sources exceed the limit.

### Local hybrid search

Follow [Search by meaning](../README.md#search-by-meaning) to create `$semanticCatalog`. Setup pins [potion-base-8M](../docs/adr/0012-nexus-local-embeddings.md) in `Raggard/models/potion-base-8M/<revision>` under `LOCALAPPDATA` or `~/.cache`. It verifies each file and skips valid downloads. Move a damaged cache directory aside and rerun setup. Run setup as the account that launches Nexus. Only model setup needs internet access after package installation.

**MCP** — From the repository root, launch `node nexus/stdio.mjs "$semanticCatalog"`. Call `context_query` with `{"query":"deadline","scope":"repository","mode":"hybrid"}`.

**HTTP and Python** — From the repository root, use this PowerShell session with a free port 8767. Wait for the server to start before sending the requests.

```powershell
$env:NEXUS_EVAL_TOKEN = node -p "require('node:crypto').randomBytes(32).toString('hex')"
$server = Start-Process node -ArgumentList 'nexus/http.mjs',('"' + $semanticCatalog + '"'),'8767' -WindowStyle Hidden -PassThru
```

```powershell
$headers = @{ Authorization = "Bearer $env:NEXUS_EVAL_TOKEN" }
$body = '{"query":"deadline","scope":"repository","mode":"hybrid"}'
Invoke-RestMethod -Method Post -Uri http://127.0.0.1:8767/eval/v1/query -Headers $headers -ContentType application/json -Body $body -TimeoutSec 6
python -B -c "from nexus.nexus_eval import query; print(query('deadline', scope='repository', mode='hybrid'))"
Stop-Process -InputObject $server
Remove-Item Env:NEXUS_EVAL_TOKEN
```

The `hybrid` route combines keyword ranks with vector similarity. The model reads the first 4,096 UTF-16 units per passage. Cosine similarity of 0.50 or higher earns a semantic rank. Each rank contributes `1 / (60 + rank)` to the combined score. A dash in `reason` means a rank or similarity was unavailable. If a passage outside the first three matches more distinct query terms than any of them, and at least two terms, it takes the third slot. Ties retain rank order. The citation explains this adjustment. Scores do not measure factual accuracy.

Both repository modes show each identical excerpt once. Nexus checks up to 1,000 ranked candidates in at most three source files under the existing request limits. Repeated text can therefore leave fewer than three results. Exact lookup and code navigation still use explicit IDs.

Run `npm --prefix nexus run parity -- --workspace` from the project root to test support for two reference questions on three and 17 approved Git files at commit `cdd3c1a`. This requires that commit in a trusted local checkout. The test creates temporary local indexes and checks the cited line, digest, byte range and claim across HTTP, MCP and Python. After local model setup, add `--semantic` to test hybrid retrieval with real weights. Without it, the same command checks keyword fallback.

If the model, compatible vectors or a usable query embedding are missing, the route is `lexical` and a warning explains the fallback. A damaged snapshot or revoked catalog still blocks repository search. Restart after restoring the model or replacing a catalog.

Vectors can reveal sensitive information. They share the 16 MiB snapshot limit with word counts. Narrow `--include` if necessary. Follow [refresh and revocation](#refresh-and-revocation) and keep `--semantic` on each refresh to reuse compatible vectors. Omit it when rebuilding to drop vectors. Retire old copies separately.

### Query a file at a Git commit

Use [example-git.json](example-git.json) instead of `example.json` in either launch command above. The example pins this repository's engine to commit `12a5e91dc3f34b56d7917c6049dd7ce832b67e6b`. It requires that commit in a trusted local checkout. Start MCP from the repository root with `node nexus/stdio.mjs nexus/example-git.json`, or run the HTTP server with the same catalog and a fresh token.

Send this request to `context_query` or `POST /eval/v1/query`.

```json
{"query":"`initialGraph`","source_ids":["pinned-engine"]}
```

The Python equivalent prints the first citation. Run it from `nexus` with the Git example HTTP server running and the same token.

```python
from nexus_eval import query

hit = query("`initialGraph`", ["pinned-engine"])["evidence"][0]
print(hit["git"], hit["line"], hit["text"])
```

Expect `export function initialGraph() {` on line 10 of `nexus/engine.mjs`. Verify it independently with `git cat-file blob 12a5e91dc3f34b56d7917c6049dd7ce832b67e6b:nexus/engine.mjs`. The digest and byte range refer to the unmodified blob, including its original line endings.

To grant another file, copy the sample and edit its three fields. Keep the catalog private and use non-sensitive data.

| Field | Operator setting |
| --- | --- |
| `repository` | Local checkout root, absolute or relative to the catalog. Use a checkout with a real `.git` directory. Linked worktrees and bare repositories are unsupported. |
| `commit` | Full 40- or 64-digit hexadecimal commit ID from `git rev-parse HEAD` in the approved checkout. |
| `path` | File path from the repository root with forward slashes. Select one regular UTF-8 text file per source ID. |

For ID-based queries, plain file entries and pinned entries can share a catalog. A Git citation includes `git.commit` and `git.path`. Only a whole-identifier match includes `git.symbol`. A textual hit can be a declaration, use or comment.

Moving the branch, deleting a working file or editing it leaves the pin unchanged. To advance or revoke a pin, edit the catalog and restart the process. A changed catalog blocks queries until restart. Missing Git objects, symlink or submodule entries and invalid text fail the entire selection. Nexus reads raw objects without checkout, replacement refs, lazy fetches or LFS downloads. An LFS pointer is plain text. Git reads run synchronously, with up to three seconds per command and a shared four-second read budget per query. Use a trusted Git installation and repository, including its metadata.

### Navigate code

Use [example-navigation.json](example-navigation.json) with a checkout containing commit `1f7d3aa8f1c1e3a54e2cd30ad22974752e176ca2`. It grants the engine and Python client as separate sources. Install the locked JavaScript parser from the repository root and launch the MCP server.

```sh
npm --prefix nexus ci --omit=dev --ignore-scripts --no-audit --no-fund
node nexus/stdio.mjs nexus/example-navigation.json
```

For HTTP and Python, start the [loopback server](#http-and-python) with `example-navigation.json` in place of `example.json`. Send a bare, case-sensitive identifier without backticks to `context_query` or `POST /eval/v1/query`.

```json
{"query":"planSearch","source_ids":["engine"],"navigation":"call"}
```

| Navigation | Meaning | Sample result |
| --- | --- | --- |
| `definition` | Named function or class declaration, including async functions | `planSearch` on engine line 96 |
| `call` | A call with a bare name as its callee | `planSearch` on engine line 205 |
| `reference` | Other bare-name reads, such as a callback passed as a value | No other `planSearch` reads in this snapshot |

From the `nexus` directory, try both languages in the same Python session.

```python
from nexus_eval import query

for name, source in [("planSearch", "engine"), ("NexusError", "client")]:
    result = query(name, [source], navigation="definition")
    for hit in result["evidence"]:
        print(hit["git"]["path"], hit["line"], hit["git"]["role"], hit["text"])
```

Expect the engine declaration at line 96 and the Python class at line 13. A navigation result uses `route: "code_navigation"` and includes `git.symbol` and `git.role` on each citation. It preserves up to three distinct matching lines in selection and line order, including indentation. A warning indicates truncation. No match yields `insufficient_evidence`. Omit `navigation` to use lexical search.

Navigation accepts only pinned `.js`, `.mjs`, `.cjs` and `.py` files with LF or CRLF lines. Python navigation needs Python 3.10+ on the server. The parent passes selected text to bounded parser processes under the same four-second budget as Git reads. No source is executed. Invalid selection, syntax or an unavailable parser fails the entire request without a keyword fallback. Use the syntax supported by the installed runtimes.

These are syntactic roles. Comments, string content and member names do not count. A call like `obj.render()` is outside the direct-call category. Variable assignments, including arrow functions, are outside the declaration category. Identical names can refer to different bindings. No imports, aliases or types are resolved.

### Choose a search

Use the same question in the browser, MCP, HTTP or Python. The engine chooses one lexical strategy for the entire question before applying any result limits.

| Question | Search | What qualifies |
| --- | --- | --- |
| `source_ids` | Exact identifier | The whole symbol, including case. This excludes `old_source_ids` and `source IDs`. |
| `` `initialGraph` `` | Exact identifier | Backticks request a whole symbol, including ordinary names or stop words such as `for`. |
| `"on Friday"` | Exact phrase | A literal substring within one passage, including case, spaces and punctuation. |
| `Where does RAGFlow fit?` | BM25 | Ordinary prose ranks passages by keyword relevance. |

An unquoted identifier triggers exact lookup when it contains an underscore, including names like `_123`. Identifiers start with a Unicode identifier start character, `_` or `$`. Letters, digits, combining marks, underscores, dollar signs and Unicode join controls can all affect the boundary. Use double quotes for dotted names, paths and other literal substrings. Mixed prose such as `find source_ids` uses BM25. To require a match, send just the identifier or quoted phrase.

Exact hits keep source and passage order. A hit scores 1 and a miss scores 0. These scores indicate a text match only. An exact miss never retries with broader keywords. The agent result keeps `route` set to `lexical` and explains the search in `warnings` and each citation's `reason`.

With the sample server running, try this in Python from the `nexus` directory.

```python
from nexus_eval import query

result = query("`initialGraph`", ["engine"])
for item in result["evidence"]:
    print(item["source_id"], item["line"], item["text"])
```

### How to check an answer

The default graph returns up to three extracts. Follow each claim's `evidence_ids` to the matching evidence. Compare the file's SHA-256 to `source_sha256`, then decode its UTF-8 bytes from `start_byte` inclusive to `end_byte` exclusive. The result should equal `text`. Lines start at 1. A text match can be a reference or a definition. No match returns `insufficient_evidence` with an empty answer and no claims.

Files are reread on each call. A missing source or changed catalog fails the request. Restart after editing the catalog. Earlier client responses remain with the client. Treat excerpts as untrusted data. Check the host's data sharing settings before allowing any model to see them.

Catalog limits are 16 KiB by default and 128 KiB with indexing. Each request body or MCP frame is limited to 16 KiB. Questions allow 500 UTF-16 units. Select 1–20 unique IDs or use indexed repository scope. Materialized search results are limited to 100,000 UTF-16 units and 1,000 passages across the files read. This single-operator experiment assumes a trusted filesystem without competing writers. It provides no multi-user isolation, durable history, automatic semantic routing, live database access or recursive execution. Keep it on loopback.

## Browser workspace

Run `node nexus/start.mjs` from the repository root with Node 24 or later. Visit [the workspace](http://127.0.0.1:8766). Stop the foreground process with Ctrl+C. Restart after editing assets. No package install, API key, database, account or build is required for use.

## Try a verifiable question

1. In **Ask Raggard**, deselect the three included guides. Choose **Add Source**, then **Paste Text**. Name a note, paste a paragraph with a distinctive fact and choose **+ Add to context**.
2. Ask using a word in the paragraph. Enter runs the pipeline. Shift+Enter inserts a line break. Click the source name below an excerpt to see the matching terms.
3. Open **Context Studio**. Click or drag **+ Filter** to insert a limit before Answer. Set the limit to 1 and apply. Save a snapshot, edit a node and inspect the difference. Saved filters can be reused together. Ctrl+Z undoes a graph edit and Ctrl+Shift+Z redoes it. Click Run to open the question composer. The question executes when you submit it.
4. Open **Knowledge** to inspect passage origins, search the text and filter selected or excluded passages. **Executions** shows measured step durations, inputs and outputs. Compare two questions using the second selector.
5. Use Ctrl+K or Command+K to find a page, source or recent question. Tab reaches actions, arrows move a focused node and Escape dismisses dialogs. The top bar toggles diagnostics and the source inspector. Drag its divider or use left and right arrows on the focused divider.

## Limits and privacy

This single-user evaluation supports exact lookups and local BM25 sentence ranking. Matches are verbatim extracts. Keyword overlap can return irrelevant sentences or miss synonyms. Confirm important answers against the original. No model runs, token counts, confidence scores or comparative benchmarks are inferred. The graph describes question, source and passage links. No entity resolution service is connected.

The browser server binds IPv4 loopback and serves only the bundled files. It runs independently of the agent catalog. No upload endpoint exists. Use non-sensitive test material on a trusted device. Reload clears the session and restores the included guides. Only layout and theme preferences use browser storage.

Open **Add Source** from Sources, the composer plus or Ctrl+K (Command+K on Mac). Choose one type per addition. Switching types clears your draft. The close button, Cancel and Escape discard a pending addition. Cancelling the system picker keeps your previous review.

Choose **Files** for one or more independent UTF-8 Markdown (.md) or text (.txt) documents. Select up to 20 at once, each at most 400,000 bytes and with a filename up to 1,024 UTF-8 bytes. Open each row to inspect or edit the text. Correct duplicate names, shorten long labels to 120 UTF-16 units and remove excluded items. Replacing pending files discards edits. Review the totals and choose **+ Add to context** once. All reviewed documents appear together or none do. Cancel during processing to stop before publication. After a timeout, reselect the files and review again.

Choose [Folder](#add-a-folder-in-the-local-tab) for one named collection. Choose **Paste Text** for one note. Repeat to add other sources. New items are included, but **Only** and Studio limits can narrow search. Choose **All selected sources** to leave a folder-only search. The standalone tab cannot connect to a repository, database or website. Use a separately authorized paired workspace to review approved repositories. No browser selection creates an agent grant.

**Capacity**. The content count omits Unicode whitespace. Stored text keeps indentation and unedited file line endings, subject to masking. Up to 20 document slots and 100,000 UTF-16 units fit in a tab. Each starter guide, individual note and eligible folder child uses a slot, even when unchecked. Remove a stored file to recover space. The separate 1,000-passage limit applies to the enabled selection. Lines and sentence boundaries can both start passages. Shorten an oversized draft or deselect another source. Correct a validation error in the editor. Uninspectable content is discarded. A failed bulk or individual selection leaves the previous selection intact.

**Settings → Context privacy** lets you skip generated paths and mask email addresses. The local workspace locks private-file exclusions, recognized credential masking and device-only processing. These pattern checks cannot identify every secret. Review the preview before saving. A browser file picker supplies a basename, so it cannot identify a hidden parent directory. When workspace email masking is off, open a source and choose **Mask emails in this source** for stricter handling. Reimport to recover previously masked or excluded content when policy permits.

Questions allow 500 characters. Unchecking a source excludes it from future searches. Removing a source or applying privacy settings clears all earlier results, including the history of up to 20 runs. The local evaluation has no durable audit store.

### Check the evaluation engine

Open **This turn** with Enter to see current coverage. If Context Studio narrows the source limit, the summary distinguishes selected files from the smaller set searched. The local tab has no persistent index or generative model. **Tokens: Unknown** keeps search available while preventing an unmeasured model request.

Run `node --test nexus/tests/budget.test.mjs` from the project root for the internal budget fixtures. A future model adapter must supply the complete prompt template, a compatible token counter and up-to-date model and root limits. Recalculate after changes and before dispatch. Ranking decides which whole authorized excerpt wins an overlap. Omitted citation IDs are reported. Actual usage remains separate from reserved capacity, including when a request stops.

Run `node --test nexus/tests/packing.test.mjs` from the repository root to verify compact projections of approved, pre-masked excerpts. The internal packer preserves citation byte ranges and compares serialized alternatives when supplied a counter. It does not send a model request.

Run `npm --prefix nexus run parity -- --workspace` for the pinned CW-06 Git cases. Add `--semantic` after [local model setup](../README.md#search-by-meaning) to compare hybrid and keyword results. Retrieval checks at most three source files, so conflicting evidence in another file can still be missed.

## Verify

Run from the repository root. The lockfile pins Acorn, the local tokenizer and the JavaScript test tools. Python coverage and the Playwright browser need separate setup. After model setup, add `-- --semantic` to the parity command to exercise real embeddings.

```sh
npm --prefix nexus ci --ignore-scripts --no-audit --no-fund
npm --prefix nexus test
npm --prefix nexus run lint
cd nexus
npx playwright install chromium --only-shell
npm run parity
npm run browser
cd ..
python -m pip install --user "coverage==7.16.2"
PYTHONPATH="$PWD:$PWD/nexus" python -m coverage run --branch -m unittest discover -s nexus/tests -p "test_*.py"
python -m coverage report --include="*nexus_eval.py,*python_symbols.py" --fail-under=100
```

Use the same Python interpreter for installation and testing. The coverage pin works with Python 3.10. Inside a virtual environment, omit `--user`. The Python suites import modules from both the repository and Nexus roots. Run from the repository root because the cache-exclusion tests use root-relative paths: `PYTHONPATH="$PWD:$PWD/nexus" python -B -m unittest discover -s nexus/tests -p "test_*.py"` on Linux. On PowerShell, from the repository root set `$env:PYTHONPATH = "$((Get-Location).Path);$((Join-Path (Get-Location).Path 'nexus'))"` in a fresh test terminal first, then run the Python commands above without the POSIX `PYTHONPATH=...` prefix. Close the test terminal afterwards.

Repeat the browser install after a Playwright version change. An older cached Chromium build may have a different revision. To use an existing compatible executable, set `CHROME` to its path and skip the download. Tests use a separate ephemeral loopback port. Playwright writes screenshots to `nexus/screenshots/`. Unit coverage fails below 100% lines, functions or branches. The lint script checks formatting. The project uses native JavaScript without a type compiler.

## Interface conventions

The Nexus theme in [app.css](app.css) defines canvas and panel surfaces (`--bg`, `--panel`), boundaries (`--line`), text hierarchy (`--text`, `--muted`), interaction colors (`--accent`, `--soft`, `--hover`) and elevation (`--shadow`). Use 12px secondary labels, 14px controls, 16px reading text and 4px spacing increments. Use native buttons and labeled inputs. Keep text alternatives on icon actions. Keep the inspector beside the canvas on wide screens and below it or in a drawer on narrow screens. The theme respects reduced motion. Keep client text escaped or assign it to textContent.

See the [execution record](../openspec/changes/archive/2026-12-19-nexus-workspace/verification.md) and [production work queue](../openspec/changes/rg-p0-deps/execution.md).

## Add a folder in the local tab

Use a curated export without links, repository controls or inherited exclusions. The browser exposes selected files only. Empty directories and files omitted by the picker are invisible. For a host folder that needs ignore rules, use the separate authorized workspace workflow.

Give the collection a unique name of up to 120 UTF-16 units. Equal filenames in different directories are fine. Ambiguous paths, conflicting normalized names and visible Git controls block the whole selection before reads. Include skipped files when counting the 2,048 entries and 8 MiB selection budget. Paths including the root must fit 1,024 UTF-8 bytes each and 128 KiB together.

Only Markdown (.md) and text (.txt) are eligible, up to 400,000 bytes each. Hidden, generated, private, empty, invalid UTF-8 and binary files are skipped. Review counts before approval. A read failure or size change blocks the entire import. No file is uploaded.

The tab holds 20 documents including the three starter guides, disabled children and reserved retry slots. Each group must fit 1,000 passages. All enabled files together must also fit 1,000. Deselect other sources for passage pressure. For the 100,000 UTF-16 unit storage limit remove sources or choose fewer files. Oversize selections never save a partial folder.

Open **Add Source → Folder**. Enter a collection name and check **I checked this folder** after reviewing the export. Both steps are required in either order. The message beside **Choose folder** tells you what is missing. If the browser labels the button **Choose Files**, it selects a folder in this mode.

Nexus reads eligible candidates locally to check privacy and measure them. The tree starts with nothing selected. Expand a folder to see its files. Check a folder to include its eligible descendants or check individual files. Clearing one child makes its parent partially checked. Collapsing a branch keeps your choices. **Select all eligible files** also lets you clear the whole selection.

Check the selected bytes, UTF-16 units and passages against **Tab after import**. For example, 994 passages plus the starter guides’ 19 exceed the limit by 13. Uncheck files until the selection fits. The tab never drops an existing source to make room. If the export exceeds the scan limits, choose a smaller one. A dismissed picker leaves the previous state intact. Files and Paste Text remain available without directory support.

Choose **+ Add to context** once. Nexus rereads only the checked files and verifies their contents before indexing. If a selected file changed, review the folder again. The dialog shows inspection and indexing progress. Cancel or Escape discards a draft. Review is limited to eight seconds and indexing to nine, excluding your confirmation time. Retry by selecting again. Ready folders have one Include control and one palette entry.

Open the folder and choose **Search only this folder**. Use **All selected sources** to leave that scope. If Studio's Document limit cannot cover every selected file, raise it or narrow the scope. Open a citation beneath an answer to check the child path, one-based line and original half-open UTF-8 byte range. Expand the details for its SHA-256, snapshot revision, times and search strategy.

Choose **Refresh by selecting again** for changes on disk. Dismissing the chooser leaves the current snapshot intact. Once a new list arrives, the old folder stops serving results. Select the files you want to keep. New siblings stay unchecked. Review additions, changes and removals before choosing **Replace**. The review distinguishes unchecked files from missing or excluded ones. Only equal paths and bytes in the same authorized collection can reuse keyword counts. Cancelling or failing after handoff leaves the folder unavailable. **Select folder again** starts a clean review. If the old file list is unavailable, approve a full rebuild without comparisons or reuse.

Uncheck Include to keep a folder while pausing its use. **Remove folder → Confirm removal** withdraws the entire snapshot, clears past results and cancels pending work. You can remove from a citation, during refresh or from an unavailable entry. Files on disk remain untouched. Saving privacy rules withdraws all folder snapshots in this tab. Re-selection and approval are required to restore access.

Keyboard users can press Ctrl+K, enter Add Source and press Enter. Tab past Close to the source choices. Select Folder with the arrow keys. Tab to the name, then to the acknowledgment and press Space. Tab to the folder picker and press Enter. Tab to a checkbox and press Space to select it. Use Enter on a folder name to expand it. Review the totals and activate the confirmation. Use Ctrl+K and the collection name to reach scoped search. Escape dismisses the chooser or open dialog. Focus returns to the picker after chooser cancellation.
