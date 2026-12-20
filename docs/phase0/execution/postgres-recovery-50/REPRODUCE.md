# Test a restart inside a temporary cluster

From PowerShell 7 at the repository root, use the [reviewed WSL environment and package checks](../postgres-portability-45/REPRODUCE.md). The SHA-256 binds the prior launcher through its three preflights. It does not start the prior matrix. The new test owns only a brand new cluster in its private memory filesystem. It checks the owned postmaster identity before every stop. The immediate stop deliberately interrupts the disposable database with a transaction in progress. Never use a persistent or external server. Keep the original inputs read-only outside the mount namespace.

~~~powershell
$archive = wsl.exe -d Ubuntu-24.04 -u raggard --exec wslpath -a "$env:LOCALAPPDATA\Raggard\qualification\native-33\rg-archive33"
$prior = [IO.File]::ReadAllText((Resolve-Path "docs/phase0/execution/postgres-portability-45/REPRODUCE.md")).Replace("`r`n","`n")
$pin = [Convert]::ToHexString([Security.Cryptography.SHA256]::HashData([Text.Encoding]::UTF8.GetBytes($prior)))
if ($pin -ne 'fb5fd6ce559abcefa26c04e2b8e4164f56a0f1a1ed6a9efdbd105c0087908040') {throw 'Unexpected isolation procedure'}
$start = $prior.IndexOf("from pathlib import Path`nimport hashlib")
$end = $prior.IndexOf("run=tmp/'raggard-resume-02/pgdg16-namespace-portability45'",$start)
$probe = $prior.Substring($start,$end-$start) + @'
previous=checked(native.parents[1]/'postgres-portability-45/observations.json','2ed38d77a3558e75947ccac4517c2472249eca83479e843992644896de47d81e')
sql=lf(entry.with_name('recovery.sql'))
assert hashlib.sha256(sql).hexdigest()=='c9bcac3241937d7242fa99be17773a84b65d77f0efc99d76f40b489f6f2e9db7'
child=identity+r'''
import hashlib,json,resource,runpy,subprocess,sys
from pathlib import Path
from datetime import datetime,timezone
from contextlib import contextmanager
for which,bound in [(resource.RLIMIT_FSIZE,268435456),(resource.RLIMIT_CPU,60),
                    (resource.RLIMIT_AS,1073741824),(resource.RLIMIT_NOFILE,256),
                    (resource.RLIMIT_NPROC,64),(resource.RLIMIT_CORE,0)]:
    resource.setrlimit(which,(bound,bound))
inputs=json.load(sys.stdin)
sql=inputs["sql"]
records=inputs["records"]
q=runpy.run_path("evaluation/dependencies/postgres_controls/namespace.py")
run=q["RunPaths"].from_path(Path("/tmp/raggard-resume-02/pgdg16-namespace-recovery50"))
verified,pg=q["verify_namespace"](run)
handle,guard,client=q["activate"](verified)
import psycopg
run.root.mkdir(mode=0o700)
run.socket.mkdir(mode=0o700)
native=verified.native.inputs.native_root
binary=native/"usr/lib/postgresql/16/bin"
env=pg.native_environment(verified.native)
def control(argv):
    subprocess.run(argv,env=env,timeout=15,check=True,stdin=subprocess.DEVNULL,
                   stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
control([binary/"initdb","-D",run.data,"-L",native/"usr/share/postgresql/16",
    "--no-locale","--encoding=UTF8","--auth-local=trust","--auth-host=reject",
    "--username=raggard_eval","--data-checksums","--no-clean"])
options=(f"-c listen_addresses='' -c unix_socket_directories={run.socket} -c unix_socket_permissions=0700 "
         "-c shared_buffers=32MB -c max_connections=8 -c jit=off -c work_mem=4MB -c max_parallel_workers=0 "
         "-c statement_timeout=5000 -c lock_timeout=2000 -c idle_in_transaction_session_timeout=5000 "
         f"-c timezone=UTC -p {run.port}")
ctl=[binary/"pg_ctl","-D",run.data]
result=dict(client=client,namespace=verified.namespace_proof,
    started=datetime.now(timezone.utc).isoformat(),sql_sha256=hashlib.sha256(sql.encode()).hexdigest(),
    pids=[],stop_modes=[],cleanup=[],owner_rows=[],import_counts=[],malformed_rejections=0)
@contextmanager
def server(mode,log):
    control(ctl+["-l",log,"-o",options,"-w","-t","10","start"])
    binding=q["inspect_postmaster"](run,native)
    pid=binding["pid"]
    result["pids"].append(pid)
    try:
        result["server"]=q["server_identity"](verified,binding)
        yield
    finally:
        q["inspect_postmaster"](run,native,binding)
        control(ctl+["-m",mode,"-w","-t","10","stop"])
        assert os.waitpid(pid,0)==(pid,0)
        assert not (run.data/"postmaster.pid").exists()
        assert not (run.socket/f".s.PGSQL.{run.port}").exists()
        assert not Path("/proc",str(pid)).exists()
        assert not q["owned_processes"](run,binary/"postgres")
        guard.check()
        result["stop_modes"].append(mode)
        result["cleanup"].append(True)
def connect(role=run.role):
    return psycopg.connect(host=str(run.socket),port=run.port,user=role,dbname=run.database,
                            connect_timeout=3,autocommit=True,password=q["SYNTHETIC_PASSWORD"])
alpha,bravo="rg_alpha","rg_bravo"
digest=records[0]["sha256"]
def decide(conn,subject=alpha,actor="reviewer",pin=digest,rev=1,choice="approve",tick=1):
    return conn.execute("SELECT decide(%s,%s,%s,%s,%s,%s)",(subject,actor,pin,rev,choice,tick)).fetchone()[0]
counts="SELECT (SELECT count(*) FROM decision),(SELECT count(*) FROM job)"
with server("immediate",run.root/"initial.log"):
    with connect() as c:
        c.execute(sql)
        result["durability"]=c.execute("SELECT current_setting('fsync'),current_setting('synchronous_commit'),current_setting('full_page_writes')").fetchone()
        assert result["durability"]==("on","on","on")
        for role,item in zip((alpha,bravo),records,strict=True):
            data=json.dumps(item["record"],sort_keys=True,separators=(",",":")).encode()
            assert hashlib.sha256(data).hexdigest()==item["sha256"]
            c.execute("INSERT INTO access_state VALUES (%s,%s,true,'reviewer',1,20)",(role,item["sha256"]))
            put="INSERT INTO saved(owner_name,scope,checkpoint,payload) VALUES (%s,%s,'010',%s) ON CONFLICT DO NOTHING"
            for _ in range(2):
                result["import_counts"].append(c.execute(put,(role,"handoff",data)).rowcount)
            try:
                c.execute(put,(role,"other",data))
            except psycopg.errors.CheckViolation:
                result["malformed_rejections"]+=1
            assert bytes(c.execute("SELECT payload FROM saved WHERE owner_name=%s",(role,)).fetchone()[0])==data
    lost=connect()
    lost.execute("BEGIN")
    assert decide(lost)==1 and lost.execute(counts).fetchone()==(1,1)
    lost_pid=lost.info.backend_pid
    lost.close()
    with connect() as c:
        assert c.info.backend_pid!=lost_pid
        result["rollback"]=c.execute(counts).fetchone()
        result["invalid_decisions"]=[decide(c,actor=alpha),decide(c,pin="stale"),decide(c,rev=2),decide(c,tick=20)]
        with c.transaction(force_rollback=True):
            assert decide(c,choice="deny")==1
            result["denied"]=c.execute(counts).fetchone()
        assert decide(c)==1
        assert decide(c,choice="deny")==0
        assert decide(c,subject=bravo,pin=records[1]["sha256"])==1
        assert c.execute("SELECT claim_job('rg_alpha','first',2)").fetchone()==(1,)
        assert c.execute("SELECT claim_job('rg_bravo','first',2)").fetchone()==(1,)
        blocked=c.execute("SELECT claim_job('rg_alpha','second',6)").fetchone()[0] or 0
        c.execute("UPDATE access_state SET active=false WHERE owner_name='rg_alpha'")
    incomplete=connect()
    incomplete.execute("BEGIN")
    incomplete.execute("UPDATE job SET state='complete'")
incomplete.close()
log=run.root/"restart.log"
with server("fast",log):
    result["redo"]="redo starts at" in log.read_text()
    with connect(alpha) as r:
        result["revoked_rows"]=r.execute("SELECT count(*) FROM saved").fetchone()[0]
    with connect() as c:
        assert c.execute("SELECT count(*) FROM job WHERE state='running'").fetchone()==(2,)
        assert c.execute("SELECT claim_job('rg_alpha','second',7)").fetchone()==(None,)
        c.execute("UPDATE access_state SET active=true WHERE owner_name='rg_alpha'")
        assert decide(c)==1
        result["replayed_decision"]=c.execute("SELECT (SELECT count(*) FROM decision WHERE owner_name='rg_alpha'),(SELECT count(*) FROM job WHERE owner_name='rg_alpha')").fetchone()
        def claim(tick):
            return c.execute("SELECT claim_job('rg_alpha','second',%s)",(tick,)).fetchone()[0] or 0
        result["claims"]=[c.execute("SELECT fence FROM job WHERE owner_name='rg_alpha'").fetchone()[0],blocked,claim(8)]
        def publish(role,worker,fence,tick):
            return c.execute("SELECT publish_job(%s,%s,%s,%s)",(role,worker,fence,tick)).fetchone()[0]
        outcomes={}
        outcomes["stale"]=publish(alpha,"second",1,8)
        outcomes["wrong_worker"]=publish(alpha,"first",2,8)
        with c.transaction(force_rollback=True):
            c.execute("UPDATE access_state SET active=false WHERE owner_name='rg_alpha'")
            outcomes["revoked"]=publish(alpha,"second",2,8)
        with c.transaction(force_rollback=True):
            c.execute("UPDATE access_state SET expires=8 WHERE owner_name='rg_alpha'")
            outcomes["expired"]=publish(alpha,"second",2,8)
        with c.transaction(force_rollback=True):
            outcomes["lease_expired"]=publish(alpha,"second",2,13)
        with c.transaction(force_rollback=True):
            c.execute("UPDATE access_state SET revision=2 WHERE owner_name='rg_alpha'")
            outcomes["changed_revision"]=publish(alpha,"second",2,8)
        outcomes["accepted"]=publish(alpha,"second",2,8)
        outcomes["replay"]=publish(alpha,"second",2,8)
        c.execute("UPDATE job SET state='cancelled' WHERE owner_name='rg_bravo'")
        outcomes["cancelled"]=publish(bravo,"first",1,3)
        result["publication"]=outcomes
        result["outcomes"]=c.execute("SELECT owner_name,fence FROM publication").fetchall()
        result["states"]=c.execute("SELECT owner_name,state FROM job ORDER BY owner_name").fetchall()
    result["recovered"]=[]
    for role in (alpha,bravo):
        with connect(role) as r:
            assert r.execute("SELECT row_security_active('saved'),has_table_privilege('saved','UPDATE')").fetchone()==(True,False)
            rows=r.execute("SELECT owner_name,payload,digest FROM saved").fetchall()
            result["owner_rows"].append(len(rows))
            [(owner,payload,pin)]=rows
            assert owner==role and hashlib.sha256(payload).hexdigest()==pin
            record=json.loads(bytes(payload))
            budget=record["state"]["budget"]
            result["recovered"].append(dict(record=record,sha256=pin,bytes=len(payload),
                remaining=budget["limit"]-budget["spent"]-budget["reserved"]))
print(json.dumps(result))
'''
out=subprocess.run(cmd+['-c',child],cwd=lab,capture_output=True,timeout=90,
    input=json.dumps(dict(records=previous['records'],sql=sql.decode())).encode())
assert out.returncode==0,out.stderr[-500:]
receipt=json.loads(out.stdout)
receipt['preflights']=['driver-pre','ns-pre','index-pre']
receipt['child_sha256']=hashlib.sha256(child.encode()).hexdigest()
print(json.dumps(receipt,sort_keys=True))
'@
$probe | wsl.exe -d Ubuntu-24.04 -u raggard --exec /usr/bin/timeout 60 /usr/bin/python3.12 -I -B -S - check check "$archive"
if($LASTEXITCODE){throw 'Initial identity check failed'}
$result = $probe | wsl.exe -d Ubuntu-24.04 -u raggard --exec /usr/bin/timeout 240 /usr/bin/python3.12 -I -B -S -c "import os,sys; os.execv('/usr/bin/unshare',['unshare','--map-root-user','--mount','--net','--fork','--kill-child','/usr/bin/python3.12','-I','-B','-S','-',os.readlink('/proc/self/ns/mnt'),os.readlink('/proc/self/ns/net'),sys.argv[1]])" "$archive"
$status=$LASTEXITCODE
$probe | wsl.exe -d Ubuntu-24.04 -u raggard --exec /usr/bin/timeout 60 /usr/bin/python3.12 -I -B -S - check check "$archive"
if($LASTEXITCODE -or $status){$result | Select-Object -First 4; throw 'Check failed'}
$result
~~~
