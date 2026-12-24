# Planning review

## Scope and owners

The reviewer decides whether to authorize the [tasks](tasks.md) against the [pilot merge](matrix.md). Require explicit approval of the planning digest before prompt D. The operator must confirm private disposable hosts, existing offline dependencies, local synthetic grants, loopback, browser and cleanup permissions. The review lead assigns independent security, engineering, regression and UX reviewers. A missing environment stays open. The designated human reviewer retains sign-off. No release decision follows.

## Planning checks

OpenSpec 2.4.1 used the local offline npm cache with telemetry disabled. Before creation, strict validation passed for 32 items, eight changes and 24 specs. No overlapping pilot reconciliation was found. No product checks ran. See the [log](decisions.tsv) and [planning checklist](todo.md).

## Review findings and validation

The independent regression reviewer verified the ZIP, comparisons and scope, then requested corrections before sealing. The lead checked the candidate tests, fixture builder and README. A fresh engineering reviewer confirmed the following corrections and found no remaining material planning blocker.

- Check D distinguishes invalid input (422) from unavailable evidence (404). Check E permits private compatible reuse with fresh approval while the old reader remains denied. It also covers expiry and legacy reads.
- Check C requires positive reuse at 128000 in addition to the existing overrun control. Any missing case stays open.
- Both launcher examples now use the fixture checkout subdirectory and require a private output directory with hard links. Python 3.10+ and PowerShell 7 on Windows are explicit.
- The disposable clone accounts for generated screenshots. Each run inventories them separately from inputs and retains only reviewed, redacted output.

The lead checked correctness and safety against local Git objects, then checked scope, links, task ownership and reproducibility. Both pilot JSON files map to the eight rows. The ZIP and four member hashes, four manifest hashes and Git object IDs matched the matrix. OpenSpec generated an untracked default config during creation. The lead removed only that generated file and repeated validation. The 24 pre-existing changed or untracked files and the Git index entries matched their initial inventories.

From the planning root with telemetry disabled, use the cached prefix `npm.cmd exec --offline --yes=false --package=@fission-ai/openspec@2.4.1 -- openspec` for each command.

| Command after prefix | Observed |
| --- | --- |
| `validate rg-eval-candidate-evidence-reconciliation --strict` | Exit 0, valid |
| `validate --all --strict --json` | Exit 0, 33/33, nine changes and 24 specs |
| `status --change rg-eval-candidate-evidence-reconciliation --json` | All four planning artifacts done. All 11 execution tasks remain unchecked in tasks.md. |

The review covers planning only. No independent runtime acceptance, host availability, CI evidence, product tests, release decision or PostgreSQL authority was established.

## Digest procedure

From this directory sort the listed relative paths by UTF-8 bytes with forward slashes. Hash each file's exact bytes with SHA-256. Write one lowercase hex digest, two spaces, path and LF per line in `review.sha256`, without a BOM. The review ID is SHA-256 of that file. Exclude the manifest itself, the handoff containing its digest and any future evidence. Reject unlisted planning changes. Verify original bytes before applying any approved task marks. Keep the reviewed manifest unchanged.
