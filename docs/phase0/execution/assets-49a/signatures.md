# Tokenizers 0.2.0 signature verification

RG-P0-ASSETS-49A, 20 December 2026, base 33d57e1. This extends [the earlier comparison](REPORT.md) for [task 2.5](../../../../openspec/changes/rg-p0-deps/tasks.md), CORE-009, CORE-011, CORE-012 and HUB-024.

The [registry tarball](https://registry.npmjs.org/@huggingface/tokenizers/-/tokenizers-0.2.0.tgz) matched the [Nexus lock](../../../../nexus/package-lock.json) and both signed subjects. It contained 87,011 bytes with SHA-256 `2800014c83b8186b2e4210c20672f1fb65a12cef85d7e95e0f2003e022611b4a`. Both [npm attestations](https://registry.npmjs.org/-/npm/v1/attestations/@huggingface%2ftokenizers@0.2.0) matched the decoded payload hashes in [receipt.json](receipt.json).

| Signed statement | Verified identity | Transparency log index |
|---|---|---:|
| npm publish v0.1 | [Registry key](https://registry.npmjs.org/-/npm/v1/keys) matched the Sigstore TUF target for npm and the bundle key ID | 2746346016 |
| SLSA provenance v1 | GitHub Actions issuer and the tokenizers.js publish workflow on refs/heads/main | 2746302200 |

Node 24.14.0 used npm's existing sigstore 4.1.0 and @sigstore/tuf 4.0.1. The verifier checked the certificate chain for the workflow, required at least one signed certificate timestamp for that certificate and required log inclusion for both bundles. Removing the log entries from either bundle failed verification. A different workflow URI also failed. The signed build input remains `4ddbf8ea098418e98f13c2ddcaa61dcee16d0580`, distinct from the release tag's commit.

Keep 2.5 open. These checks authenticate the statements. They leave independent bundle reproduction, model rights, advisory and distribution review outstanding. No package installation, candidate execution or repository upload occurred.

## Reproduce in PowerShell 7

Run at the checkout root using Python 3.12.10. The isolated verifier receives only the selected lock entry, public statements and receipt fields. It uses an empty temporary trust cache and the official Sigstore TUF mirror. Registry requests have a 12-second socket limit and size bounds. The child has a 40-second deadline. The pins below detect changed trust targets or registry evidence. Review rotation separately before replaying with changed metadata.

~~~powershell
@'
import json, os, subprocess, tempfile, urllib.request
from base64 import b64encode
from hashlib import sha256, sha512
from pathlib import Path

def get(path, limit):
    url = "https://registry.npmjs.org/" + path
    with urllib.request.urlopen(url, timeout=12) as response:
        assert response.url == url
        data = response.read(limit + 1)
    assert len(data) <= limit
    print(path, len(data), sha256(data).hexdigest(), flush=True)
    return data

lock = json.loads(Path("nexus/package-lock.json").read_bytes())
key = "node_modules/@huggingface/tokenizers"
pin = lock["packages"][key]
assert pin["version"] == "0.2.0"
receipt = json.loads(Path("docs/phase0/execution/assets-49a/receipt.json").read_bytes())["npm"]
program = r"""
const fs = require("node:fs"), assert = require("node:assert/strict")
const root = "C:/Program Files/nodejs/node_modules/npm/node_modules/"
const sigstore = require(root + "sigstore"), tuf = require(root + "@sigstore/tuf")
const digest = b => require("node:crypto").hash("sha256", b)
const {receipt, keys, attestations, hex} = JSON.parse(fs.readFileSync(0))
async function run(){
  console.log(process.version,require(root+"sigstore/package.json").version,require(root+"@sigstore/tuf/package.json").version)
  const lock=JSON.parse(fs.readFileSync("package-lock.json"))
  const pin=lock.packages["node_modules/@huggingface/tokenizers"]
  assert.equal(pin.integrity,"sha512-"+Buffer.from(hex,"hex").toString("base64"))
  const cachePath = process.cwd() + "/trust"
  const client=await tuf.initTUF({cachePath,timeout:6000,retry:{retries:0}})
  const npmKeys=await client.getTarget("registry.npmjs.org/keys.json")
  const trusted=await client.getTarget("trusted_root.json")
  console.log("trust",digest(npmKeys),digest(trusted))
  assert.equal(digest(npmKeys),"160677eb6e1c7083c89b166b20f8fe4e837fb71181506aff1991b80b89184f7d")
  assert.equal(digest(trusted),"6494e21ea73fa7ee769f85f57d5a3e6a08725eae1e38c755fc3517c9e6bc0b66")
  assert.deepEqual(attestations.map(a=>a.predicateType).sort(),Object.keys(receipt.payloadSha256).sort())
  assert.equal(attestations.length,2)
  for(const {bundle, predicateType: type} of attestations){
    const payload = Buffer.from(bundle.dsseEnvelope.payload,"base64")
    assert.equal(digest(payload),receipt.payloadSha256[type])
    const statement = JSON.parse(payload)
    assert.equal(statement.predicateType,type)
    assert.deepEqual(statement.subject,receipt.subjects[type])
    assert.deepEqual(statement.subject,[{name:"pkg:npm/%40huggingface/tokenizers@0.2.0",digest:{sha512:hex}}])
    const options = {tufCachePath:cachePath,tufForceCache:true,tlogThreshold:1,timeout:6000,retry:{retries:0}}
    if (type === "https://slsa.dev/provenance/v1"){
      options.certificateIdentityURI="https://github.com/huggingface/tokenizers.js/.github/workflows/publish.yml@refs/heads/main"
      options.certificateIssuer="https://token.actions.githubusercontent.com"
      options.ctLogThreshold=1
    } else {
      const id="SHA256:DhQ8wR5APBvFHLF/+Tc+AYvPOdTpcIDqOhxsBHRwC7U"
      const k=keys.find(k=>k.keyid===id)
      assert.equal(bundle.dsseEnvelope.signatures[0].keyid,id)
      assert.equal(k.expires,null)
      const trustedKey=JSON.parse(npmKeys).keys.find(k=>k.keyId===id).publicKey
      assert.equal(k.key,trustedKey.rawBytes)
      assert(!trustedKey.validFor.end)
      assert(Number(bundle.verificationMaterial.tlogEntries[0].integratedTime)*1000>=Date.parse(trustedKey.validFor.start))
      options.keySelector=()=>"-----BEGIN PUBLIC KEY-----\n"+k.key+"\n-----END PUBLIC KEY-----"
    }
    const verifier=await sigstore.createVerifier(options)
    await verifier.verify(bundle)
    console.log("verified", type, bundle.verificationMaterial.tlogEntries.map(e=>e.logIndex))
    const missing=structuredClone(bundle)
    missing.verificationMaterial.tlogEntries=[]
    await assert.rejects(async()=>verifier.verify(missing))
    if(options.certificateIssuer){
      const wrong=await sigstore.createVerifier({...options,certificateIdentityURI:"https://example.invalid/no-workflow"})
      await assert.rejects(async()=>wrong.verify(bundle))
    }
  }
}
run().catch(e=>{ console.error(e.message,e.cause?.message,e.code);process.exitCode=1 })
"""
tar = get("@huggingface/tokenizers/-/tokenizers-0.2.0.tgz", 2000000)
assert pin["integrity"] == "sha512-" + b64encode(sha512(tar).digest()).decode()
att = get("-/npm/v1/attestations/@huggingface%2ftokenizers@0.2.0",65536)
keys = get("-/npm/v1/keys",65536)
assert sha256(att).hexdigest() == "6bd278f66b7b6eb5a5261b1e45e2670fcc1e4d7c2eb7daa48f823a4f41ccc140"
assert sha256(keys).hexdigest() == "faf23d8753d5bb79df250f10391ac89b63ecf7743e48487a544a99c847f9c8df"
with tempfile.TemporaryDirectory(prefix="tokenizers-") as td:
    Path(td,"package-lock.json").write_text(json.dumps({"lockfileVersion":3,"packages":{key:pin}}))
    data = dict(receipt=receipt,hex=sha512(tar).hexdigest(),**json.loads(att),**json.loads(keys))
    env = {k:os.environ[k] for k in ["SystemRoot","TEMP","TMP"]}
    subprocess.run(["C:/Program Files/nodejs/node.exe","-e",program],cwd=td,env=env,
                   input=json.dumps(data).encode(),timeout=40,check=True)
'@ | python3.12.exe -I -B -
if ($LASTEXITCODE) { throw 'Tokenizer verification failed' }
openspec.cmd validate rg-p0-deps --strict
~~~
