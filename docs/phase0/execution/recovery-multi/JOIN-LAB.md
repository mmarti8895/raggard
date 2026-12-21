# Restore a joined read after a PostgreSQL crash and later withdrawal

Use only the [existing lab](../recovery/REPRODUCE.md) from the repository root on PowerShell 7. The wrapper verifies its parent and preserves its identity checks, bootstrap, graph, migration, rollback controls and shutdown checks. The test controller changes only this synthetic database. No restored owner or reviewer connection is permitted until the controller has reconciled newer revocation state.

~~~powershell
$ErrorActionPreference="Stop"
$parent=[IO.File]::ReadAllText((Resolve-Path "docs/phase0/execution/recovery/REPRODUCE.md")).Replace("`r`n","`n")
$pin=[Convert]::ToHexString([Security.Cryptography.SHA256]::HashData([Text.Encoding]::UTF8.GetBytes($parent)))
if($pin -ne 'fd4ed5b9560b5a8b9b4f3e4614a78430e21076052f5feb8b61bee753e3c2f54a'){throw 'Unexpected recovery setup'}
$fence='~'*3
$recipe=$parent.Split($fence+'powershell',2)[1].Split("`n"+$fence,2)[0]
$start=$recipe.IndexOf('        result["receipts"]=[]')
$end=$recipe.IndexOf("`n'@",$start)
if($start -lt 0 -or $end -lt $start){throw 'Unexpected parent boundaries'}
$scenario = @'
        from concurrent.futures import ThreadPoolExecutor
        from time import monotonic
        import shutil
        result["join_sql"]=hashlib.sha256(inputs["joins"].encode()).hexdigest()
        assert result["join_sql"]=="79ab29d722e62222214043e2c80fb8eb151c125dd093d4f81d0f2e4fbfc23623"
        db.execute(inputs["joins"])
        roles=(alpha,bravo)
        pins=dict(zip(roles,[r["sha256"] for r in records],strict=True))
        result.update(receipts=[],races=[],faults=[],visibility=[],reviewer_denied=[],source_inserts_denied=0)
        def denied(conn,statement):
            try:
                with conn.transaction(force_rollback=True):
                    conn.execute(statement)
            except psycopg.errors.InsufficientPrivilege:
                return
            raise AssertionError("Expected insufficient privilege")
        def visibility(owner,role,stage,allowed):
            own=[{"owner_name":role}]
            marker=owner.execute("SELECT owner_name FROM migrated").fetchall()
            assert marker==own
            hidden=("seal","checkpoint","pin","revision","source_version","target_version")
            for column in hidden:
                denied(owner,psycopg.sql.SQL("SELECT {} FROM migrated").format(psycopg.sql.Identifier(column)))
            source=owner.execute("""SELECT thread_id FROM checkpoints UNION ALL
                SELECT thread_id FROM checkpoint_blobs UNION ALL SELECT thread_id FROM checkpoint_writes""").fetchall()
            assert not source and PostgresSaver(owner).get_tuple(config(role)) is None
            denied(owner,"""INSERT INTO checkpoint_writes
                (thread_id,checkpoint_ns,checkpoint_id,task_id,idx,channel,type,blob,task_path)
                VALUES (current_user,'','test','owner-insert',0,'test','json',convert_to('{}','UTF8'),'')""")
            result["source_inserts_denied"]+=1
            rows=owner.execute("SELECT * FROM current_owner").fetchall()
            assert rows==(own if allowed else [])
            assert owner.execute("SELECT owner_name FROM saved").fetchall()==rows
            assert owner.execute("SELECT owner_name FROM access_state").fetchall()==rows
            result["visibility"].append([stage,role,len(marker),len(source),len(hidden),len(rows)])
        with login("rg_review") as reviewer:
            for name in ("migrated","current_owner","access_state","saved","read_slot","grant_history","join_balance"):
                denied(reviewer,psycopg.sql.SQL("SELECT owner_name FROM {}").format(psycopg.sql.Identifier(name)))
                result["reviewer_denied"].append(name)
            denied(reviewer,"SELECT apply_read('rg_alpha','first',1,'','left','reserve',5)")
            result["reviewer_denied"].append("apply_read")
            for name in ("track_grant","guard_join"):
                denied(reviewer,psycopg.sql.SQL("SELECT {}()").format(psycopg.sql.Identifier(name)))
                result["reviewer_denied"].append(name)
        def read(c,role,branch,op,amount=None,fence=1,pin=None):
            worker={1:"first",2:"recovery"}[fence]
            return scalar(c,"SELECT apply_read(%s,%s,%s,%s,%s,%s,%s)",
                role,worker,fence,pin or pins[role],branch,op,amount)
        def totals(c):
            return c.execute("SELECT spent,reserved,remaining FROM join_balance ORDER BY owner_name").fetchall()
        def publications(c):
            return scalar(c,"SELECT count(*) FROM publication")
        def compete(c,mode):
            rollback=mode in ("rollback","join_first")
            writer="""WITH changed AS (
                UPDATE checkpoint_writes SET task_path='writer-'||task_path WHERE thread_id=%s RETURNING 1
            ) SELECT (count(*)>0)::integer FROM changed"""
            with connect() as peer, ThreadPoolExecutor(max_workers=1) as pool:
                holder,waiter=c.info.backend_pid,peer.info.backend_pid
                with peer.transaction(force_rollback=rollback):
                    with c.transaction(force_rollback=rollback):
                        if mode=="cap":
                            first=read(c,alpha,"left","reserve",5)
                            future=pool.submit(read,peer,alpha,"right","reserve",68)
                        elif mode=="writer_first":
                            first=scalar(c,writer,alpha)
                            assert scalar(c,"SELECT thread_seal(%s)",alpha)!=snapshots[alpha][2]
                            future=pool.submit(read,peer,alpha,"right","settle",fence=2)
                        elif mode=="withdraw":
                            assert c.execute("UPDATE access_state SET active=false,revision=2 WHERE owner_name=%s",(alpha,)).rowcount==1
                            first=None
                            future=pool.submit(transfer,peer,alpha)
                        else:
                            first=read(c,alpha,"right","settle",fence=2)
                            assert publications(c)==1 and totals(c)[0]==(25,7,68)
                            if mode=="join_first":
                                result["source_locks"]=[r for r, in c.execute("""SELECT relation::regclass::text
                                    FROM pg_locks WHERE pid=pg_backend_pid() AND mode='ShareLock'
                                    AND locktype='relation' AND granted ORDER BY 1""")]
                                assert result["source_locks"]==["checkpoint_blobs","checkpoint_writes","checkpoints"]
                                future=pool.submit(scalar,peer,writer,alpha)
                            else:
                                future=pool.submit(read,peer,alpha,"right","settle",fence=2)
                        deadline=monotonic()+1.5
                        while not (blocked:=scalar(c,"SELECT pg_blocking_pids(%s)",waiter)):
                            assert monotonic()<deadline
                            assert not future.done(),(mode,"completed before release",future.result(timeout=5))
                        assert blocked==[holder] and not future.done()
                    second=future.result(timeout=5)
                    if mode=="rollback":
                        assert publications(peer)==1 and totals(peer)[0]==(25,7,68)
                    if mode=="join_first":
                        assert scalar(peer,"SELECT thread_seal(%s)",alpha)!=snapshots[alpha][2]
                result["races"].append([mode,first,second,publications(c),holder,waiter,blocked])
        for role in roles:
            with login(role) as owner:
                visibility(owner,role,"initial",True)
                assert owner.execute("SELECT row_security_active('read_slot') AND row_security_active('grant_history') AS ok").fetchone()["ok"]
                for table in ("read_slot","grant_history","join_balance"):
                    assert not owner.execute("SELECT has_table_privilege(%s,'SELECT') AS ok",(table,)).fetchone()["ok"]
                assert not owner.execute("SELECT has_function_privilege('apply_read(text,text,integer,text,text,text,integer)','EXECUTE') AS ok").fetchone()["ok"]
            assert scalar(db,"SELECT claim_job(%s,'first',1)",role) is None
            assert read(db,role,"left","reserve",5)==0
            result["receipts"].append(approve(role))
            assert scalar(db,"SELECT claim_job(%s,'first',1)",role)==1
        assert result["receipts"]==[1,2]
        for sql_text,expected in [
            ("SELECT reserve('rg_alpha','first',1,'other',5)","Single dispatch disabled"),
            ("SELECT publish_job('rg_alpha','first',1,1)","Incomplete or unauthorized join"),
            ("UPDATE access_state SET active=false","Grant revision must advance")]:
            try:
                with db.transaction():
                    db.execute(sql_text)
            except psycopg.errors.RaiseException as exc:
                assert exc.diag.message_primary==expected
                result["faults"].append(expected)
            else:
                raise AssertionError("Unexpected legacy operation")
        compete(db,"cap")
        assert result["races"][-1][:4]==["cap",1,0,0]
        assert read(db,bravo,"left","reserve",5)==1
        for role in roles:
            assert read(db,role,"left","reserve",5)==0
            assert read(db,role,"right","reserve",0)==0
            assert read(db,role,"other","reserve",1)==0
            assert read(db,role,"right","reserve",4)==1
            assert read(db,role,"right","settle")==0
        result["initial"]=totals(db)
        assert result["initial"]==[(21,16,63),(42,16,42)]
        assert read(db,bravo,"left","record",3,pin=digest)==0
        assert read(db,alpha,"left","invalid")==0
        with db.transaction(force_rollback=True):
            assert db.execute("UPDATE access_state SET revision=2 WHERE owner_name=%s",(alpha,)).rowcount==1
            assert read(db,alpha,"left","record",3)==0
            assert scalar(db,"SELECT count(used) FROM read_slot")==0
        assert read(db,alpha,"left","record",6)==0
        assert read(db,alpha,"left","record",3)==1
        assert read(db,alpha,"left","record",3)==0
        assert read(db,alpha,"left","record",2)==0
        assert read(db,alpha,"left","settle")==1
        assert read(db,alpha,"left","settle")==0 and publications(db)==0
        assert read(db,alpha,"right","record",1)==1
    lost=connect()
    lost.execute("BEGIN")
    assert read(lost,bravo,"right","record",1)==1
    assert read(lost,alpha,"right","settle")==1
    assert totals(lost)[0]==(25,7,68) and publications(lost)==1
lost.close()
log=run.root/"redo.log"
with server("fast",log),connect() as db:
    assert "redo starts at" in log.read_text()
    result["rollback"]=totals(db)
    assert result["rollback"]==[(24,11,65),(42,16,42)] and publications(db)==0
    assert scalar(db,"SELECT count(used) FROM read_slot")==2
    with db.transaction(force_rollback=True):
        assert read(db,bravo,"right","record",1)==1
    assert [approve(r) for r in roles]==result["receipts"]
    db.execute("UPDATE fixture_clock SET tick=7")
    assert read(db,alpha,"right","settle")==0
    for role in roles:
        assert scalar(db,"SELECT claim_job(%s,'recovery',7)",role)==2
    assert read(db,alpha,"right","settle")==0
    assert read(db,alpha,"left","settle",fence=2)==0
    assert read(db,bravo,"left","record",3,fence=2)==0
    assert read(db,bravo,"right","settle",fence=2)==0
    with db.transaction(force_rollback=True):
        db.execute("UPDATE fixture_clock SET tick=13")
        assert scalar(db,"SELECT claim_job('rg_bravo','retry',13)")==3
    assert db.execute("UPDATE job SET state='cancelled' WHERE owner_name=%s",(bravo,)).rowcount==1
    assert transfer(db,bravo)=="blocked"
    with db.transaction(force_rollback=True):
        db.execute("UPDATE fixture_clock SET tick=13")
        assert scalar(db,"SELECT claim_job('rg_bravo','retry',13)") is None
    result["denials"]=[]
    for edit in ("UPDATE access_state SET active=false,revision=2","UPDATE access_state SET revision=2",
                 "UPDATE fixture_clock SET tick=20","UPDATE job SET state='cancelled'",
                 "UPDATE checkpoint_writes SET task_path='changed'","UPDATE read_slot SET evidence='{}' WHERE branch='right' AND used IS NOT NULL"):
        with db.transaction(force_rollback=True):
            assert db.execute(edit).rowcount>0
            assert read(db,alpha,"right","settle",fence=2)==0
            assert totals(db)==result["rollback"] and publications(db)==0
            result["denials"].append(edit)
    try:
        with db.transaction(force_rollback=True):
            db.execute("""CREATE FUNCTION pg_temp.refuse() RETURNS trigger LANGUAGE plpgsql AS $$
                BEGIN RETURN NULL; END $$;
                CREATE TRIGGER refuse_insert BEFORE INSERT ON publication
                FOR EACH ROW EXECUTE FUNCTION pg_temp.refuse()""")
            read(db,alpha,"right","settle",fence=2)
    except psycopg.errors.RaiseException as exc:
        assert exc.diag.message_primary=="Publication failed"
        result["faults"].append(exc.diag.message_primary)
    else:
        raise AssertionError("Missing publication accepted")
    assert totals(db)==result["rollback"] and publications(db)==0
    compete(db,"writer_first")
    assert result["races"][-1][:4]==["writer_first",1,0,0]
    assert totals(db)==result["rollback"]
    assert db.execute("""UPDATE checkpoint_writes SET task_path=substring(task_path FROM 8)
        WHERE thread_id=%s AND starts_with(task_path,'writer-')""",(alpha,)).rowcount>0
    assert scalar(db,"SELECT thread_seal(%s)",alpha)==snapshots[alpha][2]
    compete(db,"join_first")
    assert result["races"][-1][:4]==["join_first",1,1,0]
    assert scalar(db,"SELECT thread_seal(%s)",alpha)==snapshots[alpha][2]
    assert totals(db)==result["rollback"]
    compete(db,"rollback")
    assert result["races"][-1][:4]==["rollback",1,1,0]
    assert totals(db)==result["rollback"]
    compete(db,"commit")
    assert result["races"][-1][:4]==["commit",1,0,1]
    assert read(db,alpha,"right","settle",fence=2)==0
    def snapshot(c):
        for role in roles:
            tag,payload,seal=snapshots[role]
            assert scalar(c,"SELECT thread_seal(%s)",role)==seal
            assert c.execute("SELECT checkpoint,seal FROM migrated WHERE owner_name=%s",(role,)).fetchone()==(tag,seal)
            assert bytes(scalar(c,"SELECT payload FROM saved WHERE owner_name=%s",role))==payload
        return dict(final=totals(c),
            slots=c.execute("SELECT owner_name,branch,units,original_fence,used,settled_fence FROM read_slot ORDER BY owner_name,branch").fetchall(),
            jobs=c.execute("SELECT owner_name,state,fence FROM job ORDER BY owner_name").fetchall(),
            journal=c.execute("SELECT * FROM journal ORDER BY owner_name,event").fetchall(),
            publication=c.execute("SELECT owner_name,digest,fence FROM publication").fetchall(),
            evidence=[v for v, in c.execute("SELECT evidence FROM read_slot WHERE used IS NOT NULL ORDER BY branch")],
            versions=c.execute("SELECT source_version,target_version FROM migrated ORDER BY owner_name").fetchall(),
            sources=[v for v, in c.execute("SELECT digest FROM saved ORDER BY owner_name")])
    committed=snapshot(db)
    assert committed["final"]==[(25,7,68),(42,16,42)]
    assert committed["publication"]==[(alpha,digest,2)]
    assert committed["evidence"]==[records[0]["record"]["state"]["evidence"]]*2
    assert committed["jobs"]==[(alpha,"complete",2),(bravo,"cancelled",2)]
    assert transfer(db,alpha)=="replay"
def inventory(root):
    assert root.is_dir() and root.stat().st_dev==Path("/tmp").stat().st_dev
    assert not (root/"postmaster.pid").exists()
    files={}
    for p in root.rglob("*"):
        assert not p.is_symlink()
        if p.is_file():
            with p.open("rb") as f:
                files[str(p.relative_to(root))]=(p.stat().st_size,hashlib.file_digest(f,"sha256").digest())
    return files
def clone(source,target):
    assert target.parent==run.root and not target.exists()
    shutil.copytree(source,target,symlinks=True)
    copied=inventory(target)
    assert copied==manifest
    return sum(size for size,_ in copied.values())
backup=run.root/"cold"
manifest=inventory(run.data)
result["backup_bytes"]=clone(run.data,backup)
def policy(c):
    return c.execute("SELECT owner_name,revision,active,expected_digest,reviewer,expires FROM access_state ORDER BY owner_name").fetchall()
with server("fast",run.root/"withdraw.log"),connect() as db:
    compete(db,"withdraw")
    assert result["races"][-1][:4]==["withdraw",None,"blocked",1]
    current=policy(db)
    assert current==[(alpha,2,False,digest,"rg_review",20),(bravo,1,True,pins[bravo],"rg_review",20)]
    assert approve(alpha) is None
    with login(alpha) as owner:
        assert not owner.execute("SELECT * FROM saved").fetchall()
        visibility(owner,alpha,"withdrawn",False)
assert not (run.root/"post_backup").exists()
run.data.rename(run.root/"post_backup")
result["restored_bytes"]=clone(backup,run.data)
hba=run.data/"pg_hba.conf"
original=hba.read_bytes()
hba.write_text("local all raggard_eval trust\nlocal all all reject\n")
with server("fast",run.root/"quarantine.log"),connect() as db:
    result["quarantined"]=[]
    for role in (*roles,"rg_review"):
        try:
            login(role).close()
        except psycopg.OperationalError as exc:
            assert "pg_hba.conf rejects connection" in str(exc)
            result["quarantined"].append(role)
        else:
            raise AssertionError("Unexpected access before reconciliation")
    assert snapshot(db)==committed
    with db.transaction():
        assert policy(db)==[(alpha,1,True,digest,"rg_review",20),current[1]]
        assert db.execute("UPDATE access_state SET revision=%s,active=%s WHERE owner_name=%s",
            (current[0][1],current[0][2],alpha)).rowcount==1
        assert policy(db)==current
hba.write_bytes(original)
with server("fast",run.root/"reopen.log"),connect() as db:
    assert policy(db)==current and snapshot(db)==committed
    assert transfer(db,alpha)=="blocked" and transfer(db,bravo)=="blocked"
    assert approve(alpha) is None
    assert read(db,alpha,"right","settle",fence=2)==0
    result.update(snapshot(db))
    result["history"]=db.execute("SELECT owner_name,revision,active FROM grant_history ORDER BY seq").fetchall()
    assert result["history"]==[(alpha,1,True),(bravo,1,True),(alpha,2,False)]
    result["restored_reads"]=[]
    for role in roles:
        with login(role) as owner:
            visibility(owner,role,"restored" if role==alpha else "cancelled",role==bravo)
            rows=owner.execute("SELECT owner_name,digest FROM saved").fetchall()
            assert rows==([] if role==alpha else [{"owner_name":bravo,"digest":pins[bravo]}])
            result["restored_reads"].append([r["owner_name"] for r in rows])
    db.execute("UPDATE fixture_clock SET tick=20")
    with login(bravo) as owner:
        visibility(owner,bravo,"expired",False)
    db.execute("UPDATE fixture_clock SET tick=7")
    assert approve(bravo)==result["receipts"][1]
    revision,pin=db.execute("""UPDATE access_state SET revision=2 WHERE owner_name=%s
        RETURNING revision,expected_digest""",(bravo,)).fetchone()
    assert pin==pins[bravo]
    with login("rg_review") as reviewer,login(bravo) as owner:
        visibility(owner,bravo,"superseded",False)
        approval=reviewer.execute("SELECT review(%s,'case',%s,%s,'approve') AS id",
            (bravo,pin,revision)).fetchone()["id"]
        rows=owner.execute("SELECT owner_name FROM saved").fetchall()
    assert approval is None and not rows
    recorded=read(db,bravo,"right","record",1,fence=2)
    settled=read(db,bravo,"right","settle",fence=2)
    assert recorded==settled==0 and snapshot(db)==committed
    grants=db.execute("SELECT revision,active FROM grant_history WHERE owner_name=%s ORDER BY seq",(bravo,)).fetchall()
    result["revision_change"]=dict(owner=bravo,digest=pin,revision=revision,approval=approval,
        owner_rows=len(rows),recorded=recorded,settled=settled,grants=grants)
'@
$recipe=$recipe.Substring(0,$start)+$scenario.Replace("`r`n","`n")+$recipe.Substring($end)
$guard='        assert result["recovery_sql"]=="bf5b0a7f313bd27946f2d1fe2897398fa768868b4beeb15f7ae0f389b2ce3c16"'
$recipe=$recipe.Replace('        db.execute(script)', $guard+"`n        db.execute(script)")
$recipe=$recipe.Replace('added=added,recovery=', 'added=added,joins=lf(entry.parent.parent/`"recovery/joins.sql`").decode(),recovery=')
& ([scriptblock]::Create($recipe))
~~~
