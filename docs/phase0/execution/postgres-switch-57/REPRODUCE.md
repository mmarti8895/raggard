# Test the two possible owners of a paused checkpoint

Run in PowerShell 7 with the [Cutover-56 prerequisites](../postgres-cutover-56/REPRODUCE.md). Check the complete original recipe before retaining its private cluster, review fixture, locked inputs and first two pauses. Replace only the second server workload. All actors are synthetic. The test controller holds a per-owner row lock for the duration of each local operation. No external calls occur under this lock.

~~~powershell
$source=[IO.File]::ReadAllText((Resolve-Path "docs/phase0/execution/postgres-cutover-56/REPRODUCE.md")).Replace("`r`n","`n")
$pin=[Convert]::ToHexString([Security.Cryptography.SHA256]::HashData([Text.Encoding]::UTF8.GetBytes($source)))
if($pin -ne '8e09a7e8775e8a2c01254a1b83a9eb0087d5c88cffa5d8218b35db12e7b7b6f9'){throw 'Unexpected graph setup'}
$recipe=$source.Split('~~~powershell')[1].Split('~~~')[0]
$begin=$recipe.IndexOf('with server("fast",run.root/"switch.log")')
$end=$recipe.IndexOf("`n'@",$begin)
$cases = @'
from concurrent.futures import ThreadPoolExecutor
from time import monotonic
for unused in ("exports","foreign_reads","visibility"):
    del result[unused]
result.update(waiting=[],readers=[])
with server("fast",run.root/"race.log"),connect() as left,connect() as right,ThreadPoolExecutor(max_workers=1) as pool:
    left.execute("CREATE TABLE transfer_guard(owner_name text PRIMARY KEY)")
    left.execute("INSERT INTO transfer_guard VALUES ('rg_alpha'),('rg_bravo')")
    peer=right.info.backend_pid
    for role,item in zip((alpha,bravo),records,strict=True):
        with login(role) as owner:
            observed=pending(owner,role).config["configurable"]["checkpoint_id"]
        def perform(controller,transfer):
            with controller.transaction():
                assert controller.execute(
                    "SELECT owner_name FROM transfer_guard WHERE owner_name=%s FOR UPDATE",(role,)).fetchone()==(role,)
                with login(role) as owner:
                    latest=PostgresSaver(owner).get_tuple(config(role))
                    if latest is None:
                        return "source-hidden"
                    if latest.config["configurable"]["checkpoint_id"]!=observed:
                        return "checkpoint-changed"
                    snap=pending(owner,role)
                    if not transfer:
                        return graph(owner).invoke(Command(resume=False),config(role))["status"]
                    data=json.dumps(snap.values["document"],sort_keys=True,separators=(",",":")).encode()
                    pin=hashlib.sha256(data).hexdigest()
                    assert pin==item["sha256"] and snap.values["available"]==item["remaining"]
                    controller.execute("INSERT INTO access_state VALUES (%s,%s,true,'rg_review',1,20)",(role,pin))
                    controller.execute("INSERT INTO saved(owner_name,scope,checkpoint,payload) VALUES (%s,'handoff','010',%s)",(role,data))
                    controller.execute("INSERT INTO migrated VALUES (%s,%s)",(role,observed))
                    return "transferred"
        with left.transaction():
            left.execute("SELECT owner_name FROM transfer_guard WHERE owner_name=%s FOR UPDATE",(role,))
            contender=pool.submit(perform,right,role!=alpha)
            deadline=monotonic()+1.5
            while not left.execute("SELECT pg_backend_pid()=ANY(pg_blocking_pids(%s))",(peer,)).fetchone()[0]:
                assert monotonic()<deadline and not contender.done()
            result["waiting"].append(role)
            first=perform(left,role==alpha)
        result[role.removeprefix("rg_")]=[first,contender.result(timeout=5)]
        with login(role) as owner:
            latest=PostgresSaver(owner).get_tuple(config(role))
            saved=owner.execute("SELECT owner_name,payload FROM saved").fetchall()
            result["readers"].append([int(latest is not None),len(saved)])
            if role==alpha:
                assert saved[0]["owner_name"]==role
                result["transferred"]=hashlib.sha256(bytes(saved[0]["payload"])).hexdigest()
                result["activation"]=left.execute("SELECT owner_name,checkpoint=%s FROM migrated",(observed,)).fetchall()
            else:
                state=graph(owner).get_state(config(role))
                assert state.next==()
                result["retained"]=[state.values["status"],state.values["available"]]
'@
$script=$recipe.Substring(0,$begin)+$cases.Replace("`r`n","`n")+$recipe.Substring($end)
& ([scriptblock]::Create($script))
~~~
