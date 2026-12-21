# Yarn and gosu in the fourth layers

RG-P0-ASSETS-49D.3 and 49D.5, 20 December 2026. Partial [task 2.5](../../../../openspec/changes/rg-p0-deps/tasks.md) evidence for CORE-009, CORE-011, CORE-012 and HUB-024 after 7.1 and [7.6](../layers/REPORT.md). These two checks follow the inventory at `846cf5a`. Both signed releases matched the corresponding layer files. No image or candidate code ran. The reader compared archive members in memory without writing them to disk.

## 49D.3, Nexus

The [Yarn release](https://github.com/yarnpkg/yarn/releases/tag/v1.22.22) and [recipe](../distribution/registry/node.config.json) URLs supplied identical archive and signature bytes. SHA-256 of the archive was `88268464199d1611fcf73ce9c0a6c4d44c7d5363682720d8506f6508addf36a0`. All 11 regular files matched under `/opt/yarn-v1.22.22/` including LICENSE. The two links in `/usr/local/bin` pointed to the corresponding yarn and yarnpkg launchers.

The [packaging key](https://dl.yarnpkg.com/debian/pubkey.gpg) verified the 24 May 2024 signature from primary fingerprint `72ECF46A56B4AD39C907BBB71646B01B86E50310`. The recipe requests its expired subkey `6A010C5166006599AA17F08146C2130DFD2497F5`. GnuPG reported expired subkeys and a valid primary signature. The separate keys.openpgp.org response for the subkey failed with `NO_PUBKEY` in gpgv. Keep that lookup issue open. This check cannot reconstruct the builder's keyring.

The [tagged lock](https://github.com/yarnpkg/yarn/blob/v1.22.22/yarn.lock) selected v8-compile-cache 2.0.0. Its archive matched the SHA-512 integrity field and its JavaScript file matched the standalone copy. The 5,320,747-byte cli.js bundle has 1,039 outer numbered webpack entries and a nested set of 16. Three embedded package records identify Yarn 1.22.22, request-capture-har 1.2.2 and tough-cookie 2.3.4. The [source manifest](https://github.com/yarnpkg/yarn/blob/v1.22.22/package.json) declares 48 direct dependencies. Attributing every bundled entry to a package and version remains open.

## 49D.5, PostgreSQL

The 1,769,900 bytes at `/usr/local/bin/gosu` matched [gosu 1.19 for amd64](https://github.com/tianon/gosu/releases/tag/1.19), SHA-256 `52c8749d0142edd234e9d6bd5237dff2d81e71f43537e2f4f66f75dd4b243dd0`. GnuPG verified the 23 September 2025 signature with the fingerprint in the [recipe](../distribution/registry/pg.config.json) and [installation instructions](https://github.com/tianon/gosu/blob/1.19/INSTALL.md), `B42F6819007F00F88E364FD4036A9C25BF357DD4`.

Go build information reports go1.24.6, linux/amd64, CGO_ENABLED=0 and github.com/tianon/gosu v1.19.0. Both module rows, github.com/moby/sys/user v0.1.0 and golang.org/x/sys v0.1.0, matched the tagged [go.mod](https://github.com/tianon/gosu/blob/1.19/go.mod) and [go.sum](https://github.com/tianon/gosu/blob/1.19/go.sum). The revision field reads `1.19`. A source commit, reproducible build and standard library inventory remain unverified.

Keep 2.5 open for image provenance, full SBOM, source delivery, notices, license and advisory review. Detached signatures cover the release files only.

## Offline replay

[Fourteen input hashes and public URLs](tools.tsv) identify the files under the temporary directory below. Retrieval used anonymous `curl.exe -q -fsSL --proto '=https' --max-redirs 5 --connect-timeout 5 --max-time 15 --max-filesize 5000000 -o $name $url` with at most two redirects for the GitHub release files. No retry. The commands below use PowerShell 7, Git for Windows GnuPG 2.4.9 and Python 3.12.10. Relative keyring paths avoid a Git for Windows drive-letter parsing error. To inspect the Yarn key relationships, run `& $gpg --homedir . --no-options --batch --no-autostart --no-default-keyring --keyring ./yarn.gpg --with-colons --list-keys` inside the temporary key directory.

~~~powershell
$ErrorActionPreference='Stop'
$lab=Join-Path $env:LOCALAPPDATA 'Raggard\qualification\layers-49e'
$tmp=Join-Path $env:TEMP 'rg-49d35-73c9292'
$pins=Import-Csv docs/phase0/execution/image-inventory/tools.tsv -Delimiter ([char]9)
foreach ($pin in $pins) {
  $path=Join-Path $tmp $pin.name
  if ((Get-FileHash -LiteralPath $path).Hash -ne $pin.sha256){throw "Input changed: $($pin.name)"}
}
$homeDir=Join-Path $tmp ([guid]::NewGuid().ToString())
New-Item -Type Directory -Path $homeDir | Out-Null
$gpg="$env:ProgramFiles\Git\usr\bin\gpg.exe"
$gpgv="$env:ProgramFiles\Git\usr\bin\gpgv.exe"
Push-Location $homeDir
try {
foreach ($name in 'yarn','gosu'){
  $target=if ($name -eq 'yarn'){'yarn.tgz'}else{'gosu.bin'}
  $key="./$name.gpg"
  & $gpg --homedir . --no-options --batch --no-autostart --dearmor --output $key "$tmp\$name.key"
  if ($LASTEXITCODE){throw 'Key decode failed'}
  $status=& $gpgv --homedir . --keyring $key --status-fd 1 "$tmp\$target.asc" "$tmp\$target"
  $signer=if ($name -eq 'yarn'){'72ECF46A56B4AD39C907BBB71646B01B86E50310'}else{'B42F6819007F00F88E364FD4036A9C25BF357DD4'}
  if ($LASTEXITCODE -or !($status -match "VALIDSIG $signer .+ $signer$")){throw 'Signature mismatch'}
}
} finally {Pop-Location}
@'
from pathlib import Path
from hashlib import sha256,sha512
from base64 import b64encode
import json,re,tarfile,io,sys,gzip
lab,tmp=map(Path,sys.argv[1:])
root=Path('docs/phase0/execution/distribution/registry')
pins=json.loads(Path('evaluation/dependencies/distribution/compose.json').read_bytes())
def h(b): return sha256(b).hexdigest()
def read(path): return (tmp/path).read_bytes()
def files(raw,prefix):
    result={}
    with tarfile.open(fileobj=io.BytesIO(raw)) as t:
        for m in t:
            if m.name.startswith(prefix) and not m.isdir():
                assert m.name not in result and (m.isfile() or m.issym())
                result[m.name]=t.extractfile(m).read() if m.isfile() else m.linkname
    return result
for service,stem in [('nexus','node'),('postgres','pg')]:
    m=(root/(stem+'.json')).read_bytes()
    assert pins['services'][service]['image'].endswith('@sha256:'+h(m))
    desc=json.loads(m)
    cfg=(root/(stem+'.config.json')).read_bytes()
    assert desc['config']['digest']=='sha256:'+h(cfg)
    layer=(lab/(service+'-4.tgz')).read_bytes()
    assert len(layer)==desc['layers'][3]['size'] and 'sha256:'+h(layer)==desc['layers'][3]['digest']
    assert 'sha256:'+h(gzip.decompress(layer))==json.loads(cfg)['rootfs']['diff_ids'][3]
    print(service,h(layer))
    if service=='postgres':
        g=files(layer,'usr/local/bin/gosu')['usr/local/bin/gosu']
        assert g==read('gosu.bin')
        offset=g.index(b'\xff Go buildinf:')
        print(g[offset+32:offset+900].split(b'path\t')[1].split(b'\n')[:4])
        deps=re.findall(rb'^dep\t(.+)$',g[offset:offset+1000],re.M)
        assert len(deps)==2
        for dep in deps:
            assert b' '.join(dep.split(b'\t')[:2]) in read('gosu.mod')
            assert dep.replace(b'\t',b' ') in read('gosu.sum').splitlines()
        continue
    assert read('yarn.tgz')==read('node.tgz') and read('yarn.tgz.asc')==read('node.tgz.asc')
    y=files(read('yarn.tgz'),'')
    installed=files(layer,'opt/yarn-v1.22.22/')
    assert {'opt/'+k:v for k,v in y.items()}==installed and len(y)==11
    assert files(layer,'usr/local/bin/yarn')=={'usr/local/bin/'+s:'/opt/yarn-v1.22.22/bin/'+s for s in ['yarn','yarnpkg']}
    for k,v in y.items(): print(k,h(v))
    v=read('v8.tgz')
    assert b'sha512-'+b64encode(sha512(v).digest()) in read('yarn.lock')
    assert files(v,'package/v8-compile-cache.js')['package/v8-compile-cache.js']==y['yarn-v1.22.22/lib/v8-compile-cache.js']
    cli=y['yarn-v1.22.22/lib/cli.js']
    for marker,n in [(rb'\(function',1039),(rb'function',16)]:
        assert list(map(int,re.findall(rb'^/\* (\d+) \*/\n/\*\*\*/ '+marker,cli,re.M)))==list(range(n))
    for obj in re.findall(rb'^module\.exports = (\{[^\r\n]*?"version"[^\r\n]+\});?$',cli,re.M):
        p=json.loads(obj)
        if 'name' in p: print(p['name'],p['version'])
print('deps',len(json.loads(read('yarn.package'))['dependencies']))
'@ | python3.12.exe -I -B - "$lab" "$tmp"
if ($LASTEXITCODE){throw 'Layer mismatch'}
~~~
