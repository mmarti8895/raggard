# Concurrent handoff in an isolated PostgreSQL cluster

Run from PowerShell 7 at the repository root with the same approved inputs as [Recovery-50](../postgres-recovery-50/REPRODUCE.md). The normalized launchers are pinned. This replaces the sequential recovery scenario with the following interleavings and retains the identity checks, process limits, temporary filesystem, private network namespace and cleanup procedure. Use only the synthetic exports.

~~~powershell
$archive = wsl.exe -d Ubuntu-24.04 -u raggard --exec wslpath -a "$env:LOCALAPPDATA\Raggard\qualification\native-33\rg-archive33"
$prior = [IO.File]::ReadAllText((Resolve-Path "docs/phase0/execution/postgres-portability-45/REPRODUCE.md")).Replace("`r`n","`n")
$pin = [Convert]::ToHexString([Security.Cryptography.SHA256]::HashData([Text.Encoding]::UTF8.GetBytes($prior)))
if ($pin -ne 'fb5fd6ce559abcefa26c04e2b8e4164f56a0f1a1ed6a9efdbd105c0087908040') {throw 'Unexpected isolation procedure'}
$start = $prior.IndexOf("from pathlib import Path`nimport hashlib")
$end = $prior.IndexOf("run=tmp/'raggard-resume-02/pgdg16-namespace-portability45'",$start)
$base = [IO.File]::ReadAllText((Resolve-Path "docs/phase0/execution/postgres-recovery-50/REPRODUCE.md")).Replace("`r`n","`n")
$hash = [Convert]::ToHexString([Security.Cryptography.SHA256]::HashData([Text.Encoding]::UTF8.GetBytes($base)))
if ($hash -ne '84318cb476a12f68e42bba1696f4b612a0cfd2833c2e1cb8b892be52932baa1b') {throw 'Unexpected recovery procedure'}
$a=$base.IndexOf("previous=checked(")
$b=$base.IndexOf('with server("immediate"',$a)
$c=$base.IndexOf('print(json.dumps(result))',$b)
$d=$base.IndexOf("`n'@",$c)
$body = @'
from concurrent.futures import ThreadPoolExecutor
from time import monotonic
for unused in ("owner_rows","import_counts","malformed_rejections"):
    del result[unused]
result["blocked"]=[]
with server("fast",run.root/"contention.log"), connect() as left, connect() as right, ThreadPoolExecutor(max_workers=1) as pool:
    left.execute(sql)
    result["isolation"]=left.execute("SHOW transaction_isolation").fetchone()[0]
    assert right.execute("SHOW transaction_isolation").fetchone()==("read committed",)
    for role,item in zip((alpha,bravo),records,strict=True):
        data=json.dumps(item["record"],sort_keys=True,separators=(",",":")).encode()
        assert hashlib.sha256(data).hexdigest()==item["sha256"]
        left.execute("INSERT INTO access_state VALUES (%s,%s,true,'reviewer',1,20)",(role,item["sha256"]))
        left.execute("INSERT INTO saved(owner_name,scope,checkpoint,payload) VALUES (%s,'handoff','010',%s)",(role,data))
    peer=right.info.backend_pid
    def race(name,first,second):
        with left.transaction():
            value=first(left)
            waiting=pool.submit(second,right)
            deadline=monotonic()+1.5
            while not left.execute("SELECT pg_backend_pid()=ANY(pg_blocking_pids(%s))",(peer,)).fetchone()[0]:
                assert monotonic()<deadline and not waiting.done(), name
            result["blocked"].append(name)
        result[name]=[value,waiting.result(timeout=5)]
    def approval(c,owner=alpha,choice="approve"):
        with c.transaction():
            c.execute("SELECT 1 FROM access_state WHERE owner_name=%s FOR UPDATE",(owner,))
            return decide(c,subject=owner,pin=records[int(owner==bravo)]["sha256"],choice=choice)
    def single(statement):
        return lambda c: c.execute(statement).fetchone()[0]
    race("identical",approval,approval)
    race("conflict",lambda c: approval(c,bravo),lambda c: approval(c,bravo,"deny"))
    result["counts"]=left.execute(counts).fetchone()
    race("claims",single("SELECT claim_job('rg_alpha','first',2)"),
                  single("SELECT claim_job('rg_alpha','second',2)"))
    race("replacement",single("SELECT claim_job('rg_alpha','second',7)"),
                       single("SELECT publish_job('rg_alpha','first',1,6)"))
    finish=single("SELECT publish_job('rg_alpha','second',2,8)")
    race("withdrawal",single("UPDATE access_state SET active=false WHERE owner_name='rg_alpha' RETURNING 1"),finish)
    left.execute("UPDATE access_state SET active=true WHERE owner_name='rg_alpha'")
    assert left.execute("SELECT claim_job('rg_bravo','first',2)").fetchone()==(1,)
    race("cancellation",single("UPDATE job SET state='cancelled' WHERE owner_name='rg_bravo' RETURNING 1"),
                        single("SELECT publish_job('rg_bravo','first',1,3)"))
    race("completion",finish,finish)
    result["published"]=left.execute("SELECT owner_name,fence,digest FROM publication ORDER BY owner_name").fetchall()
    result["jobs"]=left.execute("SELECT owner_name,state,fence FROM job ORDER BY owner_name").fetchall()
'@
$probe = $prior.Substring($start,$end-$start) + $base.Substring($a,$b-$a) + $body.Replace("`r`n","`n") + "`n" + $base.Substring($c,$d-$c)
$probe | wsl.exe -d Ubuntu-24.04 -u raggard --exec /usr/bin/timeout 60 /usr/bin/python3.12 -I -B -S - check check "$archive"
if($LASTEXITCODE){throw 'Initial identity check failed'}
$result = $probe | wsl.exe -d Ubuntu-24.04 -u raggard --exec /usr/bin/timeout 240 /usr/bin/python3.12 -I -B -S -c "import os,sys; os.execv('/usr/bin/unshare',['unshare','--map-root-user','--mount','--net','--fork','--kill-child','/usr/bin/python3.12','-I','-B','-S','-',os.readlink('/proc/self/ns/mnt'),os.readlink('/proc/self/ns/net'),sys.argv[1]])" "$archive"
$status=$LASTEXITCODE
$probe | wsl.exe -d Ubuntu-24.04 -u raggard --exec /usr/bin/timeout 60 /usr/bin/python3.12 -I -B -S - check check "$archive"
if($LASTEXITCODE -or $status){$result | Select-Object -First 4; throw 'Check failed'}
$result
~~~
