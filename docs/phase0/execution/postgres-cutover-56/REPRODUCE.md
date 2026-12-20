# Transfer a paused graph after a database restart

Use PowerShell 7 and the [Handoff-55 temporary profile](../postgres-handoff-55/REPRODUCE.md) plus the [three cached graph wheels](../workflow-54/wheels.json) under the existing native-33 inventory. The script verifies the prior launchers, stages graph files separately in private memory and runs two clean database lifetimes in the same disposable cluster. Use only synthetic exports. No other server or service participates.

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
import secrets,importlib.metadata
from typing import TypedDict
from psycopg.rows import dict_row
for unused in ("owner_rows","import_counts","malformed_rejections"):
    del result[unused]
stage=Path("/tmp/graph56")
members=[p for p in stage.rglob("*") if p.is_file()]
assert len(members)==149
assert all(not (verified.site/p.relative_to(stage)).exists() for p in members)
sys.path.append(str(stage))
import langgraph.graph, langgraph_sdk, langgraph.checkpoint.postgres
from langgraph.graph import StateGraph,START,END
from langgraph.types import interrupt,Command
from langgraph.checkpoint.postgres import PostgresSaver
for m in (langgraph.graph,langgraph_sdk):
    assert Path(m.__file__).resolve().is_relative_to(stage)
assert Path(langgraph.checkpoint.postgres.__file__).resolve().is_relative_to(verified.site)
for pkg in inputs["added"]:
    assert importlib.metadata.distribution(pkg).locate_file("").resolve()==stage
result.update(members=len(members),extra=inputs["added"],charges=[],interrupts=[],foreign_reads=[],exports=[],visibility=[])
extra=inputs["handoff"]
result["handoff_sha256"]=hashlib.sha256(extra.encode()).hexdigest()
(run.data/"pg_hba.conf").write_text(
    "local all rg_alpha,rg_bravo,rg_review scram-sha-256\nlocal all raggard_eval trust\nlocal all all reject\n")
passwords={role:secrets.token_hex(32) for role in (alpha,bravo,"rg_review")}
def login(role):
    return psycopg.connect(host=str(run.socket),port=run.port,user=role,
        dbname=run.database,connect_timeout=3,autocommit=True,password=passwords[role],
        require_auth="scram-sha-256",row_factory=dict_row,prepare_threshold=None)
def config(owner):
    return {"configurable":{"thread_id":owner}}
class State(TypedDict):
    document:dict
    status:str
    available:int
def reserve(state):
    doc=state["document"]
    result["charges"].append(doc["scope"][0])
    budget=doc["state"]["budget"]
    return {"available":budget["limit"]-budget["spent"]-budget["reserved"]}
def wait_for_review(state):
    decision=interrupt(state["document"]["writes"][0][2])
    return {"status":"approved" if decision else "denied"}
def graph(conn):
    builder=StateGraph(State)
    builder.add_node("reserve",reserve)
    builder.add_node("review",wait_for_review)
    builder.add_edge(START,"reserve")
    builder.add_edge("reserve","review")
    builder.add_edge("review",END)
    return builder.compile(checkpointer=PostgresSaver(conn))
def pending(conn,role):
    snap=graph(conn).get_state(config(role))
    assert snap.next==("review",) and snap.values["status"]=="waiting"
    assert snap.tasks[0].interrupts[0].value==role+"-proposal"
    assert snap.values["document"]["scope"]==[role,"handoff","010"]
    return snap
with server("fast",run.root/"source.log"),connect() as c:
    c.execute(sql)
    c.execute(extra)
    c.execute("SET password_encryption='scram-sha-256'")
    for name,password in passwords.items():
        c.execute(psycopg.sql.SQL("ALTER ROLE {} PASSWORD {}").format(
            psycopg.sql.Identifier(name),psycopg.sql.Literal(password)))
    PostgresSaver(c).setup()
    c.execute("""CREATE TABLE migrated(owner_name text PRIMARY KEY REFERENCES access_state,
              checkpoint text NOT NULL);
        ALTER TABLE migrated ENABLE ROW LEVEL SECURITY;
        CREATE POLICY scope ON migrated FOR SELECT USING (owner_name=current_user);
        GRANT SELECT ON migrated TO rg_alpha,rg_bravo""")
    for table in ("checkpoints","checkpoint_blobs","checkpoint_writes"):
        c.execute(f"""ALTER TABLE {table} ENABLE ROW LEVEL SECURITY;
            CREATE POLICY scope ON {table} USING
              (thread_id=current_user AND NOT EXISTS (SELECT 1 FROM migrated WHERE owner_name=current_user));
            GRANT SELECT,INSERT,UPDATE ON {table} TO rg_alpha,rg_bravo""")
    for role,item in zip((alpha,bravo),records,strict=True):
        with login(role) as owner:
            graph(owner).invoke({"document":item["record"],"status":"waiting"}, config(role))
            assert pending(owner,role).values["available"]==item["remaining"]
            result["interrupts"].append(role)
with server("fast",run.root/"switch.log"),connect() as c:
    for role,item,other in zip((alpha,bravo),records,(bravo,alpha),strict=True):
        with login(role) as owner:
            assert owner.execute("""SELECT row_security_active('checkpoints') AND
                row_security_active('checkpoint_blobs') AND row_security_active('checkpoint_writes') AS active""").fetchone()["active"]
            result["foreign_reads"].append(int(PostgresSaver(owner).get_tuple(config(other)) is not None))
            snap=pending(owner,role)
            checkpoint=snap.config["configurable"]["checkpoint_id"]
            data=json.dumps(snap.values["document"],sort_keys=True,separators=(",",":")).encode()
            pin=hashlib.sha256(data).hexdigest()
            assert pin==item["sha256"] and snap.values["available"]==item["remaining"]
            result["exports"].append(pin)
        with c.transaction(force_rollback=role==bravo):
            c.execute("INSERT INTO access_state VALUES (%s,%s,true,'rg_review',1,20)",(role,pin))
            c.execute("INSERT INTO saved(owner_name,scope,checkpoint,payload) VALUES (%s,'handoff','010',%s)",(role,data))
            c.execute("INSERT INTO migrated VALUES (%s,%s)",(role,checkpoint))
            assert c.execute("SELECT count(*) FROM migrated WHERE owner_name=%s AND checkpoint=%s",(role,checkpoint)).fetchone()==(1,)
        with login(role) as owner:
            source=PostgresSaver(owner).get_tuple(config(role))
            target=owner.execute("SELECT owner_name,payload FROM saved").fetchall()
            result["visibility"].append([role,source is not None,bool(target)])
            if role==alpha:
                assert source is None and len(target)==1 and target[0]["owner_name"]==role and bytes(target[0]["payload"])==data
            else:
                assert not target and pending(owner,role).config["configurable"]["checkpoint_id"]==checkpoint
                state=graph(owner).invoke(Command(resume=False),config(role))
                result["fallback"]=[role,state["available"],state["status"]]
    result["review"]=[]
    for _ in range(2):
        with login("rg_review") as reviewer:
            result["review"].append(reviewer.execute(
                "SELECT review('rg_alpha','cutover',%s,1,'approve') AS id",(digest,)).fetchone()["id"])
    c.execute("UPDATE fixture_clock SET tick=2")
    result["settlement"]=[c.execute(query).fetchone()[0] for query in (
        "SELECT claim_job('rg_alpha','replacement',2)",
        "SELECT reserve('rg_alpha','replacement',1,'fresh',5)",
        "SELECT finish('rg_alpha','replacement',1,'fresh',3)")]
    result["counts"]=c.execute("""SELECT (SELECT count(*) FROM migrated),(SELECT count(*) FROM decision),
        (SELECT count(*) FROM job),(SELECT count(*) FROM publication),(SELECT count(*) FROM journal)""").fetchone()
    result["target"]=c.execute("SELECT * FROM balances").fetchone()
    result["publication"]=c.execute("SELECT * FROM publication").fetchone()
'@
$header = @'
import zipfile
pins=checked(native.parents[1]/"workflow-54/wheels.json","ba9e9934da3eb3c11e113e4d108e17db1b3fe40ff15b5a307dc8d157db049e7f")
stage=tmp/"graph56"
stage.mkdir(mode=0o700)
added={}
for filename,sha in pins.items():
    package=filename.split("-")[0].replace("_","-")
    if package not in {"langgraph","langgraph-prebuilt","langgraph-sdk"}: continue
    assert Path(filename).name==filename
    raw=(archives.parent/"rg-inventory32"/filename).read_bytes()
    assert hashlib.sha256(raw).hexdigest()==sha
    with zipfile.ZipFile(io.BytesIO(raw)) as archive:
        for obj in archive.infolist():
            target=stage/obj.filename
            assert target.resolve().is_relative_to(stage) and target.suffix!=".pth"
            if obj.is_dir(): continue
            target.parent.mkdir(parents=True,exist_ok=True)
            with target.open("xb") as f: f.write(archive.read(obj))
    added[package]=sha
assert len(added)==3
extra=lf(entry.with_name('handoff.sql'))
assert hashlib.sha256(extra).hexdigest()=='09d6e5bf467f26d0eab07c58d4cde18d408094c318dfe88065ef4b72d16088ee'
'@
$tail=$base.Substring($c,$d-$c).Replace('sql=sql.decode()', 'sql=sql.decode(),handoff=extra.decode(),added=added')
$probe = $prior.Substring($start,$end-$start) + $header + "`n" + $base.Substring($a,$b-$a) + $body.Replace("`r`n","`n") + "`n" + $tail
$probe | wsl.exe -d Ubuntu-24.04 -u raggard --exec /usr/bin/timeout 60 /usr/bin/python3.12 -I -B -S - check check "$archive"
if($LASTEXITCODE){throw 'Initial identity check failed'}
$result = $probe | wsl.exe -d Ubuntu-24.04 -u raggard --exec /usr/bin/timeout 240 /usr/bin/python3.12 -I -B -S -c "import os,sys; os.execv('/usr/bin/unshare',['unshare','--map-root-user','--mount','--net','--fork','--kill-child','/usr/bin/python3.12','-I','-B','-S','-',os.readlink('/proc/self/ns/mnt'),os.readlink('/proc/self/ns/net'),sys.argv[1]])" "$archive"
$status=$LASTEXITCODE
$probe | wsl.exe -d Ubuntu-24.04 -u raggard --exec /usr/bin/timeout 60 /usr/bin/python3.12 -I -B -S - check check "$archive"
if($LASTEXITCODE -or $status){$result | Select-Object -First 4; throw 'Check failed'}
$result
~~~
