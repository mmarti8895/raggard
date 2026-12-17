# RG-P0-DEPS-DSPY-METADATA-09

This bounded check supports OpenSpec `rg-p0-deps` task 3.4 and CORE-009, CORE-011, CORE-012 and HUB-024. Task 1.1 is complete. The lead owns this directory and status links. The [compatibility review](../compatibility-04/REPORT.md) identifies missing provenance for nested DSPy assets. The [vendor inventory](../maintenance-02/native-vendor/assessment.json) pins the metadata declaration.

Check the DSPy 3.5.0 wheel and source distribution against retained PyPI hashes. Compare the exact declared LiteLLM 1.108.3 wheel's metadata and license with the bundled snapshot and license. Report byte differences separately from semantic differences, preserve any discrepancies and obtain independent review. Use bounded, read-only archive inspection. Do not import candidates, run build scripts, select models, enable caching or recursion, or make provider calls.

Related unit RG-P0-DEPS-LM15-09 uses the same inputs, requirements and ownership. Check the separate lm15 declaration against both DSPy archives. Compare vendored files to the named source revision if available. Distinguish final file correspondence from proof of the upstream patch sequence. No source checkout or build is required.

## Results on December 17, 2026

The [comparison receipt](comparison.json) binds four archives, 87 matching DSPy wheel and source-distribution members, and the Git history. Both DSPy archives match the [3.5.0 release hashes](../../dependency-results/resolution/metadata/dspy.json). The two provenance declarations match the retained inventory exactly.

| Asset | Evidence |
|---|---|
| Model metadata | The gzip payload expands to 3,002,585 bytes identical to `litellm/model_prices_and_context_window_backup.json` in the declared macOS wheel. The declared SHA-256 covers the expanded bytes. The JSON contains 4,256 unique top-level keys including `sample_spec`. This is not a model count. |
| LiteLLM license | All 1,419 bytes match the wheel license. The four DSPy metadata files match across its wheel and source distribution. Only the data and license are attributed to LiteLLM by this check. |
| lm15 source | All 81 bundled files match the corresponding blobs at the declared fork revision. The sole upstream directory entry absent from both packages is the editor file `lm15-python2.code-workspace`. The separately bundled license matches the 1,074-byte repository LICENSE. The declaration accounts for the remaining file. |
| lm15 history | The [upstream tag response](upstream-tag.json) points to `b30ff1f638b2993415c3b697152245f82bbb1e25`. Each of the 12 declared patches has exactly the preceding commit as its parent, starting at that base. The final fork commit changes only `DOWNSTREAM_PATCHES.md`. |

The [upstream lookup](https://api.github.com/repos/lm15-dev/lm15-python/git/ref/tags/v2.2.0) returned a direct commit reference. The same tag lookup under cmpnd-ai returned HTTP 404. The fork was verified by commit identity. No signature or historical tag immutability is inferred.

## Reproduction and limits

On Windows, Python 3.10.11 ran isolated standard-library comparisons via `python -I -B -X utf8 -`. Retrieve the four receipt URLs as inert bytes with a 20-second timeout, a 64 MiB cap per PyPI file and a 16 MiB cap for the source ZIP. Check digests before use. The source ZIP hash records the observed download. Its comment matched the revision. The independent Git blob comparison binds file contents to the commit even if a regenerated ZIP changes compression.

Git 2.53.0.windows.1 first failed HTTPS in the restricted shell. An approved host retry succeeded in a fresh temporary bare repository with a 55-second fetch deadline. Use an empty scratch directory and these PowerShell commands.

```powershell
$tip = '60c20d15dd29e1ff94e3d75ced147a0ae73feaa3'
git init --bare -q history.git
git -C history.git -c credential.helper= fetch --no-tags --depth=22 https://github.com/cmpnd-ai/lm15-python.git $tip
git -C history.git fsck --strict --no-dangling $tip
git -C history.git log -14 --format="%H %T %P" $tip
git -C history.git diff --name-only "$tip^" $tip
git -C history.git ls-tree -r $tip lm15 LICENSE
```

Strict Git object checks passed. For each commit, compare the parent list and tree with the receipt and recompute the Git object ID from raw `git cat-file commit` bytes. Compare each listed blob with the corresponding source ZIP member using the Git blob header and SHA-1. Compare the raw member bytes against the DSPy wheel and source distribution, stripping only their package prefixes. Check for duplicate member names before comparing. For metadata, expand only the snapshot with a 4,000,000-byte read limit and compare it directly before parsing JSON with duplicate-key rejection.

These checks establish static correspondence for the two declared assets. They do not prove build reproducibility, completeness of the nested inventory, licensing sufficiency, pricing accuracy, runtime behavior, patch effectiveness or isolation. The contract and split references in the declaration were not separately qualified. No candidate code ran. Caching and recursion stay disabled. Task 3.4 remains open for the [other compatibility requirements](../compatibility-04/reconciliation.json).

Task 2.2 was also checked. The public [Ubuntu advisory](https://ubuntu.com/security/CVE-2026-6460) indexed with an update date of November 18 still lists Noble postgresql-16 as needing evaluation. A direct web fetch was unavailable. The indexed result supplies no new exact-version evidence for the [retained server](../resume-05/native-disposition-06/REPORT.md). Its status remains unresolved.

## Independent review and validation

Two native Codex reviewers independently confirmed the exact LiteLLM snapshot and license, and the lm15 parent chain, Git blobs, license and source-only editor file. The history reviewer correctly noted that a no-tags fetch cannot authenticate a tag. The separate API response binds the observed reference only. No gstack review skill was available.

The lead checked all 87 member lengths and hashes in each DSPy archive. Appending one byte in memory changed each digest, giving 174 mismatches across the two negative copies. All seven local report links resolved. Both input JSON records matched the base revision. SHA-256 over the stored comparison and tag response bytes was respectively `418a2e7aaedec5f9d3c76060080e27d4f784bb83ec2b1131035318cfbfd74e71` and `ef7583f4c68e2e48b0c50d32c25b4873e1531dc4f786fc885a1d8fdedd59caea`. Use Git blob bytes on CRLF hosts.

`openspec.cmd validate rg-p0-deps --strict` and `git diff --check` passed. `python -I -B scripts/sandbox.py` passed the planning self-test for 170 requirements, 42 tasks and eight negative controls. `openspec.cmd instructions apply --change rg-p0-deps --json` returned 4 of 17 complete. No application code or build target changed.
