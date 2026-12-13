import hashlib,json,subprocess
from pathlib import Path
root=Path('/tmp/raggard-pg-budget-20/security');worker=root.parent/'worker'
source=(worker/'qualify.py').read_text();test=(worker/'test_qualify_budgets.py').read_bytes()
assert hashlib.sha256(source.encode()).hexdigest()=='df83b4e65d620872f1b4ec19221888642bbf980642cd3ab21667e0128e842082'
assert hashlib.sha256(test).hexdigest()=='7944fa4cd047596a1ca698e34b0cd2533a8e9463a3ed32b189a00bbae1ab600d'
changes={
'candidate_three':('5 if inputs.profile == "pgdg16-alias" else 3','3 if inputs.profile == "pgdg16-alias" else 3'),
'historical_five':('5 if inputs.profile == "pgdg16-alias" else 3','5'),
'unclosed_five':('"stalled_child_seconds": {"stalled-unclosed": 3','"stalled_child_seconds": {"stalled-unclosed": 5'),
'actual_dispatch_three':('directory, name, stalled_timeout)','directory, name, 3)'),
'wrong_recorded_budget':('record["timeout_seconds"] = stalled_timeout','record["timeout_seconds"] = 3'),
'omitted_standalone_rewrite':('            write_json(directory / (name + ".json"), record)\n',''),
'managed_timeout_falsepass':(' or (managed and record["timed_out"] and status == "pass")',''),
'overbroad_timeout_classification':(' and status == "pass"',''),
}
cases={'fixed':source}
for name,(old,new) in changes.items():
 assert source.count(old)==1,(name,source.count(old))
 cases[name]=source.replace(old,new)
results=[]
for name,content in cases.items():
 folder=root/name;folder.mkdir();(folder/'qualify.py').write_text(content);(folder/'test_qualify_budgets.py').write_bytes(test)
 command=['/usr/bin/python3.12','-I','-B','-S',str(folder/'test_qualify_budgets.py')]
 p=subprocess.run(command,env={'PATH':'/usr/bin:/bin','LANG':'C.UTF-8'},capture_output=True,timeout=20)
 (folder/'stdout.log').write_bytes(p.stdout);(folder/'stderr.log').write_bytes(p.stderr)
 passed=p.returncode==0 if name=='fixed' else p.returncode==1 and b'FAILED (failures=' in p.stderr
 assert passed,(name,p.returncode,p.stderr.decode())
 results.append({'case':name,'exit_code':p.returncode,'expected_outcome':passed,'command':command,'source_sha256':hashlib.sha256(content.encode()).hexdigest(),'stdout_sha256':hashlib.sha256(p.stdout).hexdigest(),'stderr_sha256':hashlib.sha256(p.stderr).hexdigest()})
(root/'mutation-results.json').write_text(json.dumps({'task':'RG-P0-PG-BUDGET-20','status':'PASS','tests_per_run':6,'mutations_killed':8,'records':results,'scope':'Independent isolated stdlib captures only; no native or selected execution.'},indent=2)+'\n')
print(json.dumps({'status':'PASS','tests_per_run':6,'mutations_killed':8}))
