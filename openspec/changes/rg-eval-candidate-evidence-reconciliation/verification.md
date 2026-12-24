# Replay the pilot after approval

These instructions describe future work. Prompt C runs only document checks, local Git and ZIP comparisons, independent planning review and strict validation. The [matrix](matrix.md) fixes all revisions. Check IDs below refer to product checks, not prompt letters.

## Prepare independent inputs

1. Verify the approved plan digest, [pilot inputs](matrix.md) and full object IDs. Read ZIP entries as data without extracting or executing content. Compare both JSON reports with the HTML and provenance. If the ZIP differs, preserve the discrepancy and block the pilot mapping. Never reconstruct a missing declaration.
2. Obtain permission for private disposable checkouts, temporary synthetic grants, local loopback, child processes and cleanup on each available platform. Use existing offline tools. No installs, staging of unapproved binaries, real credentials, external services, live database or authority operations. Inspect the candidate scripts and inherited environment first. Disable telemetry, network fetches, hooks, user profiles and external filters. Use a private temporary home and empty browser profile. Deny non-loopback traffic.
3. Use fresh local clones outside the shared worktree. From a trusted local repository with all required objects, use the following recipe once per host. Replace the two paths with verified absolute paths. Use a clean Git configuration. Reject unexpected filters, remotes in use, links, missing objects or extra source files. Never change the caller's branch, index or worktree.

~~~text
git clone --local --no-hardlinks --no-checkout --no-recurse-submodules "<local repository>" "<private root>/Pilot copy"
git -C "<private root>/Pilot copy" -c core.autocrlf=false checkout --detach 759c11f0767cea9bbc04d202ec25a24908f001e6
~~~

From that copy run `git rev-parse HEAD`, `git rev-parse "HEAD^{tree}"`, `git status --porcelain=v1 --untracked-files=all`, `git ls-files --eol` and `git diff --check`. Verify an empty source diff and inventory ignored inputs separately. Hash all used raw files, including launchers, locks, fixtures, generated inputs and any approved dependency tree. Compare with Git blobs and document each expected checkout conversion. The candidate's `.gitattributes` applies even with autocrlf disabled. Repeat at the end and on resumption. Block affected claims on unexplained drift. Never change candidate bytes to get a pass.

Check Node 24+, Python 3.10+, PowerShell 7 on Windows, Git supporting `--no-lazy-fetch`, the candidate's locked Nexus dependencies, native shells and an existing matching Playwright 1.60.0 Chromium build for Windows. Record actual versions and hashes. Historical references include Node 24.14.0 and Chromium build 1223. Require approved offline dependency availability in the isolated environment. Missing components block their checks. Linux needs native Unix execution and the original Linux agent scope. Record any WSL use explicitly. No Windows substitution or Linux browser claim.

Apply the archived budgets independently. Check 128 files, a 128 KiB grant, a 16 MiB companion, 60 seconds for validation, 3 seconds and 400000 bytes per Git command, 100000 UTF-16 units per file and across winning sources, 500 question units, 4 seconds per query and 16 KiB stdio frames. Limit materialization to 1000 shortlisted passages and three distinct answers. Record the observed boundary and refusal for each applicable limit. Verify legacy catalogs within the original scope.

Keep raw outputs private. In the disposable clone expect browser PNGs under `nexus/screenshots/`, including `section-index/`. Inventory and hash outputs after each command before another run can overwrite them. Exclude generated captures from input hashes. Inspect and redact before retaining any copy. Investigate unexpected writes even when ignored by Git. Retain only redacted records in the [specified locations](design.md). Use synthetic data and controlled clocks for interruptions. Bound each command with an approved local timeout, terminate only owned processes and record deadline expiry. Preserve application ceilings. Never infer cleanup from an exit code.

## Challenge the matching rule

Before accepting product results, have the reviewer classify isolated paper records against the expected tuple of merge, tree, input inventory, ID, scope version and platform. Vary one field at a time. Review the source data independently. Record expected and actual classifications in `controls.md`. Synthetic controls earn zero product credit.

| Input or change | Required decision |
| --- | --- |
| Complete synthetic matching D record, correct result and independent inspection | Current positive control only |
| Same record at closeout, or at the merge's second parent with identical tree | Stale, unmatched |
| F-WINDOWS relabeled from Linux agent-only evidence, or paired browser omitted | Wrong scope, no Windows credit |
| Right commit but a different version of the required check | Wrong scope |
| Absent E record | Missing evidence, no behavioral verdict |
| Altered test input or unavailable log behind a pass | Invalid proof, identify the gap and block credit |
| Current verified D returns a revoked hit | Observed failure, retain the defect even if a later run passes |
| Interrupted run with unverified disposal | Blocked until ownership and cleanup are reconciled |

## Run denial and recovery checks first

Run from the isolated root. Commands are probes. Record exactly which assertions ran. A passing file does not cover a missing subcase. Keep uncovered cases open and request separate scope for any needed test changes.

~~~text
node --test nexus/tests/query.test.mjs nexus/tests/index.test.mjs nexus/tests/http.test.mjs nexus/tests/mcp.test.mjs
node --test nexus/tests/index.test.mjs nexus/tests/onboard.test.mjs
node --test nexus/tests/onboard.test.mjs nexus/tests/sections.test.mjs nexus/tests/cli-search.test.mjs
~~~

| Check | Required observations |
| --- | --- |
| D | A valid miss yields `insufficient_evidence`, empty answer, claims and evidence. Missing scope, mixed IDs, invalid-scope misses, missing or corrupt companion, unavailable nonwinner, mid-read withdrawal and deadline expiry refuse safely. Require 422 for invalid request shapes and 404 for unavailable repository evidence. No stale or partial data. Retain explicit-ID behavior. |
| E | Test interruption between sections and deadline expiry separately. Require no partial output, unchanged prior bytes and deterministic retry. Withdraw the original pair to private storage. With fresh approval reuse only compatible bytes after edit, deletion and exclusion. Expect one built, one reused, two removed, identical companion bytes to a clean build and a fresh hit on line 1001. The old reader must still return 404. Reject another principal or checkout. Preserve compatible legacy reads. |
| A | Compare every original offset for 999, 1000 and 1001 parsed passages. Include CRLF, Unicode, repetition, heading and no-heading controls. Verify bounded groups up to 333 and complete coverage. Preserve the historical initial failure as history. |
| B | Compare human preview and redirected JSON. Distinguish indexed, reused, skipped and failed work. Cancel without publication. Test native caps separately below. |
| C | Compare global BM25 and deterministic ties to the archived independent scoring probe. Check the 998-filler case and duplicate refill separately. Validate paths, pin, digest, lines and exact UTF-8 blob slices. Check materialization, response and candidate bounds. For otherwise valid snapshots under 16 MiB compare 128000 and 128001 offsets in preview, publication, reuse and query. Stop at the first overrun before a fourth read in the sentinel case. |

The combined-offset test publishes 128000 without reuse and rejects 128001 with reuse. For C use the fixture in `nexus/tests/index.test.mjs` with 50000, 50000 and 28000 offsets across three files. Also preview the same eligible 128000 selection and publish to a fresh path with `--reuse` pointing to the approved first pair. Verify reuse counts, query the hit and compare the companion to a clean build. Check fresh publication refusal at 128001 separately. Record missing cases if the approved tools cannot exercise them.

## Exercise each native launcher and interface

Use the synthetic repository builder in `nexus/tests/repository.mjs` and the section case in `nexus/tests/parity.mjs`. Create private paths with spaces. For B also prepare separate pins with exactly one selected file under docs containing 100000 or 100001 ASCII letters and no final newline. Independently count UTF-16 units. Precreate a private Output lab directory that supports hard links. Use a fresh output path for each approved attempt. Replace the sample Guide lab path with the builder's actual checkout root and use the fixture commit. Repeat these Windows commands with `.\raggard.ps1`.

~~~powershell
.\raggard.cmd catalog --repo "<lab>\Guide lab\checkout" --include docs --indexed --json
.\raggard.cmd catalog --repo "<lab>\Guide lab\checkout" --include docs --indexed --commit "<fixture pin>" --output "<lab>\Output lab\guide.json" --json
.\raggard.cmd query Finalmarker --catalog "<lab>\Output lab\guide.json" --repository --json
~~~

~~~sh
./raggard catalog --repo "<lab>/Guide lab/checkout" --include docs --indexed --json
./raggard catalog --repo "<lab>/Guide lab/checkout" --include docs --indexed --commit "<fixture pin>" --output "<lab>/Output lab/guide.json" --json
./raggard query Finalmarker --catalog "<lab>/Output lab/guide.json" --repository --json
~~~

Preview without output first. Also check interactive cancellation and closed stdin. Publish only with separate synthetic grant approval for the reviewed pin. At the cap require success. One unit over must exit 2 with empty stdout, safe actionable stderr and neither output file. Exercise the refusal with a fresh requested output. Inspect both files after success. Use the query example for the long fixture.

For F-WINDOWS run `npm.cmd --offline --prefix nexus run parity`. For F-LINUX run `(cd nexus && PYTHON=python3 node tests/parity.mjs --evidence-agents)` on Linux. Both include the section journey. Default Windows parity also imports `postgres-browser.mjs` with `postgres-fixture.mjs`. Verify synthetic-only operation, including the full Node suite, before launch. Block any command requiring real resources. No live PostgreSQL, Q, host binding or source implementation.

Compare native CLI to `POST /eval/v1/query` with `{"query":"Finalmarker","scope":"repository"}`, Python `nexus_eval.query("Finalmarker", scope="repository", port=port)` and initialized read-only MCP `context_query` with the same payload. Require protocol-only stdout and transport-specific authorization. On Windows pair Chromium independently. No shared grants. Confirm these observations in withdrawal and restart cycles.

- At the archived 21-file fixture pin `bf81d1ba77236c48f41e500ecc6019669952d182`, check `docs/guide-20.md` against raw Git blob SHA-256 `1164d201cbea121a09cf1161d9d372d86084f6ce6f91145b8dc778ea11df059d`. Compare Leftsignal line 331 [4620,4631), Rightsignal line 333 [4644,4656) and Finalmarker line 1001 [13993,14005). Investigate pin drift before credit.
- Verify absent and excluded terms, authorization failures, withdrawal and fresh approval. After withdrawal expect CLI 3, HTTP and Python 404, MCP tool error and cleared browser evidence. Fresh approval restores the original citation.
- Retain redacted Windows captures at 390, 820 and 1440 pixels. Inspect keyboard navigation, focus, status announcements, contrast, automated accessibility, timeout, cancellation and recovery. Verify grant disposal, listeners, child exits and private root cleanup.

## Run G and review the packet

~~~text
node --test nexus/tests/onboard.test.mjs nexus/tests/sections.test.mjs nexus/tests/index.test.mjs nexus/tests/query.test.mjs nexus/tests/cli-search.test.mjs nexus/tests/http.test.mjs nexus/tests/mcp.test.mjs
npm.cmd --offline --prefix nexus test
npm.cmd --offline --prefix nexus run lint
npm.cmd --offline --prefix nexus run browser
python -B -X utf8 -m unittest scripts.test_tracks scripts.test_sandbox
python -I -B scripts/sandbox.py
git diff --check
git status -sb
~~~

Run the original Windows regression scope and record actual totals, skips and budgets. Require 100% lines, branches and functions. Include short, unindexed, navigation and existing optional semantic boundaries without activating a model. Have a fresh reviewer repeat the operator journey. Report any unmet coverage or missing observation without relaxing the gates.

With telemetry disabled, use the verified offline OpenSpec CLI. Run `openspec validate nexus-incremental-indexing --type spec --strict` and `openspec validate --all --strict` in the pilot copy. The original change is archived. Do not recreate it. In the planning checkout run `openspec validate rg-eval-candidate-evidence-reconciliation --strict` and `openspec validate --all --strict` separately. Schema validation is independent of runtime evidence.

Reconcile all runs against the [review rules](specs/section-index-evidence-review/spec.md). Report remaining decisions by owner. Withhold acceptance on any omitted assertion, unauthorized step, unresolved failure or uncertain cleanup. No remediation on the pinned copy.
