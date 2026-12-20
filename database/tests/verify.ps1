$ErrorActionPreference = 'Stop'
$archive = wsl.exe -d Ubuntu-24.04 -u raggard --exec wslpath -a "$env:LOCALAPPDATA\Raggard\qualification\native-33\rg-archive33"
if ($LASTEXITCODE) { throw 'Archive path unavailable' }
$prior = [IO.File]::ReadAllText((Resolve-Path "docs/phase0/execution/postgres-portability-45/REPRODUCE.md")).Replace("`r`n","`n")
$pin = [Convert]::ToHexString([Security.Cryptography.SHA256]::HashData([Text.Encoding]::UTF8.GetBytes($prior)))
if ($pin -ne 'fb5fd6ce559abcefa26c04e2b8e4164f56a0f1a1ed6a9efdbd105c0087908040') {throw 'Unexpected isolation procedure'}
$start = $prior.IndexOf("from pathlib import Path`nimport hashlib")
$end = $prior.IndexOf("run=tmp/'raggard-resume-02/pgdg16-namespace-portability45'",$start)
$probe = $prior.Substring($start,$end-$start) + @'
sql = {p.name: lf(p).decode() for p in Path('database').glob('*.sql')}
child = identity + lf(Path('database/tests/projection.py')).decode()
out = subprocess.run(cmd+['-c',child], cwd=lab, capture_output=True, timeout=90,
                     input=json.dumps(sql).encode())
assert out.returncode == 0, out.stderr[-1200:]
receipt = json.loads(out.stdout)
receipt['preflights'] = ['driver-pre','ns-pre','index-pre']
receipt['sql_sha256'] = {k: hashlib.sha256(v.encode()).hexdigest() for k,v in sql.items()}
receipt['child_sha256'] = hashlib.sha256(child.encode()).hexdigest()
print(json.dumps(receipt,sort_keys=True))
'@
$probe | wsl.exe -d Ubuntu-24.04 -u raggard --exec /usr/bin/timeout 60 /usr/bin/python3.12 -I -B -S - check check "$archive"
if($LASTEXITCODE){throw 'Initial identity check failed'}
$result = $probe | wsl.exe -d Ubuntu-24.04 -u raggard --exec /usr/bin/timeout 240 /usr/bin/python3.12 -I -B -S -c "import os,sys; os.execv('/usr/bin/unshare',['unshare','--map-root-user','--mount','--net','--fork','--kill-child','/usr/bin/python3.12','-I','-B','-S','-',os.readlink('/proc/self/ns/mnt'),os.readlink('/proc/self/ns/net'),sys.argv[1]])" "$archive"
$status=$LASTEXITCODE
$probe | wsl.exe -d Ubuntu-24.04 -u raggard --exec /usr/bin/timeout 60 /usr/bin/python3.12 -I -B -S - check check "$archive"
if($LASTEXITCODE -or $status){$result | Select-Object -First 4; throw 'Check failed'}
$result
