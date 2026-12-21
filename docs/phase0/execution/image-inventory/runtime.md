# Schema checker isolation and removal from private staging

21 December 2026 · RG-P0-DEPS 2.5 · CORE-009, CORE-011, CORE-012, HUB-024 · lead after 2.1 and 7.6 · review only.

**Use the two-service variant for offline inspection.** The optional schema exporter only checks two files. Running it before delivery avoids shipping an entire additional interpreter and OS for this check. The historical three-service manifest remains available for independent comparison. Neither is an approved installer. Do not launch the held image.

## Reproduce the new staging check

From the checkout in PowerShell 7 with the reviewed CPython 3.12.10 development environment, use fresh private temporary directories. No service or database starts. The local exporter runs once per stage with environment overrides and site initialization disabled. Its inputs must match the reviewed receipt. The script fails before writing if a schema, application asset, configuration or locked wheel input changes. The output includes only a list of wheel candidates, no wheel payloads.

~~~powershell
$ErrorActionPreference="Stop"; $PSNativeCommandUseErrorActionPreference=$true
1..2 | ForEach-Object {
  $new = Join-Path $env:TEMP ("rg-private-"+[Guid]::NewGuid().ToString("N"))
  .venv/Scripts/python.exe -I -S -B evaluation/dependencies/distribution/bundle.py --build-only-contracts $new
  Get-FileHash "$new/compose.json","$new/inventory.json" | Select-Object -ExpandProperty Hash
  (Get-Content -Raw "$new/compose.json" | ConvertFrom-Json).services.PSObject.Properties.Name
}
~~~

[24dd39e](../../../../evaluation/dependencies/distribution/bundle.py) produced the same two services and 13 file hashes in two fresh Windows runs and on WSL Ubuntu 24.04. Expected and observed SHA-256:

- Compose `3995cf4902485c9ab8aa1a560b9833c869de7e6d21b26f0607a71862a4eccf98`
- Inventory `a01651ffeede3b282d8b20081b4edbc3599138c98944fa12f51ebc3f6db8f82c`
- LF PostgreSQL lock `834f00544320a226710f30707541f554c98ca1a69efe8b0ec6fc96752c9b578d`

Initially the CLI rejected the new option. Independent engineering review then caught a second read of the mutable lock outside the check. A changed wheel version reached output in the regression. The stager now reads the lock once before the child runs and uses the same verified content to produce the receipt. Review confirmed the fix. Both unchanged service definitions match the pinned originals, including local-only binding, read-only roots and resource limits. Remaining service images, the retrieval stack, model assets, dependencies and licenses require separate qualification.

### Local service health

Node 24.14.0 on Windows served the staged assets on an ephemeral loopback port. All eleven HTTP responses matched the inventory and cache policy. Four private paths returned 404. The server closed normally. Reproduce with the following command. No browser content or user journey changed.

~~~powershell
$ErrorActionPreference='Stop'
$PSNativeCommandUseErrorActionPreference=$true
$new = Join-Path $env:TEMP ("rg-private-"+[Guid]::NewGuid().ToString("N"))
.venv/Scripts/python.exe -I -S -B evaluation/dependencies/distribution/bundle.py --build-only-contracts $new
Push-Location -LiteralPath $new
try {
@'
import {createServer} from './nexus/server.mjs';
import {readFileSync} from 'node:fs';
import {createHash} from 'node:crypto';
import {once} from 'node:events';
import assert from 'node:assert/strict';
const server=createServer().listen(0,'127.0.0.1');
await once(server,'listening');
try {
  const url='http://127.0.0.1:'+server.address().port+'/';
  const {files}=JSON.parse(readFileSync('inventory.json','utf8'));
  let checked=0;
  for(const [file,digest] of Object.entries(files)){
    if(!file.startsWith('nexus/') || file==='nexus/server.mjs') continue;
    const res=await fetch(url+(file==='nexus/index.html'?'':file.slice(6)),{signal:AbortSignal.timeout(2000)});
    assert.equal(res.status,200);
    assert.equal(res.headers.get('cache-control'),'no-store');
    assert.equal(createHash('sha256').update(Buffer.from(await res.arrayBuffer())).digest('hex'),digest);
    checked++;
  }
  assert.equal(checked,11);
  for(const file of ['server.mjs','inventory.json','contracts/','compose.json']){
    const res=await fetch(url+file,{signal:AbortSignal.timeout(2000)});
    assert.equal(res.status,404);
  }
  console.log('11 verified assets, 4 private paths denied');
} finally {
  server.close();
  await once(server,'close');
  assert.equal(server.listening,false);
}
'@ | node --input-type=module
} finally { Pop-Location }
~~~

## Historical isolated schema experiment

[Probe at 6c341d1](../../../../evaluation/dependencies/layers/runtime_check.py). Input was the [pip-free candidate](without-pip.md), index SHA-256 `e4d12307d16166c50e56af5ef3a5c99e5994cc93a5c543c93b22478a82445d61`, manifest `08d113332a686507879142aad5974c450bc2cf783372cadf3bcf257ebe9e3caa`, staging receipt `ab66a117a891d371cbf920befd2c4ac219791105ea981dc07c3d00fcae5ebe3f`. Entry checks bind every blob descriptor, the Compose command and five staged checker files. This was an offline disposable filesystem test under the unprivileged WSL account. It used a private tmpfs and normalized ownership, directory modes and executable file permissions. It did not reproduce Docker overlay semantics, engine health checks, Compose networking, image startup or worker isolation.

The initial writable-root test stopped before executable use. A read-only bind remount fixed that. The child verified uid and gid 1000, zero effective, permitted and inheritable capabilities, no new privileges, seccomp filter mode, no core files, denied IPv4 socket creation, read-only errors at root and app and no pip, ensurepip or Requests import. The launcher checked a loopback-only namespace, 256 MiB memory, zero swap, one CPU equivalent and 64 tasks. The schema command exited 0 with no output. Deliberate query drift exited 1 with the expected error. The transient unit disappeared. Independent review found that direct invocation previously exited zero without testing. The fixed command now rejects an unconfined launch. The final contained replay covered 105 Python statements and 20 branches at 100%. Embedded child assertions ran directly outside coverage measurement.

**Hold after the experiment.** [Delivered packages](packages.tsv) include Debian libssl3 and openssl 3.0.16-1~deb12u1 below [DSA-6113-1's Bookworm fix](https://security-tracker.debian.org/tracker/CVE-2025-15467). The pip-only filter cannot remove those packages. No untrusted CMS processing was established. Run `dpkg --compare-versions '3.0.16-1~deb12u1' lt '3.0.18-1~deb12u2'` in Linux, expected and observed exit 0. Retain the result as historical evidence. Prefer the build-only variant. Require a freshly reviewed image, pins and isolation decision before further runtime use.

### Recorded reproduction procedure

Historical Windows preparation used fresh paths, the reviewed 49E cache and the original staging profile.

~~~powershell
$cache="$env:LOCALAPPDATA/Raggard/qualification/layers-49e"
$oci=Join-Path $env:TEMP ("rg-oci-"+[Guid]::NewGuid())
$stage=Join-Path $env:TEMP ("rg-runtime-"+[Guid]::NewGuid())
.venv/Scripts/python.exe -E -s -B evaluation/dependencies/layers/without_pip.py $cache $oci
if ($LASTEXITCODE) { throw 'Layout failed' }
.venv/Scripts/python.exe -E -s -B evaluation/dependencies/distribution/bundle.py $stage
if ($LASTEXITCODE) { throw 'Staging failed' }
~~~

Linux launcher from the checkout as the reviewed WSL identity, with absolute Linux paths for the layout, staging directory and offline coverage package directory as arguments 1 through 3. Preserve the account and interpreter checks. This is an experiment record, with the above hold in effect.

~~~bash
set -euo pipefail
export XDG_RUNTIME_DIR=/run/user/999
oci=${1:?path to reviewed layout}
stage=${2:?path to historical stage}
cov=${3:?path to the reviewed coverage 7.18.0 site-packages}
unit=rg-contracts-$$
systemd-run --unit="$unit" --user --wait --pipe --collect --quiet --working-directory="$PWD" -p MemoryMax=256M -p MemorySwapMax=0 -p TasksMax=64 -p CPUQuota=100% -p NoNewPrivileges=yes -p RestrictAddressFamilies=AF_UNIX -p RuntimeMaxSec=60 -p LimitCORE=0 -- /usr/bin/unshare -Urnmfp --mount-proc --kill-child --  /usr/bin/env -i PATH=/usr/bin:/bin LANG=C.UTF-8 /usr/bin/python3.12 -I -B -S -c '
import sys,runpy
sys.path.append(sys.argv.pop())
import coverage
assert coverage.__version__=="7.18.0"
sys.path.pop()
test="evaluation/dependencies/layers/runtime_check.py"
cov=coverage.Coverage(config_file=False,data_file=None,timid=True,branch=True,include=["*/runtime_check.py"])
cov.start()
runpy.run_path(test)
runpy.run_path(test,run_name="__main__")
cov.stop()
assert cov.report(show_missing=True)==100
' "$oci" "$stage" "$cov"
test ! -d "/sys/fs/cgroup/user.slice/user-999.slice/user@999.service/app.slice/$unit.service"
echo 'private unit reaped'
~~~
