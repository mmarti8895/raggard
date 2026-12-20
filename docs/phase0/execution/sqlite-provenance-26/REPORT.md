# sqlite-vec 0.1.9 • Generator licensing and release provenance

**Keep the installable wheel on hold.** On 2026-12-18, RG-P0-DEPS-SQLITE-PROVENANCE-26 advanced OpenSpec 2.3 after 1.1, 2.1 and the [native notice review](../sqlite-installable-25/REPORT.md). It supports CORE-009, CORE-011, CORE-012 and HUB-024. The lead owns this directory and tracking links. The scope is to verify a public licensing statement and test whether signed release evidence identifies the exact wheel, generator and native bytes. No package installation, upstream code execution, external contact, license election or publication occurred.

## What the owner clarified

In [sqlite-dist issue 18](https://github.com/asg017/sqlite-dist/issues/18#issuecomment-5971278159), the repository owner confirmed MIT and Apache 2.0 dual licensing on October 3, 2026 in response to a question about packaging sqlite-dist. This supplies project licensing evidence missing from the [earlier review](../sqlite-provenance-05/REPORT.md). The statement postdates the March release. It does not expressly identify the historical revision, license choice for generated output or third-party material.

At generator revision [1eed44c](https://github.com/asg017/sqlite-dist/tree/1eed44c38fadf03dd16d9c6e30ec3fafb149a5fc), the [Python docs](https://github.com/asg017/sqlite-dist/blob/1eed44c38fadf03dd16d9c6e30ec3fafb149a5fc/docs/targets/pip.md) describe publishing generated wheels to PyPI. The [Python target](https://github.com/asg017/sqlite-dist/blob/1eed44c38fadf03dd16d9c6e30ec3fafb149a5fc/src/targets/pip.rs#L35) hardcodes its license field. The [npm target](https://github.com/asg017/sqlite-dist/blob/1eed44c38fadf03dd16d9c6e30ec3fafb149a5fc/src/targets/npm.rs#L160) copies package configuration. The npm metadata therefore corroborates the tagged sqlite-vec declaration. Neither field independently resolves the rights to the 501-byte template output.

The unprefixed generator tag has a [successful release run](https://github.com/asg017/sqlite-dist/actions/runs/23371539250). The [release](https://github.com/asg017/sqlite-dist/releases/tag/0.0.1-alpha.22) still reports asset 378378038 with creation and update timestamps of March 21 at 04:02:52 UTC and SHA-256 `94ebfee5cab7ee22ed993e1e92e3b13124da6c713093c3479d33ff864957f654`. Those dates precede wheel publication. The release remains mutable. Neither the timestamps nor the candidate template match prove which executable the build downloaded.

## What the signed release proves

The [retained Sigstore bundle](npm-provenance.json) authenticates the SLSA statement for **sqlite-vec-linux-x64@0.1.9**. The signed subject SHA-512 matches the 61,837-byte [npm archive](https://registry.npmjs.org/sqlite-vec-linux-x64/-/sqlite-vec-linux-x64-0.1.9.tgz). Its workflow certificate identifies the sqlite-vec release workflow at tag v0.1.9. The statement identifies commit `e9f598abfa0c06b328d8fe5da9c3760cce74be10` and [run 23786847732, attempt 1](https://github.com/asg017/sqlite-vec/actions/runs/23786847732/attempts/1).

The npm and [Python](../sqlite-notice-04/selected-wheel.json) archives separately match the sizes and SHA-256 values in the [release manifest](../../dependency-results/sqlite-vec-license/sqlite-dist-manifest.json). Direct comparison of package/vec0.so and sqlite_vec/vec0.so matched all 159,816 bytes, SHA-256 `5923730861b86c707cca5602b5f91092f9e52a46706dbc6e269fd4bb9c4498e8`. This binds the wheel's native bytes to a signed sibling package. The signature does **not** cover the Python wheel, wrapper, release manifest, compiler inputs or generator executable.

GitHub reported successful Linux x86_64 and distribution jobs 69312079252 and 69312224112. Both step arrays were empty and the run artifacts endpoint listed zero artifacts. The [vendor script](https://github.com/asg017/sqlite-vec/blob/e9f598abfa0c06b328d8fe5da9c3760cce74be10/scripts/vendor.sh) names SQLite amalgamation 3.45.3 without a checksum. Its Git blob matches `0706aa5eed3dd7f3a8feaa14a264702f40981bc2`. Historical header bytes remain unknown. The [source receipt](sources.json) records response hashes and bounded 404 results. A 404 supplies no clearance or proof of absence.

## Verification

- Used bounded HTTPS reads of the receipt URLs and checked hashes over raw bytes. For the generator ZIP, compared all 34 Rust, Markdown, TOML, YML and NOTES files to the Git blob IDs in the [frozen tree](../sqlite-provenance-05/research/generator_tree.response). Reviewed license, copyright, permission and generated-output matches. The workflow's own license header and sample configurations provide no separate output terms.
- Used Python 3.10 standard-library tarfile and zipfile member reads without extracting or executing the packages. An independent Codex dependency evaluator confirmed the owner statement, npm metadata and subject digests, native digest, job status and vendor binding. The reviewer recommended retaining the hold. The lead separately verified the signature.
- On Windows with Node 24.14.0 and npm 11.9.0's bundled sigstore 4.1.0, ran the following verification in temporary storage with the saved bundle and the npm archive named npm.tgz. The positive check passed. Separate negative runs rejected a different certificate identity, a different issuer and a changed signed subject.

```powershell
@'
const fs = require('node:fs')
const assert = require('node:assert/strict')
const crypto = require('node:crypto')
const sigstore = require('C:/Program Files/nodejs/node_modules/npm/node_modules/sigstore')
const bundle = JSON.parse(fs.readFileSync('npm-provenance.json'))
const options = {
  certificateIssuer: 'https://token.actions.githubusercontent.com',
  certificateIdentityURI: 'https://github.com/asg017/sqlite-vec/.github/workflows/release.yaml@refs/tags/v0.1.9',
  tufCachePath: process.cwd() + '/tuf', timeout: 10000, retry: {retries: 1}
}
sigstore.verify(bundle, options).then(() => {
  const p = JSON.parse(Buffer.from(bundle.dsseEnvelope.payload, 'base64'))
  const sha512 = crypto.createHash('sha512').update(fs.readFileSync('npm.tgz')).digest('hex')
  assert.equal(p.predicateType, 'https://slsa.dev/provenance/v1')
  assert.deepEqual(p.subject, [{name: 'pkg:npm/sqlite-vec-linux-x64@0.1.9', digest: {sha512}}])
  assert.equal(p.predicate.buildDefinition.resolvedDependencies[0].digest.gitCommit,
    'e9f598abfa0c06b328d8fe5da9c3760cce74be10')
  console.log(p.predicate.runDetails.metadata.invocationId)
}).catch(error => { console.error(error.message); process.exitCode = 1 })
'@ | node
```

## Remaining decision

Task 2.3 remains open. Retain the [four proposed notice files](../sqlite-installable-25/SHA256SUMS), native inventory work, independent review of final terms, owner decision and actual installer delivery checks. The following question is a draft only.

> Does the MIT or Apache 2.0 choice apply to the Python initializer template in sqlite-dist 0.0.1-alpha.22 and its generated output in sqlite-vec 0.1.9? Which copyright notices should an installer include? Is a build record available for run 23786847732 that identifies the sqlite-dist archive and SQLite headers by digest?
