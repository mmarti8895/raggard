# Implementation decision

These are two proposed scopes. Nothing here authorizes execution. Recommend starting with the folder tree. The GitHub project inspection used the pinned checkout and requires no service credentials.

| Change | Proposed scope | Planning SHA-256 |
| --- | --- | --- |
| [rg-eval-folder-tree-selection](../proposal.md) | Real folder selection before approval, capacity checks and exact subset revisions | `48ed516fa0a779d9487a807cd891c6464a080c357383cf80b35487c57802b523` |
| [rg-eval-github-repository-preview](../../rg-eval-github-repository-preview/proposal.md) | Preview a scoped local checkout of a GitHub project at an approved commit | `52dc53c4a8e7284bd240dc2ea531ce3e9e2e22bb9b6efde8b2329e9985a6dd0f` |

Each review.sha256 lists all six planning files including .openspec.yaml. Exclude only the manifest itself and evidence/. Sort change-relative slash paths by UTF-8 bytes. Reject links, duplicates, missing or extra planning files. Hash path, NUL, ASCII decimal byte length, NUL and raw contents in sequence. Preserve the unmodified planning bytes for review. A change to planning text requires a fresh review.

## Proposed folder approval

~~~text
$poteto-mode
$openspec-apply-change rg-eval-folder-tree-selection

I approve the reviewed folder selection plan only, aggregate SHA-256
48ed516fa0a779d9487a807cd891c6464a080c357383cf80b35487c57802b523
review.sha256 file SHA-256
1275cac5c939bee1d8d3ccda2185492a709639713e6a44ef35e33dacbb9b71dd

Use Prompt D under Raggard-OpenSpec-Poteto.md for FT01 through FT03.
Verify exact planning membership and the current chooser baseline first.
Reconcile shared ownership before editing. Limit work to the folder path
in nexus/app.mjs, app.css and collection.mjs, related existing test suites,
help, READMEs, local evidence and verified task marks. Use installed tools,
synthetic fixtures, offline browser checks and test-owned cleanup only.
Preserve prior evidence, security holds, current limits and approval gates.
Require failing tests, independent review, full changed-code coverage
and strict validation. No further narration session, external services,
GitHub connection, later source-manager groups, archive, commit or push.
Leave missing acceptance evidence open.
~~~
