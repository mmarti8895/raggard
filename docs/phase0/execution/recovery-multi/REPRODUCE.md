# Contend for one recoverable dispatch after WAL restart

Use PowerShell 7 from the repository root with the original [Recovery prerequisites](../recovery/REPRODUCE.md). The same launcher verifies the lab, packages, namespaces and temporary cluster. The script pins the parent and the recovery SQL and changes only the successful settlement scenario. Run only in the approved private Ubuntu 24.04 lab. Collect the final JSON line after all preflights, shutdown assertions and the lab postflight pass.

~~~powershell
$parent=[IO.File]::ReadAllText((Resolve-Path "docs/phase0/execution/recovery/REPRODUCE.md")).Replace("`r`n","`n")
$pin=[Convert]::ToHexString([Security.Cryptography.SHA256]::HashData([Text.Encoding]::UTF8.GetBytes($parent)))
if($pin -ne 'fd4ed5b9560b5a8b9b4f3e4614a78430e21076052f5feb8b61bee753e3c2f54a'){throw 'Unexpected recovery setup'}
$fence='~'*3
$recipe=$parent.Split($fence+'powershell',2)[1].Split("`n"+$fence,2)[0]
$anchor='    assert scalar(db,"SELECT recover_read(''rg_alpha'')")==1'
if($recipe.Split($anchor).Count -ne 2){throw 'Unexpected recovery case'}
$races = @'
    from concurrent.futures import ThreadPoolExecutor
    from time import monotonic
    recover="SELECT recover_read('rg_alpha')"
    result.update(blockers=[],attempts=[])
    with connect() as other,ThreadPoolExecutor(max_workers=1) as pool:
        holder,peer=db.info.backend_pid,other.info.backend_pid
        assert holder!=peer
        result["connections"]=[holder,peer]
        for mode in ("revoke","rollback","commit"):
            rollback=mode=="rollback"
            with other.transaction(force_rollback=rollback):
                with db.transaction(force_rollback=rollback):
                    first=None
                    if mode=="revoke":
                        assert db.execute("UPDATE access_state SET active=false WHERE owner_name='rg_alpha'").rowcount==1
                    else:
                        first=scalar(db,recover)
                        assert first==1 and balance(db,alpha)==(24,7,69)
                    waiter=pool.submit(scalar,other,recover)
                    deadline=monotonic()+1.5
                    while True:
                        blockers=scalar(db,"SELECT pg_blocking_pids(%s)",peer)
                        if blockers:
                            break
                        assert monotonic()<deadline and not waiter.done()
                    assert blockers==[holder] and not waiter.done()
                    result["blockers"].append(blockers)
                second=waiter.result(timeout=5)
                assert second==int(rollback)
                if rollback:
                    assert balance(other,alpha)==(24,7,69)
                    assert scalar(other,"SELECT count(*) FROM publication")==1
            count=scalar(db,"SELECT count(*) FROM publication")
            fence=scalar(db,"SELECT fence FROM job WHERE owner_name='rg_alpha'")
            result["attempts"].append([mode,first,second,count,fence,balance(db,alpha)])
            assert count==int(mode=="commit") and fence==1+count
            assert balance(db,alpha)==((24,7,69) if count else (21,12,67))
            assert balance(db,bravo)==(42,12,46)
            if mode=="revoke":
                with login(alpha) as owner:
                    assert not owner.execute("SELECT * FROM saved").fetchall()
                assert db.execute("UPDATE access_state SET active=true WHERE owner_name='rg_alpha'").rowcount==1
'@
$guard='        assert result["recovery_sql"]=="bf5b0a7f313bd27946f2d1fe2897398fa768868b4beeb15f7ae0f389b2ce3c16"'
$recipe=$recipe.Replace('        db.execute(script)', $guard+"`n        db.execute(script)")
$recipe=$recipe.Replace($anchor,$races.Replace("`r`n","`n"))
& ([scriptblock]::Create($recipe))
~~~
