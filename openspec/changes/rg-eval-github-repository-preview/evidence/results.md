# Raggard repository test

23 December 2026. The checkout's configured GitHub origin identifies mmarti8895/raggard. The local commit under test is `827a0882c988234e37c5d1ce4e5f90f2626bfa90`. No request to GitHub, remote freshness check, branch claim, fetch, catalog or grant. No local working files supplied sample content.

Using Node 24.14.0 and Git 2.53.0.windows.1, called nexus/agents/git.mjs listGitTree on the local checkout with that full pin, an eight-second deadline and a single docs/requirements scope. Applied regular-file and Markdown filtering and openGitFile at the same pin. Five Markdown blobs entered the folder simulation. Four were eligible after content inspection. One failed privacy checks and is represented only by a count.

| Selected path relative to docs/requirements | Bytes |
| --- | ---: |
| context-workspace/PRD.md | 19,071 |
| resource-integration/PRD.md | 33,969 |
| Total | 53,040 |

The [interactive selection example](../../rg-eval-folder-tree-selection/evidence/preview.html) uses measured metadata from this checkout. It models folder budgets, not repository authorization or Git search capacity. The [reproduction](../../rg-eval-folder-tree-selection/evidence/results.md) explains how to check the example. No end-to-end GitHub connector or operator authorization claim.
