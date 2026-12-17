# RG-P0-DEPS-SQLITE-INSTALLABLE-07

On 2026-12-17 the owner selected **installable software** for the sqlite-vec distribution review. This resolves the distribution target in the [previous handoff](../sqlite-provenance-05/handoff.json). License election, packaging approval and publication remain separate decisions.

This unit supports OpenSpec `rg-p0-deps` task 2.3 and CORE-009, CORE-011, CORE-012 and HUB-024. It depends on 1.1, 2.1, [notice evidence](../sqlite-notice-04/REPORT.md) and [source correspondence](../sqlite-provenance-05/REPORT.md). The lead owns the three Git checkout rules and evidence updates. Acceptance for this unit requires a byte-exact checkout of all three proposed notices under both Git line-ending modes and rejection of altered inputs. It does not authorize a product installer, repackaging, a dependency change or a license decision.

## Recipient checks

The [retained wheel](../sqlite-notice-04/byte-verification.json) is sqlite-vec 0.1.9 for Linux x86_64, SHA-256 `1515727990b49e79bcaf75fdee2ffc7d461f8b66905013231251f1c8938e7786`. It contains no embedded notices. No new wheel was installed or executed.

1. Before packaging, bind the actual wheel and its six members to the [archive inspection](../sqlite-notice-04/archive-inspection.json). Review any transformed files separately. The [configuration](../sqlite-provenance-05/research/vec_config.response) shows package-level alternative license intent. Preserve both texts pending a reviewed election. The reproduced initializer does not establish historical generator identity or rights to redistribute the generated output.
2. Inventory the files actually shipped, including static and vendored components. Distinguish host libraries from bundled ones. The [native inventory](../resume-05/native/run-03/inventory.json) binds vec0.so to SHA-256 `5923730861b86c707cca5602b5f91092f9e52a46706dbc6e269fd4bb9c4498e8`. Its libc.so.6 resolution is ambiguous. Actual runtime linkage remains unobserved.
3. For each approved installer, retain its digest, platform, installed paths and checks from a clean installation as an ordinary recipient. Confirm offline access to all applicable notices without the repository. Compare the three proposed files with [SHA256SUMS](SHA256SUMS) from a trusted checkout. Reassess additional notices, changes and source obligations against the [proposal](../sqlite-notice-04/PROPOSAL.md) and actual distribution contents. The current attribution file describes a proposal. Any final revision needs separate review and new hashes.
4. Obtain independent license review of the complete distribution and record approval separately. No installer or final recipient delivery was available. Task 2.3 stays open.

## Checkout regression

Git 2.53.0.windows.1 at base `17b9635bec521864e14ba2fc015be71b01e39618` converted LF to CRLF in all three files under core.autocrlf=true. A native Codex reviewer independently verified all three Git blobs, byte counts and the CRLF-only differences against the [original manifest](../sqlite-notice-04/MANIFEST.sha256) (Git bytes SHA-256 `ccbf94784802a5f60594dcc19b3810bb63249fba958aeea1f879158a7217ca2d`). The reviewer also confirmed the native, generated-output and delivery gaps. No gstack review skill was installed. This was a technical review only.

The [Git attributes](../.gitattributes) limit LF checkout to those three exact paths. No tracked notice content changed. The checksum list uses the original digest and basename for each file. Compare raw bytes without normalization. From the repository root in PowerShell with Git for Windows, use fresh output paths.

```powershell
$n = 'docs/phase0/execution/sqlite-notice-04/proposed-notices'
$sum = (Resolve-Path docs/phase0/execution/sqlite-installable-07/SHA256SUMS).Path
$d = Join-Path $env:TEMP ([guid]::NewGuid().ToString())
foreach ($mode in 'true','false') {
    git -c core.autocrlf=$mode checkout-index --prefix="$d/$mode/" -- "$n/ATTRIBUTION.md" "$n/LICENSE-MIT" "$n/LICENSE-APACHE"
    if ($LASTEXITCODE) { throw 'checkout failed' }
    Push-Location -LiteralPath "$d/$mode/$n"
    try {
        & 'C:/Program Files/Git/usr/bin/sha256sum.exe' --check --strict $sum
        if ($LASTEXITCODE) { throw 'notice mismatch' }
    } finally { Pop-Location }
}
```

Before the rule, the true checkout failed all three digests (exit 1). Both fresh checkouts and the refreshed working copy passed all three (exit 0). In isolated copies, omitting LICENSE-APACHE failed only that file. Appending one ASCII exclamation mark to LICENSE-MIT failed only that file. Both negative checks exited 1. Existing CRLF checkouts need a fresh export before packaging.

## Other recovery checks

For 2.2, the Ubuntu JSON lookup timed out after 15 seconds and the public advisory page returned zero bytes within 25 seconds. The [earlier distribution disposition](../resume-05/native-disposition-06/REPORT.md) remains unresolved. No inference about a backport follows from the upstream fixed release.

For 3.3, SHA-256 over `git show HEAD:<path>` matched all four [source pins](../postgres-asyncflat-21/source-receipt.json). All four Windows worktree copies differed. This Windows shell runs commands, but lacks the [pinned Linux interpreter and repository path](../../../../evaluation/dependencies/postgres_controls/index.py). The final 62-test suite, preflight, native matrix and signal observers remain unverified. Follow [AsyncFlat21 recovery](../postgres-asyncflat-21/RESUME.md) on the qualified host. No approval or dependency gate changed.

## Integration checks

A second native reviewer independently confirmed the three working and Git-filtered notice hashes in both modes, four AsyncFlat21 Git hashes and report links. No material findings. All 15 relative links resolved. `openspec.cmd validate rg-p0-deps --strict` and `git diff --check` passed. `python -I -B scripts/sandbox.py` ran the planning self-test against an LF snapshot and passed 170 requirements, 42 tasks and eight negative controls. `openspec.cmd instructions apply --change rg-p0-deps --json` still reports 4 of 17 complete.
