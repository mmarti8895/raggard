# Raggard

Raggard is a project to help AI assistants find and use the right information from your documents, software projects, databases and other approved tools. Its goal is to produce useful answers that you can check against the original sources.

Think of it as a research assistant that knows where to look, checks what it is allowed to read, and shows its work.

The [context workspace PRD](docs/requirements/context-workspace/PRD.md) describes the longer-term product. The local browser now previews import capacity and lets you control which sources and text stay in the workspace.

The [local workspace roadmap](docs/requirements/context-workspace/ROADMAP.md) starts with importing a README, searching it and checking a citation. All ten local changes passed evaluation. The [two-source guide](nexus/README.md#first-session-with-two-sources) shows how to check an offline answer against a Git file and a folder file. Production acceptance remains separate.

[Phase 0 progress](docs/phase0/execution/parallel-tracks.md) separates what you can try locally from what still needs release testing. Run `python -I -B scripts/sandbox.py` on the Windows development host to verify the roadmap and its safeguards.

### Isolated development checks

- [Run the integrated database journey](openspec/changes/rg-p0-local/journey.md) on the prepared Windows and WSL host. From `nexus`, set `RAGGARD_TEST_RUNTIME` to the verified Linux model directory, set `RAGGARD_RETRIEVAL=hybrid` and run `node tests/journey-browser.mjs --database --quick`. Chromium checks an offline answer against two synthetic files. PostgreSQL decides which excerpts can be shown. The test exercises independent agent grants and shuts down its private database. No personal files or database URL are accepted.
- [Test the database](docs/phase0/local-storage/README.md) on the prepared WSL host with `pwsh -NoProfile -File database/tests/verify.ps1`. This starts a temporary PostgreSQL and pgvector database, checks who can read each passage, restores a backup and shuts down. Add `-CompareVectors` to compare PostgreSQL and local search on the same synthetic files. Normal browser sessions keep their index in memory.
- [Replay the search comparison](docs/phase0/platform-results/README.md) with `node evaluation/platform_bakeoff/run.mjs` after local model setup. This prints per-query measurements for synthetic documents. No account is needed.
- [Check the query and citation contracts](openspec/changes/rg-p0-foundation/query.md) locally with `$env:PYTHONPATH='src'` and `python3.12.exe -B -m unittest discover -s tests/contracts`. Run `python3.12.exe -B -m raggard.contracts.export --check` in that shell to detect [private schema drift](openspec/changes/rg-p0-foundation/export.md). The [workflow experiment](docs/phase0/runtime-results/REPORT.md) uses a separate pinned lab.
- Test the saved schemas against the example question, incorrect requests and a revoked citation. With Python 3.12 and uv 0.11.2, run `uv sync --frozen --extra qualification` from the checkout root, then `uv run --no-sync pytest -q`. This creates a separate development environment in `.venv`. Run `uv build --wheel` to package the contracts. [Verification details](openspec/changes/rg-p0-foundation/export.md#repeatable-component-tests) explain what the runtime still checks.

### Check a v1 request without sending it

Use PowerShell from the repository root with Python 3.12 and uv 0.11.2. The `qualification` extra supplies the optional validator and local token verification libraries. The base package alone supports only the private checks.

~~~powershell
uv sync --frozen --extra qualification
'{"query":"Where is token redaction implemented?","source_ids":["repo-123"]}' | uv run --no-sync raggard-contract query
'{"version":"1.2.0","input":{"event_id":"evt-123"}}' | uv run --no-sync raggard-contract node run --resource security.threat-analysis
~~~

Exit 0 reports the matching operation and route. Local validation commands such as `eval` and `workflow validate` have no route. Use `ingest` for a sync request, `doctor` for readiness, and `resource reauth` with `--resource` and `--expected-revision` for a credential reference change. Exit 2 means invalid input. This checks the [candidate interface](docs/contracts/README.md) without dispatching work. Use the Nexus commands below for a live search.

- [Stage the Compose candidate](docs/phase0/execution/distribution/REPORT.md) to inspect pinned service definitions and files. The [layer inventory](docs/phase0/execution/layers/REPORT.md) covers the downloaded image bytes. Container startup and redistribution remain pending.
- [Review the synthetic evaluation cases](docs/phase0/execution/labels/README.md) and [30-question worksheet](docs/phase0/execution/labels/review.json). Two people should review independently before comparing labels.
- [Inspect the recovery test](docs/phase0/execution/recovery/REPORT.md) to see how a paused workflow retains its budget through a PostgreSQL restart.

## Run Raggard Nexus

Nexus searches files you approve and shows the lines that support each result. Keyword search runs without a model, database or cloud account. [Hybrid search](#search-by-meaning) adds an optional local model. Check the original before relying on an excerpt.

### Run your first search

For a visual test with Node.js 24 or newer, run `node nexus/start.mjs` and open [Ask Raggard](http://127.0.0.1:8766/). Deselect the guides, add a short Markdown file and search for a distinctive command. Click the citation to check it. The preview shows how many passages fit. Unchecked files still use tab storage. **Settings → Context privacy** controls exclusions and masking. Use non-sensitive data. The rules recognize a limited set of patterns.

Stop with Ctrl+C. The browser uses its own temporary text sources. Use the agent commands below for versioned Git search. The browser runs without a generator, so its answers are verbatim excerpts.

Expand **This turn** below the question to see selected sources, searchable passages and question length. Token usage stays **Unknown** until a model and a compatible tokenizer are available. To repeat the [live check](openspec/changes/archive/2026-12-19-nexus-cw-budget/verification.md), deselect the guides, import [the workspace PRD](docs/requirements/context-workspace/PRD.md) and search for `"The reply reserve is a ceiling"` including the quotes. Open the citation to verify the result.

Use Node.js 24 or newer from the repository root. Install the locked packages once. The example searches the project's requirements for RAGFlow. Each result shows a file label, a line number and a short preview. Open [PRD.md](PRD.md) at that line to check it.

```sh
npm --prefix nexus ci --ignore-scripts --no-audit --no-fund
node --input-type=module -e "import {openCatalog} from './nexus/agents/query.mjs'; const result=openCatalog('nexus/example.json').query({query:'RAGFlow',source_ids:['requirements']}); console.table(result.evidence.map(({source_id,line,text})=>({source_id,line,text:text.slice(0,72)})))"
```

A **catalog** is a list of files a client may read. The example uses [a small catalog](nexus/example.json) that reads the latest files on disk. A **pinned catalog** reads a particular Git commit, so a later edit can't silently change the answer.

### Choose how to use Nexus

| Component | What it does | How to run it from the repository root |
| --- | --- | --- |
| Browser | Try searches and inspect passages visually. It has its own temporary files. | `node nexus/start.mjs` then open [localhost](http://127.0.0.1:8766). |
| Git onboarding | Review files to share with an agent. This preview writes nothing. | `node nexus/onboard.mjs --repo . --include nexus/agents --exclude nexus/agents/http.mjs` |
| MCP | Lets a compatible coding assistant call the `context_query` tool. The process waits for messages from the client. | `node nexus/stdio.mjs nexus/example.json` or [configure a host](nexus/README.md#mcp-over-stdio). |
| HTTP | Runs a private local search endpoint for scripts and applications. | [Set a temporary token](nexus/README.md#http-and-python), then run `node nexus/http.mjs nexus/example.json 8767` from the root with that token. |
| Python | Sends a question to the running HTTP server. | In a shell with the same token, run `python -B -c "from nexus.nexus_eval import query; print(query('RAGFlow', ['requirements'])['answer'])"`. |
| Integration check | Creates temporary files and compares the answers from MCP, HTTP and Python. It stops its servers when finished. | `npm --prefix nexus run parity` with Git and Python 3.10+ installed. |

For Python coverage and browser tests, follow the [Nexus verification steps](nexus/README.md#verify) to install the coverage tool and the Chromium build expected by Playwright.

### Search a folder or a whole Git checkout

With Node 24+, Git and the [locked packages](nexus/README.md#verify), open a private PowerShell terminal at the project root. A **grant** is a private file that tells Raggard which directories it may read. Review their contents first. Preview reads files to check eligibility, even before you choose to index them.

Try this example with the project's agent code.

```powershell
$folder = (Resolve-Path .\nexus\agents).Path
$grant = Join-Path $env:TEMP ("raggard-" + [guid]::NewGuid() + ".json")
$config = @{roots = @(@{kind = 'folder'; root = $folder})}
[IO.File]::WriteAllText($grant, ($config | ConvertTo-Json -Depth 4))
node nexus/connect.mjs $grant
```

Open the printed local address in Chromium and enter the one-time code from the terminal. Choose **Preview sources**, expand **Review files**, then choose **Index files**. Search for `remainingBytes` and choose **Check citation** to see the exact lines in `sources.mjs`. Search runs locally without a model.

To include a small Git checkout alongside the folder, replace the `$config` line above with the following, using a trusted checkout outside this project. For Git alone use `$config = @{roots = @($git)}` instead.

```powershell
$repo = (Resolve-Path 'C:\path\to\approved-checkout' -ErrorAction Stop).Path
$pin = git -C $repo rev-parse --verify HEAD
if ($LASTEXITCODE -ne 0) { throw 'Select a local checkout with a commit.' }
$git = @{kind = 'git'; root = $repo; commit = $pin}
$config = @{roots = @($git, @{kind = 'folder'; root = $folder})}
```

For keyword search, leave the default settings in place. For [vector or hybrid search](nexus/README.md#choose-how-the-workspace-searches), install the pinned local embedding model first, then set `$env:RAGGARD_RETRIEVAL = 'hybrid'` or `'vector'` before starting the workspace. To switch back, set it to `'lexical'` and restart.

Git uses the saved commit. Folder edits appear after **Refresh preview** and **Index files**. **Withdraw** removes a file for this session. **Close session** clears the in-memory index. Stop the launcher with Ctrl+C and remove the temporary grant with `Remove-Item -LiteralPath $grant`. Read [limits and recovery](nexus/README.md#source-grants) before using a larger project.

### Ask about a README

For a short local chat, first [start the offline generator](nexus/README.md#offline-generator-check). In a second PowerShell terminal at the project root, create a disposable folder and grant access only to that folder.

```powershell
$folder = (New-Item -ItemType Directory -Path (Join-Path $env:TEMP ("orchid-" + [guid]::NewGuid()))).FullName
[IO.File]::WriteAllText((Join-Path $folder 'README.md'), "Release notes`nOrchid ships on Friday.`nOrchid uses the blue train.")
$grant = Join-Path $env:TEMP ("grant-" + [guid]::NewGuid() + ".json")
$config = @{roots = @(@{kind = 'folder'; root = $folder})}
[IO.File]::WriteAllText($grant, ($config | ConvertTo-Json -Depth 4))
$env:RAGGARD_LLAMA_PORT = '18181'
try { node nexus/connect.mjs $grant } finally { Remove-Item Env:RAGGARD_LLAMA_PORT }
```

1. Pair at the printed address. Choose **Preview sources**, review the file, then **Index files**. In **Settings · Models** select local Qwen.
2. Under **Ask about your files**, choose README.md. Ask “When does Orchid ship?” and choose **Preview**. Check the excerpts, context meter and **Review the exact request**. Preview sends nothing to Qwen.
3. Choose **Ask**. Open the line 2 citation to check Friday against the file. Follow up with “Which train does Orchid use?” and preview again. Check the blue train on line 3.
4. **Stop** discards the pending reply. **Retry** prepares another preview. If the model stops, search results remain available. [See limits and recovery](nexus/README.md#local-chat).
5. Choose **Close session**, stop both processes with Ctrl+C and remove the temporary grant with `Remove-Item -LiteralPath $grant`. The example folder remains at `$folder`.

### Ask about a Git checkout and a folder together

Try the [two-source demo](nexus/README.md#first-session-with-two-sources) with disposable release notes. For your own reviewed files, use the [two-root grant](#search-a-folder-or-a-whole-git-checkout) with the local model command below. Choose a file, then add one from the other source. Preview checks that a matching line from each fits. Only **Ask** sends the reviewed messages to local Qwen. Check both citations. The second file is optional.

### Test a local chat model

Use [the offline generator setup](nexus/README.md#offline-generator-check) for the pinned Qwen model and portable llama.cpp runtime. Start the model server first. Then use the grant from [the folder example](#search-a-folder-or-a-whole-git-checkout) in a private PowerShell terminal.

```powershell
$env:RAGGARD_LLAMA_PORT = '18181'
try { node nexus/connect.mjs $grant } finally { Remove-Item Env:RAGGARD_LLAMA_PORT }
```

Pair in Chromium. Open **Settings · Models**, select **Local · Qwen2.5 0.5B Instruct** and check the destination. **Test connection** sends only the displayed test question. **Disconnect** returns to search only. Stopping the generator leaves search available. Stop both processes with Ctrl+C when finished. Omit the port to disable generation.

### Search a Git snapshot in the browser

With the [Nexus dependencies](nexus/README.md#verify) installed, open a private PowerShell terminal in the repository root. Preview a single file. Review the committed text for sensitive material before granting access.

```powershell
$scope = @('--repo', '.', '--include', 'ARCHITECTURE.md', '--indexed')
$preview = node nexus/onboard.mjs @scope | ConvertFrom-Json
$preview.sources | Format-Table id, path
git show "$($preview.commit):ARCHITECTURE.md"
```

If approved, save the index in your private home directory and open the workspace.

```powershell
$catalog = Join-Path $HOME "raggard-$([guid]::NewGuid()).json"
node nexus/onboard.mjs @scope --commit $preview.commit --output $catalog
if ($LASTEXITCODE -eq 0) { node nexus/connect.mjs $catalog }
```

Open the printed loopback address in Chromium and paste the private one-time code. Search for **authoritative**, then choose **Check citation** to see the Git revision, file, line and exact byte range. Nothing goes to a model. Select **Close session** and stop the server with Ctrl+C. Pairing and sessions each expire after 15 minutes. Restart to reconnect. The catalog and its private `.keywords` file remain until you remove them. See [access limits and recovery](nexus/README.md#connected-workspace).

### Index a larger Git project

An **index** saves word counts so Nexus can reuse work when files stay the same. Git still supplies the text you see. Use a trusted local checkout and a private folder. The index can reveal words in your files. Only use material approved for indexing.

In PowerShell, preview the committed files under `nexus`. Review the list before continuing. Replace `.` with a checkout root and `nexus` with a folder inside it to try another project.

```powershell
$scope = @('--repo', '.', '--include', 'nexus', '--indexed')
$preview = node nexus/onboard.mjs @scope | ConvertFrom-Json
$preview.commit
$preview.sources | Format-Table id, path
$preview.index
```

Write a new catalog and its companion `.keywords` file. The example then searches only the Git reader for the word `deadline`. It prints the original text, file path and line numbers. No server needs to be running.

```powershell
$catalog = Join-Path $HOME 'nexus-v1.json'
node nexus/onboard.mjs @scope --commit $preview.commit --output $catalog
$id = ($preview.sources | Where-Object path -eq 'nexus/agents/git.mjs').id
node --input-type=module -e "import {openCatalog} from './nexus/agents/query.mjs'; const result=openCatalog(process.argv[1]).query({query:'deadline',source_ids:[process.argv[2]]}); for(const hit of result.evidence) console.log(hit.git.path,hit.line,hit.text)" "$catalog" "$id"
```

After a new commit, preview the changes and review the paths again. `built` counts new or changed files, `reused` counts unchanged files, and `removed` counts files that left the selection. With no changes, expect zero builds.

```powershell
$next = node nexus/onboard.mjs @scope --reuse $catalog | ConvertFrom-Json
$next.sources | Format-Table id, path
$next.index
```

After review, write to a fresh path and point your client at that catalog.

```powershell
$updated = Join-Path $HOME 'nexus-v2.json'
node nexus/onboard.mjs @scope --reuse $catalog --commit $next.commit --output $updated
```

Creating another catalog leaves previous grants active. **To revoke access, stop clients and withdraw the active catalog first.** See [refresh and revocation](nexus/README.md#refresh-and-revocation) for the exact steps and limits.

### Search without picking files

If you know the topic but don't know where to look, use `scope: "repository"`. Nexus ranks passages across **up to 128 approved Git files** and checks the top three against the original commit. It only searches files in the indexed catalog. Uncommitted edits and excluded files stay outside the search.

With the `$catalog` you created above, run this from the project root. Look for the file path, line number and matching text.

```powershell
node --input-type=module -e "import {openCatalog} from './nexus/agents/query.mjs'; const r=openCatalog(process.argv[1]).query({query:'deadline',scope:'repository'}); console.log(r.status); for(const hit of r.evidence) console.log(hit.git.path,hit.line,hit.text)" "$catalog"
```

To ask the same question from an agent, start MCP with `node nexus/stdio.mjs "$catalog"` and call `context_query` with the following arguments. The local HTTP endpoint accepts the same JSON.

```json
{"query":"deadline","scope":"repository"}
```

For an exact phrase, identifier or function definition, select **1–20 source IDs** instead. Use one selector per request. See [repository search from MCP, HTTP and Python](nexus/README.md#search-the-indexed-repository) for examples and troubleshooting.

### Search by meaning

Hybrid search looks for related wording alongside exact words. For example, the included test finds “Vehicle repairs” when you ask for “automobile repair”. It returns original passages you can check. The small English model can miss matches or suggest unrelated passages.

After installing the locked packages above, run these commands from the repository root. Setup downloads about 31 MB from Hugging Face and verifies the files. Searches run locally. The optional test uses Git and Python 3.10+ to compare all three interfaces.

```powershell
node nexus/setup-model.mjs
npm --prefix nexus run parity -- --semantic
```

To try your own search, preview the committed files first. Only include files approved for both keyword and vector indexing.

```powershell
$semanticScope = @('--repo', '.', '--include', 'nexus/agents', '--indexed', '--semantic')
$plan = node nexus/onboard.mjs @semanticScope | ConvertFrom-Json
$plan.sources | Format-Table id, path
```

After reviewing the list, save to a new private path. Keep both generated files outside Git. This example prints the route, warnings and source lines without starting a server.

```powershell
$semanticCatalog = Join-Path $HOME 'nexus-semantic-v1.json'
node nexus/onboard.mjs @semanticScope --commit $plan.commit --output $semanticCatalog
node --input-type=module -e "import {openCatalog} from './nexus/agents/query.mjs'; const r=openCatalog(process.argv[1]).query({query:'deadline',scope:'repository',mode:'hybrid'}); console.log(r.route,r.warnings); for(const hit of r.evidence) console.log(hit.git.path,hit.line,hit.text,hit.reason)" "$semanticCatalog"
```

Look for `hybrid`. If you see `lexical`, check the warning. Omit `mode` for regular keyword search. See [hybrid search in MCP, HTTP and Python](nexus/README.md#local-hybrid-search) for client commands, storage and refresh instructions.

### Ask from a terminal or an agent

Start the [agent server](nexus/README.md#http-and-python) with its own catalog and token. Before stopping the server, run this from `nexus` in that same PowerShell window.

~~~powershell
'{"query":"RAGFlow","source_ids":["requirements"],"retrieval":"lexical"}' | python -B nexus_eval.py query --port 8767
~~~

The command returns a JSON answer with the original lines and file hashes. You can [combine files from Git and a folder](nexus/README.md#search-files-together) or enable offline vector and hybrid search. Agent permissions come from the catalog. Connecting the browser grants agents no access.

### Find definitions and exact phrases

[Navigate JavaScript and Python](nexus/README.md#navigate-code) to find named declarations, direct calls or other name reads in approved Git files. For example, the navigation catalog can locate both the definition of `planSearch` and the line where the engine calls it. No database or model is required.

Try a [case-sensitive lookup](nexus/README.md#choose-a-search) with the sample catalog. This query finds the declaration of `initialGraph` in the current engine and returns the original passage with a file digest and byte range.

```json
{"query":"`initialGraph`","source_ids":["engine"]}
```

To reproduce a lookup after the branch changes, use the [commit-pinned Git example](nexus/README.md#query-a-file-at-a-git-commit). The operator grants individual files at specific commits. Each Git citation identifies the commit, relative path and original source bytes.

### Optional browser workspace

With Node.js 24 or later, run this command from the repository root.

```sh
node nexus/start.mjs
```

Open [Raggard Nexus](http://127.0.0.1:8766). Try a suggested question or add a text file. Inspect the source passages, edit the pipeline and compare runs. The local evaluation uses keyword-ranked extracts. It requires no account, package installation or external model. Reloading clears your work.

See the [workspace guide and tests](nexus/README.md) and [current progress and blockers](tasks/STATUS.md). The production platform described below is still in development.

## Why build Raggard?

Useful information is often scattered across different places. A document may explain a policy, a database may hold the latest numbers, and a software repository may show what actually changed. An AI assistant needs the right sources, enough context to understand them, and permission to access them.

Retrieval-augmented generation, usually shortened to **RAG**, means looking up relevant information to help an AI answer a question. Raggard builds on that idea by choosing how to investigate each question: search documents, read a current record, calculate a result, inspect code, or work through several smaller questions.

The aim is to make answers easier to verify, keep information current, and control access and resource use. Improvements in quality, speed or cost must be demonstrated through testing.

## What is planned?

- **Connect your information.** Bring together approved files, code repositories, PostgreSQL databases, compatible cloud storage, web services and AI tools. A setup interface will help administrators test connections, choose what to share and monitor updates.
- **Choose the right way to find an answer.** Combine exact searches, searches by meaning, live data lookups, calculations and code inspection. More complex questions can be broken into smaller steps within defined limits.
- **Show the evidence.** Link results to their sources, including the relevant document section, code location or data version. Flag missing, outdated or conflicting information instead of presenting it as settled fact.
- **Create reusable specialists.** A *context node* is a saved package of instructions, rules and approved sources for a particular job, such as reviewing a security alert. Each specialist has its own boundaries and can be updated independently.
- **Connect specialists into workflows.** Pass selected results between steps, pause for human approval, and keep a record of how a recommendation or decision was reached.
- **Choose how to use AI.** The design supports different model providers and aims to run on your own computer or server. External models may receive information only when the configured data policy permits it.

Later work includes questions about how facts changed over time, more integrations and additional ways to reuse previous work safely. These features have their own development and acceptance steps.

## A practical example

Imagine a security analyst asking: **“Does this alert need investigation, and what should we do next?”**

The planned workflow would:

1. Read the alert and the relevant system information from approved sources.
2. Gather supporting evidence, such as an internal policy or an allowed threat-information source.
3. Assess the event and identify anything that needs more information.
4. Suggest next steps, with reasons and links to the evidence.
5. Ask an authorized person to make any required approval decision, then include that decision in a report.

An AI recommendation would not itself approve an exception or make changes to a production system. Security operations is the first planned specialist area; the underlying design also supports software engineering, research and data analysis.

## Privacy, permissions and control

The planned safeguards include:

- Access only to explicitly permitted sources, with separate boundaries for different organizations, users and specialists.
- Read-only connections by default, with human approval for high-impact actions.
- Limits on time, tool use and AI usage, with records that help explain what happened.
- Credentials kept separate from information available to the AI.
- Source documents treated as information to examine, so text inside a document cannot grant new permissions or override security rules.

Encryption for stored and transmitted data, along with administrator controls for spending limits, is also required. These controls still need implementation and verification. The [security policy](SECURITY.md) and [current task status](tasks/STATUS.md) explain the requirements and remaining work.

## How will people use it?

The plan includes a management interface for connecting sources, configuring specialists and reviewing approvals. Developers and AI assistants will also be able to connect through programming interfaces and **MCP**, a standard way for AI tools to access other tools and information.

Raggard can be used as the information layer behind an existing assistant or application. The core engine is also intended to work without a graphical interface.

## Where the project stands

The architecture direction is approved. Work is currently focused on evaluating the software components it would rely on, checking their licenses and security, and testing important access and execution boundaries. Passing an individual experiment does not mean the application is complete or ready for production.

Local engineering can proceed alongside that evaluation. Try the [browser workspace](#run-raggard-nexus) or the [agent client](#ask-from-a-terminal-or-an-agent). The disposable PostgreSQL profile can also check access for the synthetic browser and agent journey. The production service still needs platform and runtime decisions, release testing and approval.

Technical contributors can follow the [development instructions](AGENTS.md) and [evaluation guide](evaluation/dependencies/README.md). The latest completed work, blockers and resume order are kept in [tasks/STATUS.md](tasks/STATUS.md).

## PostgreSQL evaluation

Run `python -B -m unittest evaluation.dependencies.postgres_controls.test_tls_cases` to check the [isolated database test](docs/phase0/execution/postgres-tls-43/REPORT.md) offline. It verifies that the client recognized its server and refused an untrusted certificate, a wrong server name, a missing password or an unencrypted connection. No installed database changes are needed.

Run `python -B -m unittest evaluation.dependencies.postgres_controls.test_scoped_cancel` to check that cancelling a query clears the caller's access before someone else uses the connection. This offline test checks the cancellation logic and a [recorded PostgreSQL run](docs/phase0/execution/postgres-cancel-42/REPORT.md).

Run `python -B -m unittest evaluation.dependencies.postgres_controls.test_checkpoint_profile evaluation.dependencies.postgres_controls.test_checkpoint_cases.CheckpointReceipt` to compare the [checkpoint dependencies](docs/phase0/execution/postgres-closure-41/REPORT.md) used in the recovery test with the current package list.

Run `python -B -m unittest evaluation.dependencies.postgres_controls.test_caller_cases` from the repository root to check who can read each sample row and what happens when access is withdrawn mid-query. This command checks the fixture and the [recorded PostgreSQL run](docs/phase0/execution/postgres-callers-40/REPORT.md) offline. The live run used synthetic identities in a disposable database.

Prefer [HNSW for asynchronous pgvector evaluation](docs/adr/0010-async-hnsw.md). Direct async flat setup fails on the pinned adapter. The evaluation profile has no automatic fallback.

For the local Ubuntu 24.04 WSL2 host, use the [WSL qualification guide](evaluation/dependencies/postgres_controls/WSL.md). The [live results](docs/phase0/execution/postgres-wsl-29/REPORT.md) include a direct async flat-index setup failure.

Raggard uses PostgreSQL for application storage and checkpoints. Use the [PostgreSQL-only evaluation profile](evaluation/dependencies/README.md) for dependency checks. SQLite and sqlite-vec are excluded. The [selection decision](docs/adr/0009-postgresql-only.md) keeps DSPy comparison work separate.

Before staging Python wheels, run `python -I -B evaluation/dependencies/verified_profile.py` from the repository root. It prints the 60 reviewed pins or stops on a mismatch. Use the [verified staging command](evaluation/dependencies/README.md#active-postgresql-profile). The historical inventory includes DiskCache 5.6.3 and must stay out of active installations.

The retained Ubuntu PostgreSQL 16.15 server is affected by CVE-2026-6460. Do not start it. Live evaluation requires the [pinned PGDG 16.16 profile](evaluation/dependencies/postgres_controls/README.md). The [package review](docs/phase0/execution/postgres-cve-22/REPORT.md) covers this CVE only.

To check the saved [PostgreSQL handoff](docs/phase0/execution/postgres-portability-45/REPORT.md), [MCP wheels](docs/phase0/execution/mcp-closure-46/REPORT.md) and [document exports](docs/phase0/execution/document-portability-47/REPORT.md), run this from the repository root. It reads synthetic receipts offline and does not start a database.

```powershell
python -B -m unittest evaluation.dependencies.postgres_controls.test_portability_profile evaluation.dependencies.test_mcp_closure evaluation.dependencies.test_document_portability
```

For a new live observation use the [separate WSL portability profile](docs/phase0/execution/postgres-portability-45/REPRODUCE.md). It checks both host tools and uses a temporary copy of the verified lab. Keep the original profile unchanged.

## Check local runtime and recovery evidence

These checks compare saved file identities and synthetic database outcomes. They run offline from the repository root. They do not download models or start PostgreSQL.

```powershell
python -B -m unittest evaluation.dependencies.test_assets49 evaluation.dependencies.test_assets49a evaluation.dependencies.test_assets49b evaluation.dependencies.postgres_controls.test_recovery evaluation.dependencies.postgres_controls.test_contention
python -B -m unittest evaluation.dependencies.test_migration_routes evaluation.dependencies.test_schema52
```

The [asset inventory](docs/phase0/execution/assets-49/REPORT.md) links the selected files to [embedding provenance](docs/phase0/execution/assets-49a/REPORT.md) and [local runtime versions](docs/phase0/execution/assets-49b/REPORT.md). The [MCP test](docs/phase0/execution/mcp-48/REPORT.md) checks whether an authorized read stops working when permission is withdrawn. The [recovery test](docs/phase0/execution/postgres-recovery-50/REPORT.md) checks that a replacement worker can finish a saved job after a database restart while the old worker cannot. The [overlap test](docs/phase0/execution/postgres-contention-51/REPORT.md) checks what happens when two approvals arrive together. The [schema check](docs/phase0/execution/schema-52/REPORT.md) confirms that different readers agree on the same document. The [dependency table](docs/phase0/execution/migration-53/REPORT.md) shows which packages need retesting together. The [workflow test](docs/phase0/execution/workflow-54/REPORT.md) pauses for a decision and checks permission again before returning a result.

To check the saved [approval and budget handoff](docs/phase0/execution/postgres-handoff-55/REPORT.md), [graph transfer and rollback](docs/phase0/execution/postgres-cutover-56/REPORT.md) and [competing resume requests](docs/phase0/execution/postgres-switch-57/REPORT.md), run the command below. It checks whether a paused job stayed with one reader and kept its budget when two operations competed.

```powershell
python -B -m unittest evaluation.dependencies.postgres_controls.test_handoff evaluation.dependencies.postgres_controls.test_cutover evaluation.dependencies.postgres_controls.test_switch
```

Live tests require their separate isolated environments. These results apply to local evaluation only.

## Run the planning sandbox on Windows

From the repository root in a regular PowerShell window with Python and the Codex CLI (`codex.cmd`) on PATH, run

```powershell
python -I -B scripts/sandbox.py
```

The launcher copies only the planning inputs and checker to a temporary directory, restores LF line endings there for manifest checks, and runs the checker with Codex's Windows read-only policy. It removes the copy on exit. The expected result is nine rejected mutations and a final PASS. Windows can reject nested sandbox launches with `CreateRestrictedToken failed: 87`. Use a regular terminal outside the existing sandbox in that case.

Use this for trusted project checks only. The copy does not restrict what host files the process can read. The 60-second timeout applies to the launcher and may leave child processes running. Production worker isolation and dependency experiments remain separate.

Run the launcher's unit tests with `python -B -m unittest scripts.test_sandbox`.

## Explore the project

| Document | What it explains |
|---|---|
| [Core product plan](PRD.md) | What the information engine should do and how success will be measured. |
| [Connections and specialists plan](docs/requirements/resource-integration/PRD.md) | How people will connect sources, create specialists and combine their work. |
| [Architecture](ARCHITECTURE.md) | How the main parts fit together and where their boundaries are. |
| [Development plan](DEVELOPMENT_PLAN.md) | The order of work and the approvals required along the way. |
| [Definition of done](DEFINITION_OF_DONE.md) | What must be demonstrated before work is considered complete. |
| [Security policy](SECURITY.md) | The access, isolation and safety requirements. |
| [Current progress](tasks/STATUS.md) | What has actually been checked and what remains blocked. |

Raggard was previously called **ACE (Agentic Context Engine)**. Older references to ACE describe the same project.
