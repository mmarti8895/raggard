# Local command design

## Context

[README](../../../../README.md) mixes three jobs. The browser reads a grant file. The agent examples run a query over an independent catalog. The Python command checks proposed v1 requests. All three can succeed without the user receiving the same kind of result.

## Goals / Non-Goals

Let a person start with one command and work without a JSON editor, environment variables, shell pipelines or inline JavaScript. Provide the same choices as explicit arguments for repeat use. Use the existing search, source and validation rules.

Limit this change to a trusted local checkout. Leave production dispatch, hosted models, new grants for remote users, HTTP server management, automatic model installation and OS-wide installation out of scope. Keep existing MCP, HTTP, SDK and CLI recipes for advanced use. A guided terminal does not satisfy the separate first-use browser requirement.

## Decisions

### Start at the checkout

Propose `.\raggard.cmd` on Windows and `./raggard` on Linux. Examples below shorten either path to `raggard`. No global executable is assumed. A bare launch in a terminal shows this proposed menu.

```text
Raggard   Local workspace

1  Start the sample workspace and show its address
2  Connect a folder or Git project
3  Search an approved catalog
4  Prepare a Git catalog for an assistant
5  Check a request without sending it
6  Check this computer or set up local tools
0  Quit
```

Show the next question only when it applies. Offer Back and Cancel. Explain which data will be read and which files will be written. Never show confidential values in a suggested repeat command. A prompt can accept a question without putting it in shell history. Flag examples are for non-sensitive text.

For option 5, let the user pick **Query** or **Node run**. Ask for the question and one or more source IDs, or the node name, version and individual input fields. For example, ask for field name `event_id` and value `evt-123` separately. Offer **Check**, **Back** and **Cancel**. Return to the menu after displaying the outcome. A successful check never offers to execute the request.

| User goal | Proposed command | Observable result |
| --- | --- | --- |
| Find missing tools | `raggard doctor` | Report readiness by feature and give a next step. |
| Prepare local search | `raggard setup` | Confirm the locked Nexus install, or report it is ready. |
| Prepare request checks | `raggard setup --checks` | Confirm the project-local Python qualification environment. |
| Try the basic browser | `raggard open` | Start the server and print its local URL. Leave opening the browser to the user. |
| Work with two sources | `raggard workspace --repo . --folder "../Release notes"` | Confirm the roots and Git revision. Pair privately and preview in the browser. |
| Use prepared local models | `raggard workspace --folder ../notes --retrieval hybrid --model-port 18181` | Enable the existing model controls. The user still selects Qwen and presses Ask. |
| Review a Git selection | `raggard catalog --repo . --include nexus/agents --indexed` | Show the full commit, eligible source IDs, skips and counts. Offer a separate save step in a terminal. |
| Find a passage | `raggard query "RAGFlow" --catalog nexus/example.json --source requirements` | Print matching text and source locations. No HTTP token or second terminal. |
| Search an indexed snapshot | `raggard query "deadline" --catalog ../private/project.json --repository` | Rank only approved Git files in that catalog. |
| Check a query | `raggard check query "Where is token redaction implemented?" --source repo-123` | Report local validation for `POST /v1/query`. |
| Check a node request | `raggard check node run security.threat-analysis --version 1.2.0 --input event_id=evt-123` | Report local validation for `POST /v1/nodes/{id}/runs`. No node runs. |

### Share argument handling and preserve existing behavior

Use a small Node 24 entry point in `nexus/cli.mjs`. Launchers locate it relative to themselves and preserve the caller's directory for user paths. Keep parsing and prompts in Node. Use built-ins for help, doctor and setup. Load optional code only for the selected command. Resolve trusted executables and pass argument arrays without constructing shell commands. Never evaluate user input as script text. Verify Windows argument forwarding with quoted paths and shell metacharacters.

| Owner | Translation |
| --- | --- |
| [Python validator](../../../../src/raggard/v1/cli.py) | Pass the verb and optional resource to the checkout's `raggard-contract`. Send bounded UTF-8 JSON over private stdin. Keep [from_cli](../../../../src/raggard/v1/interfaces.py) as the authority. |
| [Local catalog](../../../../nexus/agents/query.mjs) | Use `openCatalog` in process for the operator's explicit local catalog. Reuse [onboard](../../../../nexus/agents/onboarding.mjs) for Git preview and publication. |
| [Connected workspace](../../../../nexus/connected.mjs) | Reuse `createWorkspace` and the existing [pairing rules](../../../../nexus/connect.mjs). Keep the [basic browser](../../../../nexus/start.mjs) separate. |

Use one command description per action for help, flags and prompts. Convert both input paths to the same validated options before invoking an adapter. A Python-only command would make the basic browser depend on Python and still require Node. A PowerShell wrapper would duplicate prompts on Linux. A permanent background server would add credentials and lifecycle work to a local file search.

### Keep setup explicit

Resolve the checkout from the launcher's location. Run npm only in its absolute `nexus` directory and uv only at its absolute project root. Isolate child environments from overrides that redirect installs or select another project. Refuse linked or ambiguous destinations. Preserve the caller's directory for user-selected files only.

Check Node 24 first. Check npm, Git with local-only object reads, Python 3.12, uv and optional model files only where relevant. Doctor performs local checks without loading user files or contacting providers. Distinguish an absent optional model from a broken installation. Report local readiness only.

Require an interactive confirmation for setup. Show the target and any network access first. Do not prompt or install when redirected. After consent, use the existing lockfiles. Use the Nexus equivalent of `npm ci --ignore-scripts --no-audit --no-fund` on a fresh dependency directory. Use `uv sync --frozen --extra qualification --no-dev --no-python-downloads` for checks in a fresh project environment. Check installed versions and smoke-test existing installations before writing. Reuse healthy environments including developer environments. Stop on mismatches, ambiguous ownership or partial installs. Never prune an existing environment, change locks or install system tools. A failed setup names the affected component and a safe recovery step. Serialize concurrent setup for the same target and verify readiness after setup.

### Separate checks from live retrieval

For `check query`, map the question and repeated `--source` arguments to `query` and `source_ids`. For `check node run`, pass the node ID as `--resource` and send `version` and `input`. Split each `--input` at its first equals sign. Keep values as strings, reject duplicate or empty keys and never infer nested types. Keep structured input available through the original validator. Enforce its 65,536-byte bound before dispatch. In human mode print "Validated locally. Nothing sent." and the route template on success. In JSON mode keep the existing `validated`, `operation`, `path` and `method` fields. They describe a check only. Validation establishes neither access nor source existence.

For live `query`, require `--catalog` and exactly one selection style. Map 1 to 20 unique `--source` IDs to explicit selection. Preserve the engine default when no option is set. Allow `--retrieval lexical|vector|hybrid` or `--navigation definition|call|reference`, never both. Map `--repository` to repository scope on an indexed Git catalog with up to 128 entries. Only optional hybrid ranking applies there. Preserve its explicit keyword fallback warning. Explicit-ID semantic queries must fail when the encoder is missing. Keep source versions, warnings and no-match status visible. The command grants no access to an existing browser or remote service.

### Keep permissions visible

Use [the existing source rules](../../../../nexus/README.md#source-grants). A connected session takes one folder, one Git checkout or both, with disjoint roots. Resolve Git HEAD to a full commit and show it before confirmation. Never follow subsequent branch changes. Warn that preview reads files. Create a private temporary grant outside the selected roots, keep it for live rechecks and clean up only owned files on normal exit, failed launch, expiry or interruption. If privacy cannot be established, refuse launch. Retain the existing terminal, loopback, Host, Origin, one-time code and session checks. Only an explicit model port enables generation controls. Ignore ambient model settings for this new launcher.

The current `createWorkspace` clears state when the session closes but leaves the HTTP listener active. Add an optional internal, once-only close notification for the CLI owner. After the close response finishes, stop accepting connections, bound the drain and release the grant. Handle expiry before and after pairing, detected revocation, startup errors and interrupts through the same cleanup path. Closing a tab alone need not send a close request. Preserve the existing launchers' behavior.

Catalog creation is a separate operator action. Reuse literal include and exclude selectors, `--indexed`, `--semantic` and `--reuse` under their existing constraints. Default to preview. For scripts, require both `--commit FULL_ID` and `--output NEW_PATH` to save. Interactive save confirms the displayed pin and asks for a private destination. Reject overwrites, changed selections and partial publication. Explain that a new catalog leaves old grants active. Never accept a principal or tenant override.

### Make output safe for people and scripts

Provide command help and actionable errors. `doctor` returns 0 when basic startup works even if optional tools are absent. Report each optional feature separately. Only guided mode fills missing arguments. Explicit subcommands reject incomplete input except for documented confirmation steps. Without an interactive terminal, never prompt. Allow `--json` on doctor, catalog, query and check. It suppresses prompts. Emit a single success object on stdout, with the existing result schema for query, check and catalog. Send sanitized diagnostics to stderr. Escape terminal control characters in human output. Do not echo raw requests, credentials, pairing codes in logs or private paths in errors. Apply [contract exit codes](../../../../docs/contracts/interfaces.md#python-sdk-and-cli) where applicable. Use 0 for a completed operation including an empty search, 2 for invalid input, 3 for denied or hidden sources and 4 for unavailable tools. Preserve 5 for partial work and 6 for conflicts when signaled. Cancel before approval without side effects. Bound subprocess startup, setup and checks, propagate cancellation and reap owned children. Use initial ceilings of 10 seconds for validation and 5 minutes per setup tool after consent. Keep the existing shorter source and query deadlines. Interactive servers live until stopped or expired.

## Risks / Trade-offs

An argument can remain in shell history. Offer prompts for sensitive questions and prohibit secret flags. Keep pairing output on a private terminal. A crashed process can leave a temporary grant. Never discover or reuse it automatically. Keep original commands as the rollback path. Disable the new launchers if parity or permission checks fail. No migration is needed.

## Planning evidence

At `c059d57`, both README validation requests returned exit 0 with route metadata only. Adding a caller-supplied tenant returned 2. The existing catalog query for `RAGFlow` returned three passages from `requirements`. Git preview selected 18 files under `nexus/agents` after excluding `http.mjs`. These observations establish baselines for the adapters. The proposed commands and menu remain unimplemented.
