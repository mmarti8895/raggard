# Exercise crash recovery with a pinned synthetic interrupt

Run PowerShell 7 from the root with the [Cutover-56 prerequisites](../postgres-cutover-56/REPRODUCE.md). The prior pinned recipe supplies only startup, two pending reviews, integrity checks and cleanup. Execute only in the approved isolated profile.

~~~powershell
$source=[IO.File]::ReadAllText((Resolve-Path "docs/phase0/execution/postgres-cutover-56/REPRODUCE.md")).Replace("`r`n","`n")
$pin=[Convert]::ToHexString([Security.Cryptography.SHA256]::HashData([Text.Encoding]::UTF8.GetBytes($source)))
if($pin -ne '8e09a7e8775e8a2c01254a1b83a9eb0087d5c88cffa5d8218b35db12e7b7b6f9'){throw 'Unexpected graph setup'}
$recipe=$source.Split('~~~powershell')[1].Split('~~~')[0]
$begin=$recipe.IndexOf('with server("fast",run.root/"switch.log")')
$end=$recipe.IndexOf("`n'@",$begin)
$cases = @'
for unused in ("exports","foreign_reads","visibility"):
    del result[unused]
def scalar(db,sql,*args):
    return db.execute(sql,args).fetchone()[0]
def balance(db,role):
    return db.execute("SELECT spent,reserved,remaining FROM balances WHERE owner_name=%s",(role,)).fetchone()
def observe(db,role,item):
    with db.transaction():
        db.execute("LOCK TABLE checkpoints,checkpoint_blobs,checkpoint_writes IN SHARE MODE")
        with login(role) as owner:
            snap=pending(owner,role)
            tag=snap.config["configurable"]["checkpoint_id"]
            payload=json.dumps(snap.values["document"],sort_keys=True,separators=(",",":")).encode()
            assert hashlib.sha256(payload).hexdigest()==item["sha256"] and snap.values["available"]==item["remaining"]
            latest=PostgresSaver(owner).get_tuple(config(role))
            assert len(latest.pending_writes)==1 and latest.pending_writes[0][1]=="__interrupt__"
            assert tuple(latest.pending_writes[0][2])==tuple(snap.tasks[0].interrupts)
        seal=scalar(db,"SELECT thread_seal(%s)", role)
        return tag,payload,seal
def transfer(db,role,target="lightweight/1"):
    tag,payload,seal=snapshots[role]
    return scalar(db,"SELECT cutover(%s,%s,%s,%s,%s)",role,tag,payload,seal,target)
def approve(role):
    with login("rg_review") as reviewer:
        pin=hashlib.sha256(snapshots[role][1]).hexdigest()
        return reviewer.execute("SELECT review(%s,'case',%s,1,'approve') AS id",(role,pin)).fetchone()["id"]
with server("immediate",run.root/"switch.log"):
    with connect() as db:
        result["durability"]=db.execute("SELECT current_setting('fsync'),current_setting('synchronous_commit'),current_setting('full_page_writes')").fetchone()
        assert result["durability"]==("on","on","on")
        script=inputs["recovery"]
        result["recovery_sql"]=hashlib.sha256(script.encode()).hexdigest()
        db.execute(script)
        snapshots={}
        for role,item in zip((alpha,bravo),records,strict=True):
            db.execute("INSERT INTO access_state VALUES (%s,%s,true,'rg_review',1,20)",(role,item["sha256"]))
            snapshots[role]=observe(db,role,item)
        assert transfer(db,alpha,"lightweight/2")=="blocked"
        with db.transaction(force_rollback=True):
            db.execute("UPDATE access_state SET active=false WHERE owner_name=%s",(alpha,))
            assert transfer(db,alpha)=="blocked"
        result["changes"]=[]
        for table,edit in (("checkpoint_writes","task_path='changed'"),("checkpoints","metadata='{}'::jsonb"),("checkpoint_blobs","blob='changed'")):
            with db.transaction(force_rollback=True):
                rows=db.execute(f"UPDATE {table} SET {edit} WHERE thread_id=%s",(alpha,)).rowcount
                assert rows>0 and transfer(db,alpha)=="blocked" and scalar(db,"SELECT count(*) FROM saved")==0
                result["changes"].append(table)
        abandoned=connect()
        abandoned.execute("BEGIN")
        assert transfer(abandoned,alpha)=="moved"
        abandoned.close()
        with db.transaction():
            db.execute("LOCK TABLE checkpoints IN SHARE ROW EXCLUSIVE MODE")
            result["abandoned"]=db.execute("SELECT (SELECT count(*) FROM saved),(SELECT count(*) FROM migrated)").fetchone()
            assert result["abandoned"]==(0,0)
        assert transfer(db,alpha)=="moved"
        assert transfer(db,alpha)=="replay"
        with db.transaction(force_rollback=True):
            db.execute("UPDATE checkpoint_writes SET task_path='changed' WHERE thread_id=%s",(alpha,))
            seal=scalar(db,"SELECT thread_seal(%s)", alpha)
            tag,payload,_=snapshots[alpha]
            assert scalar(db,"SELECT cutover(%s,%s,%s,%s,'lightweight/1')",alpha,tag,payload,seal)=="blocked"
        assert transfer(db,bravo)=="moved"
        result["receipts"]=[]
        for role in (alpha,bravo):
            with login(role) as owner:
                assert PostgresSaver(owner).get_tuple(config(role)) is None
                assert owner.execute("SELECT owner_name FROM saved").fetchall()==[{"owner_name":role}]
            receipt=approve(role)
            assert receipt is not None
            result["receipts"].append(receipt)
            assert scalar(db,"SELECT claim_job(%s,'first',1)",role)==1
            assert scalar(db,"SELECT reserve(%s,'first',1,'read',5)",role)==1
            assert scalar(db,"SELECT reserve(%s,'first',1,'again',5)",role)==0
        assert scalar(db,"SELECT record_read('rg_alpha','first',1,'unreserved')")==0
        assert scalar(db,"SELECT record_read('rg_alpha','first',1,'read')")==1
        assert scalar(db,"SELECT recover_read('rg_alpha')")==0
        assert scalar(db,"SELECT record_read('rg_alpha','first',1,'read')")==0
    lost=connect()
    lost.execute("BEGIN")
    assert scalar(lost,"SELECT record_read('rg_bravo','first',1,'read')")==1
    assert scalar(lost,"SELECT finish('rg_alpha','first',1,'read',3)")==1
    assert balance(lost,alpha)==(24,7,69)
lost.close()
log=run.root/"redo.log"
with server("fast",log),connect() as db:
    assert "redo starts at" in log.read_text()
    result["rollback"]=[balance(db,role) for role in (alpha,bravo)]
    assert result["rollback"]==[(21,12,67),(42,12,46)]
    assert scalar(db,"SELECT count(*) FROM publication")==0
    assert scalar(db,"SELECT count(*) FROM outcomes")==1
    db.execute("UPDATE fixture_clock SET tick=7")
    assert scalar(db,"SELECT finish('rg_alpha','first',1,'read',3)")==0
    result["denials"]=[]
    for update in ("UPDATE access_state SET active=false","UPDATE access_state SET revision=2","UPDATE fixture_clock SET tick=20"):
        db.execute(update)
        assert transfer(db,alpha)=="blocked"
        assert scalar(db,"SELECT recover_read('rg_alpha')")==0
        with login(alpha) as owner:
            assert not owner.execute("SELECT * FROM saved").fetchall()
        result["denials"].append(update.split()[-1])
        db.execute("UPDATE access_state SET active=true,revision=1")
        db.execute("UPDATE fixture_clock SET tick=7")
    with db.transaction(force_rollback=True):
        db.execute("UPDATE job SET state='cancelled'")
        assert scalar(db,"SELECT recover_read('rg_alpha')")==0
        assert transfer(db,alpha)=="blocked"
        assert balance(db,alpha)==(21,12,67)
    assert [approve(role) for role in (alpha,bravo)]==result["receipts"]
    assert scalar(db,"SELECT recover_read('rg_bravo')")==0
    with db.transaction(force_rollback=True):
        db.execute("UPDATE dispatch SET dispatch_id='unrelated' WHERE owner_name='rg_alpha'")
        try:
            with db.transaction():
                scalar(db,"SELECT recover_read('rg_alpha')")
        except psycopg.errors.RaiseException as exc:
            assert exc.diag.message_primary=="Cannot reconcile recovered dispatch"
        else:
            raise AssertionError("Unmatched receipt")
        assert scalar(db,"SELECT fence FROM job WHERE owner_name='rg_alpha'")==1
    assert scalar(db,"SELECT recover_read('rg_alpha')")==1
    assert scalar(db,"SELECT recover_read('rg_alpha')")==0
    result["final"]=[balance(db,role) for role in (alpha,bravo)]
    assert result["final"]==[(24,7,69),(42,12,46)]
    result["jobs"]=db.execute("SELECT owner_name,state,fence FROM job ORDER BY owner_name").fetchall()
    result["counts"]={t:scalar(db,"SELECT count(*) FROM "+t) for t in ("saved","migrated","decision","review_receipt","job","dispatch","outcomes","publication","journal")}
    result["versions"]=db.execute("SELECT source_version,target_version FROM migrated ORDER BY owner_name").fetchall()
    result["publication"]=db.execute("SELECT p.owner_name,p.digest,o.evidence,p.fence FROM publication p JOIN outcomes o USING(owner_name)").fetchall()
    assert result["publication"]==[(alpha,digest,records[0]["record"]["state"]["evidence"],2)]
    assert result["jobs"]==[(alpha,"complete",2),(bravo,"running",1)]
    assert result["versions"]==[("langgraph/1.2.25","lightweight/1")]*2
    assert result["counts"]==dict(saved=2,migrated=2,decision=2,review_receipt=2,job=2,dispatch=2,outcomes=1,publication=1,journal=3)
'@
$script=$recipe.Substring(0,$begin)+$cases.Replace("`r`n","`n")+$recipe.Substring($end)
$script=$script.Replace('handoff=extra.decode(),added=added',"handoff=extra.decode(),added=added,recovery=lf(entry.parent.parent/`"recovery/recover.sql`").decode()")
& ([scriptblock]::Create($script))
~~~
