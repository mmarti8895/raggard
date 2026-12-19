# Raggard

Raggard is a project to help AI assistants find and use the right information from your documents, software projects, databases and other approved tools. Its goal is to produce useful answers that you can check against the original sources.

Think of it as a research assistant that knows where to look, checks what it is allowed to read, and shows its work.

## Run Raggard Nexus

For agent access, try the [local MCP, HTTP and Python evaluation](nexus/README.md#local-agent-evaluation). With Node.js 24+, Python 3.10+ and Git, run the following from the repository root to compare all three interfaces against a temporary document and a local repository.

```sh
npm --prefix nexus ci --ignore-scripts --no-audit --no-fund
npm --prefix nexus run parity
```

To [create a catalog from a repository](nexus/README.md#create-a-catalog-from-a-repository), preview an approved directory at the current Git commit. This example lists source IDs and paths without writing a file.

```sh
node nexus/onboard.mjs --repo . --include nexus/agents --exclude nexus/agents/http.mjs
```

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

The next steps are to finish that evaluation, compare candidate platforms and workflow approaches, and obtain approval to begin production implementation. Development can then build up from a small working source-to-answer path to the connection manager, specialists and workflows.

There is no application quick-start command yet. Technical contributors can follow the [development instructions](AGENTS.md) and [evaluation guide](evaluation/dependencies/README.md). The latest completed work, blockers and resume order are kept in [tasks/STATUS.md](tasks/STATUS.md).

## PostgreSQL evaluation

Prefer [HNSW for asynchronous pgvector evaluation](docs/adr/0010-async-hnsw.md). Direct async flat setup fails on the pinned adapter. The evaluation profile has no automatic fallback.

For the local Ubuntu 24.04 WSL2 host, use the [WSL qualification guide](evaluation/dependencies/postgres_controls/WSL.md). The [live results](docs/phase0/execution/postgres-wsl-29/REPORT.md) include a direct async flat-index setup failure.

Raggard uses PostgreSQL for application storage and checkpoints. Use the [PostgreSQL-only evaluation profile](evaluation/dependencies/README.md) for dependency checks. SQLite and sqlite-vec are excluded. The [selection decision](docs/adr/0009-postgresql-only.md) keeps DSPy comparison work separate.

The retained Ubuntu PostgreSQL 16.15 server is affected by CVE-2026-6460. Do not start it. Live evaluation requires the [pinned PGDG 16.16 profile](evaluation/dependencies/postgres_controls/README.md). The [package review](docs/phase0/execution/postgres-cve-22/REPORT.md) covers this CVE only.

## Run the planning sandbox on Windows

From the repository root in a regular PowerShell window with Python and the Codex CLI (`codex.cmd`) on PATH, run

```powershell
python -I -B scripts/sandbox.py
```

The launcher copies only the planning inputs and checker to a temporary directory, restores LF line endings there for manifest checks, and runs the checker with Codex's Windows read-only policy. It removes the copy on exit. The expected result is eight rejected mutations and a final PASS. Windows can reject nested sandbox launches with `CreateRestrictedToken failed: 87`. Use a regular terminal outside the existing sandbox in that case.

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
