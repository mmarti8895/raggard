# Authenticated handoff rehearsal

Run from PowerShell 7 with the [Recovery-50 prerequisites](../postgres-recovery-50/REPRODUCE.md). The launcher checks both prior profiles and SQL digests. It substitutes this case for the earlier workload. Use only the disposable isolated profile and synthetic exports. The additional reviewer exists only in the temporary database. No listening TCP socket or external provider is needed.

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
import secrets
for unused in ("owner_rows","import_counts","malformed_rejections"):
    del result[unused]
extra=inputs["handoff"]
result["handoff_sha256"]=hashlib.sha256(extra.encode()).hexdigest()
(run.data/"pg_hba.conf").write_text(
    "local all rg_review scram-sha-256\nlocal all raggard_eval trust\nlocal all all reject\n")
def snapshot(c):
    return c.execute("""SELECT state,used,(SELECT count(*) FROM publication),
        (SELECT count(*) FROM journal WHERE event='publication'),remaining
        FROM job JOIN dispatch USING(owner_name) JOIN balances USING(owner_name)
        WHERE owner_name='rg_alpha'""").fetchone()
def review(c,choice="approve",key="first",pin=digest):
    return c.execute("SELECT review('rg_alpha',%s,%s,1,%s)",(key,pin,choice)).fetchone()[0]
def publish(c,attempt="resume"):
    return c.execute("SELECT finish('rg_alpha','worker',1,%s,3)",(attempt,)).fetchone()[0]
with server("fast",run.root/"handoff.log"):
    secret=secrets.token_hex(32)
    with connect() as c:
        c.execute(sql)
        c.execute(extra)
        result["review_rule"]=c.execute("""SELECT type,user_name,auth_method
            FROM pg_hba_file_rules WHERE line_number=1 AND error IS NULL""").fetchone()
        c.execute("SET password_encryption='scram-sha-256'")
        c.execute(psycopg.sql.SQL("ALTER ROLE rg_review PASSWORD {}").format(psycopg.sql.Literal(secret)))
        for role,item in zip((alpha,bravo),records,strict=True):
            data=json.dumps(item["record"],sort_keys=True,separators=(",",":")).encode()
            assert hashlib.sha256(data).hexdigest()==item["sha256"]
            c.execute("INSERT INTO access_state VALUES (%s,%s,true,'rg_review',1,20)",(role,item["sha256"]))
            c.execute("INSERT INTO saved(owner_name,scope,checkpoint,payload) VALUES (%s,'handoff','010',%s)",(role,data))
    def login():
        return psycopg.connect(host=str(run.socket),port=run.port,user="rg_review",
            dbname=run.database,connect_timeout=3,autocommit=True,password=secret,require_auth="scram-sha-256")
    with login() as r:
        result["login"]=r.execute("""SELECT session_user,current_user,current_setting('is_superuser')::boolean,
            has_table_privilege('decision','INSERT'),has_table_privilege('saved','SELECT')""").fetchone()
        result["decisions"]=[review(r)]
    with connect() as c, login() as r:
        result["decisions"] += [review(r), review(r,choice="deny"),review(r,key="other"),review(r,pin="stale")]
        c.execute("UPDATE access_state SET reviewer='other' WHERE owner_name='rg_alpha'")
        result["decisions"].append(review(r))
        assert c.execute("SELECT claim_job('rg_alpha','worker',2)").fetchone()==(None,)
        c.execute("UPDATE access_state SET reviewer='rg_review',active=false WHERE owner_name='rg_alpha'")
        result["decisions"].append(review(r))
        c.execute("UPDATE access_state SET active=true WHERE owner_name='rg_alpha'")
        result["decisions"].append(review(r))
        result["decision_counts"]=c.execute("""SELECT (SELECT count(*) FROM decision),
          (SELECT count(*) FROM job),(SELECT count(*) FROM review_receipt),(SELECT count(*) FROM journal)""").fetchone()
        c.execute("UPDATE fixture_clock SET tick=2")
        assert c.execute("SELECT claim_job('rg_alpha','worker',2)").fetchone()==(1,)
        result["reservations"]=[c.execute("SELECT reserve('rg_alpha','worker',1,'resume',%s)",(units,)).fetchone()[0]
                                for units in (73,5,5)]
        c.execute("UPDATE fixture_clock SET tick=3")
        with c.transaction(force_rollback=True):
            c.execute("UPDATE access_state SET active=false WHERE owner_name='rg_alpha'")
            result["withdrawn"]=publish(c)
        try:
            publish(c,"unmatched")
        except psycopg.errors.RaiseException as err:
            assert err.diag.message_primary=="Unmatched synthetic usage"
            result["after_mismatch"]=snapshot(c)
        try:
            with c.transaction():
                c.execute("ALTER TABLE journal ADD CONSTRAINT reject_completion CHECK (event <> 'publication')")
                publish(c)
        except psycopg.errors.CheckViolation as err:
            result["failure_constraint"]=err.diag.constraint_name
        result["after_failure"]=snapshot(c)
        result["completions"]=[publish(c)]
    with connect() as c:
        result["completions"].append(publish(c))
        result["outcome"]=snapshot(c)
        result["accounts"]=c.execute("SELECT * FROM balances ORDER BY owner_name").fetchall()
        result["published"]=c.execute("SELECT * FROM publication ORDER BY owner_name").fetchall()
        result["audit"]=c.execute("SELECT event,count(*) FROM journal GROUP BY event ORDER BY event").fetchall()
'@
$header = @'
extra=lf(entry.with_name('handoff.sql'))
assert hashlib.sha256(extra).hexdigest()=='09d6e5bf467f26d0eab07c58d4cde18d408094c318dfe88065ef4b72d16088ee'
'@
$tail=$base.Substring($c,$d-$c).Replace('sql=sql.decode()', 'sql=sql.decode(),handoff=extra.decode()')
$probe = $prior.Substring($start,$end-$start) + $header + "`n" + $base.Substring($a,$b-$a) + $body.Replace("`r`n","`n") + "`n" + $tail
$probe | wsl.exe -d Ubuntu-24.04 -u raggard --exec /usr/bin/timeout 60 /usr/bin/python3.12 -I -B -S - check check "$archive"
if($LASTEXITCODE){throw 'Initial identity check failed'}
$result = $probe | wsl.exe -d Ubuntu-24.04 -u raggard --exec /usr/bin/timeout 240 /usr/bin/python3.12 -I -B -S -c "import os,sys; os.execv('/usr/bin/unshare',['unshare','--map-root-user','--mount','--net','--fork','--kill-child','/usr/bin/python3.12','-I','-B','-S','-',os.readlink('/proc/self/ns/mnt'),os.readlink('/proc/self/ns/net'),sys.argv[1]])" "$archive"
$status=$LASTEXITCODE
$probe | wsl.exe -d Ubuntu-24.04 -u raggard --exec /usr/bin/timeout 60 /usr/bin/python3.12 -I -B -S - check check "$archive"
if($LASTEXITCODE -or $status){$result | Select-Object -First 4; throw 'Check failed'}
$result
~~~
