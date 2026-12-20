# Embedding provenance for local evaluation

RG-P0-ASSETS-49A, 2026-12-20, base `40040a8`. Partial evidence for [rg-p0-deps 2.5](../../../../openspec/changes/rg-p0-deps/tasks.md), CORE-009, CORE-011, CORE-012 and HUB-024. The [receipt](receipt.json) extends the [local inventory](../assets-49/models.cdx.json) with source and attribution checks. The public downloads were inspected as data in memory. No install, build, inference or publication occurred.

## Which tokenizer source corresponds to the package?

The [npm tarball](https://registry.npmjs.org/@huggingface/tokenizers/-/tokenizers-0.2.0.tgz) matched the [lock](../../../../nexus/package-lock.json) and both subjects in the [npm registry statements](https://registry.npmjs.org/-/npm/v1/attestations/@huggingface%2ftokenizers@0.2.0). The receipt records SHA-256 over each decoded payload. This compares registry claims with bytes. Signature, certificate chain and transparency log verification remain outstanding.

The SLSA statement names [4ddbf8e](https://github.com/huggingface/tokenizers.js/commit/4ddbf8ea098418e98f13c2ddcaa61dcee16d0580) as the [workflow](https://github.com/huggingface/tokenizers.js/blob/4ddbf8ea098418e98f13c2ddcaa61dcee16d0580/.github/workflows/publish.yml) input. The workflow builds and tests before bumping the version. The [v0.2.0 tag](https://api.github.com/repos/huggingface/tokenizers.js/git/ref/tags/v0.2.0) points through an [annotated tag](https://api.github.com/repos/huggingface/tokenizers.js/git/tags/c64658585ee6b65da8788f434b8ac53e93a4e32c) to [e480fc0](https://api.github.com/repos/huggingface/tokenizers.js/commits/e480fc097a59cab66dbbe516ae8ad82d0e263c25). Its sole parent is the workflow input.

Both source archives had 132 regular files. Only `package.json` differed. Its parsed version changed from 0.1.3 to 0.2.0. The published manifest matches the tagged manifest after omitting `packageManager` (`pnpm@11.1.1`). The package and both archives contain identical [LICENSE](https://github.com/huggingface/tokenizers.js/blob/e480fc097a59cab66dbbe516ae8ad82d0e263c25/LICENSE) and README bytes. No separate NOTICE path appeared. The other 77 package paths contain bundles and declarations. This comparison leaves their build reproducibility open.

## What attribution did Minish Lab supply?

The [pinned model card](https://huggingface.co/minishlab/potion-base-8M/blob/bf8b056651a2c21b8d2565580b8569da283cab23/README.md) declares MIT and requests a citation to [Model2Vec](https://github.com/MinishLab/model2vec) by Stephan Tulkens and Thomas van Dongen (2024, [DOI](https://doi.org/10.5281/zenodo.17270888)). It identifies Tokenlearn, the `minishlab/tokenlearn-c4-en-bge-base-v1.5` dataset and distillation from `baai/bge-base-en-v1.5`. These are lineage references. The card credits the library authors without identifying a separate rights holder for each model file.

The [revision metadata](https://huggingface.co/api/models/minishlab/potion-base-8M/revision/bf8b056651a2c21b8d2565580b8569da283cab23?blobs=true) matched the Git blob IDs for the 5,203-byte card and both tokenizer data files. The cached 30,236,760-byte weight file matched the upstream LFS size and SHA-256. All three selected files matched the inventory. None of the ten listed paths supplies a standalone LICENSE or NOTICE. The citation and MIT metadata leave the exact redistribution text unresolved.

## Release boundary

[ADR 0012](../../../adr/0012-nexus-local-embeddings.md) covers local evaluation. The [private Nexus manifest](../../../../nexus/package.json) declares the tokenizer. The [loader](../../../../nexus/agents/potion.mjs) obtains the model separately. At this base, a tracked-path check found no packaged tokenizer, model weights or installed dependency tree under the names below. No installer manifest selecting either asset was identified.

Keep 2.5 and 5.1 open. The release owner must identify the actual payload and its manifest. For any selected tokenizer package, compare the included Apache-2.0 text with the receipt and review generated and bundled contents. For selected Potion data, obtain upstream confirmation of the applicable attribution and license text for the exact files, including any inherited material. Have an independent reviewer check those texts against the delivered notices. Record advisory dispositions separately. No redistribution or release decision follows from this receipt.

## Recheck

1. Download the linked npm tarball, check SHA-512 against the lock and decode each registry statement's `bundle.dsseEnvelope.payload` from base64. Hash the raw decoded bytes before parsing JSON. Compare `subject` and the SLSA `predicate.buildDefinition.resolvedDependencies` commit with the receipt.
2. Resolve the linked tag and parent. Compare regular members of the [workflow source](https://codeload.github.com/huggingface/tokenizers.js/tar.gz/4ddbf8ea098418e98f13c2ddcaa61dcee16d0580) and [tag source](https://codeload.github.com/huggingface/tokenizers.js/tar.gz/e480fc097a59cab66dbbe516ae8ad82d0e263c25) by path after dropping each archive's top directory. Compare the three shared package paths as described above.
3. Fetch the card and two JSON files as raw bytes at the recorded revision. Compare `git hash-object --no-filters` with each upstream `blobId` and SHA-256 with the receipt. Compare the retained weight file under `%LOCALAPPDATA%/Raggard/models/potion-base-8M/<revision>/` with `lfs.sha256` and `lfs.size`.
4. Run these offline checks in PowerShell from the checkout. They reconcile the receipt with the inventory, without refreshing upstream observations.

~~~powershell
git ls-tree -r --name-only 40040a8 | Select-String '(\.tgz$|\.safetensors$|tokenizers\.(mjs|cjs)|tokenizer(_config)?\.json$|/node_modules/)'
$env:PYTHONDONTWRITEBYTECODE='1'
$env:COVERAGE_FILE=Join-Path $env:TEMP rg49a.coverage
$test='evaluation/dependencies/test_assets49a.py'
uvx --offline coverage run --branch -m unittest evaluation.dependencies.test_assets49a
uvx --offline coverage report --include='*test_assets49a.py' -m --fail-under=100
uvx --offline ruff format --check $test
uvx --offline ruff check $test
uvx --offline --python 3.13 mypy==1.18.2 --cache-dir .mypy_cache --explicit-package-bases --check-untyped-defs $test
openspec.cmd validate rg-p0-deps --strict
python -I -B scripts/sandbox.py
~~~

The empty receipt failed both checks with missing npm subjects and all three missing model paths. The completed receipt passed both checks with 29 statements and two branches covered, zero misses. Separate in-memory substitutions of the SLSA subject digest and LFS digest each failed as expected. Ruff formatting and lint, mypy, strict change validation and the planning sandbox passed.
