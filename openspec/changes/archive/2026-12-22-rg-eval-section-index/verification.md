# Local acceptance and operator walkthrough

**Planning evidence only.** On Git base `18cae98`, Node 24.14.0, construct text as `"Orchid.\r\n".repeat(n-1)+"Finalmarker.\r\n"`. In a local in-memory probe, `splitPassages` counted 999, 1,000 and 1,001. The whole-file `passages` parser returned 999 and 1,000 then rejected 1,001. The existing workspace `indexFile` returned 3, 4 and 4 sections. This is a helper observation. Reproduce through real onboarding before any change. No implementation test has passed by virtue of this proposal.

## Fixture and walkthrough

Use an owned, private temporary parent with spaces. Create a synthetic Git repository named `Guide lab`, an independent private output directory named `Output lab` and no ordinary user data. Add a separate case to the [parity harness](../../../nexus/tests/parity.mjs). Keep the [existing evidence comparison](../../../nexus/tests/evidence-journey.mjs) and its pinned fixture unchanged. Add distinct fixture cases with 21 selected files, CRLF, Unicode, repeated lines, Markdown headings and a single final `Finalmarker` at line 1,001 in one file. Assert the actual passage count independently. Include a no-heading control. Establish a new pin for each changed fixture. Never use the application's own checkout as test input.

Run from the Raggard root after fixture setup. In either shell replace the placeholders with the full reviewed commit and absolute private fixture parent. Verify the preview before saving to a fresh file. No output path on preview. Require separate operator authority for each grant.

~~~powershell
$lab = '<absolute fixture parent>'
.\raggard.cmd catalog --repo "$lab\Guide lab" --include docs --indexed --json
.\raggard.cmd catalog --repo "$lab\Guide lab" --include docs --indexed --commit '<full commit>' --output "$lab\Output lab\guide.json" --json
.\raggard.cmd query Finalmarker --catalog "$lab\Output lab\guide.json" --repository --json
~~~

~~~sh
lab='<absolute fixture parent>'
./raggard catalog --repo "$lab/Guide lab" --include docs --indexed --json
./raggard catalog --repo "$lab/Guide lab" --include docs --indexed --commit '<full commit>' --output "$lab/Output lab/guide.json" --json
./raggard query Finalmarker --catalog "$lab/Output lab/guide.json" --repository --json
~~~

Also preview interactively and cancel. In the [existing paired workspace](../../../README.md#search-a-folder-or-a-whole-git-checkout) review the same pin independently, index, search and open the hit. Check the line and original bytes. Search an absent token, then withdraw and repeat. Never reuse an agent grant as a browser authorization.

## Test matrix

| Check | Observable result and retained proof |
| --- | --- |
| A · Ingestion | Assert initial failure at the actual indexed catalog boundary. Compare every parsed offset before and after deterministic grouping across headings, repeated text, Unicode and CRLF. All three sizes must index completely. |
| B · Preview | Test Windows .cmd and .ps1 and Unix ./raggard on their respective hosts. Check paths with spaces, clean stdout, no prompts with redirected input, safe diagnostics and unchanged exit contracts. Show indexed, reused, skipped and failed coverage distinctly. At the source cap and one unit over, verify exact acceptance or safe refusal and no residual publication. |
| C · Retrieval | Check unique hits on both sides of boundaries and in the last file. Compare whole-corpus BM25 ordering and deterministic ties against an independent small reference. Verify line, pin, path, SHA-256 and UTF-8 range by slicing raw Git blob bytes. Check materialization, worst-case candidate work and response limits independently. With otherwise valid inputs under 16 MiB test 128,000 versus 128,001 offsets at preview, publication, reuse and query. |
| D · Failure | A valid miss yields `insufficient_evidence` with empty claims and evidence. Missing scope or mixed IDs remain invalid. Remove or corrupt the companion before open, withhold a nonwinning object, change the grant mid-read and expire the clock. Require existing safe failure semantics without partial data. Include a miss on invalid scope. Explicit-ID controls keep their earlier behavior. |
| E · Refresh | Verify fresh build versus reuse on unchanged, edited, deleted and excluded files. Refuse different principal or checkout. Interrupt between sections with a deterministic hook and controlled clock. Revoke before refresh. Check no publication, no stale results, unchanged prior files and exact retry equivalence. |
| F · Interface parity | Use the same approved pin and unique term through each adapter below. Compare the hit, miss, denial and fresh recovery. Assert cleanup of grants, owned processes, listeners and private fixture roots. |
| G · Regression | Run focused and full relevant checks, measure existing ceilings, record environment versions and repeat the independent walkthrough. Include ordinary short catalogs, unindexed, navigation and existing optional semantic boundaries without enabling new models. |

For F, the CLI commands above correspond to `POST /eval/v1/query` with `{"query":"Finalmarker","scope":"repository"}`, Python `nexus_eval.query("Finalmarker", scope="repository", port=port)` and MCP `context_query` with the same object. Use existing HTTP authorization only on that transport. Confirm actual initialization and read-only tool discovery. Keep stdio output protocol-only. Browser confirmation and operator publication stay off the agent interfaces. Check real Chromium at narrow and wide layouts with keyboard-only navigation, focus, status announcements, contrast and automated accessibility checks. Record redacted captures. Inspect no-match, unavailable and retry states.

## Commands for implementation

From the repository root, use the existing locked tools and the installed matching browser. Substitute `npm` for `npm.cmd` on Unix. No automatic tool acquisition.

~~~text
node --test nexus/tests/onboard.test.mjs nexus/tests/sections.test.mjs nexus/tests/index.test.mjs nexus/tests/query.test.mjs nexus/tests/cli-search.test.mjs nexus/tests/http.test.mjs nexus/tests/mcp.test.mjs
npm.cmd --prefix nexus run lint
npm.cmd --prefix nexus test
npm.cmd --prefix nexus run browser
npm.cmd --prefix nexus run parity
python -I -B scripts/sandbox.py
openspec validate rg-eval-section-index --strict
openspec validate --all --strict
git diff --check
git status -sb
~~~

The repository's sandbox.py command checks governance artifacts. No guest launch is required. Report each operating system and launcher separately. An unavailable platform stays unverified and does not block independent local development. Use default synthetic parity only, with the new case registered in the default run. Preserve 100% line, function and branch coverage. Inspect the actual suite inputs before running. Record any unavailable dependency or permission as blocked. Do not install software or substitute simulated acceptance.

Record task ID, requirement, revision and candidate hash, environment, fixture and grant scope, exact commands and outcomes, red/green counts, budgets, reviewer findings, recovery and cleanup. Retain no tokens, private paths or unrelated documents. Link the evidence to each task. No release or Hermes acceptance follows from this packet.
