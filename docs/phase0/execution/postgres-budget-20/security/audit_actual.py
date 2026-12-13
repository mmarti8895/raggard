import ast,hashlib,json,re
from pathlib import Path
repo=Path('/home/mars/Desktop/projects/raggard');base=repo/'docs/phase0/execution/postgres-budget-20';out=Path('/tmp/raggard-pg-budget-20/security')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
receipts=json.loads((base/'native-receipt.json').read_text());assert len(receipts)==64
for r in receipts:assert sha(Path(r['source']))==r['sha256']==sha(base/r['copy']),r['copy']
sources=json.loads((base/'source-receipt.json').read_text());assert len(sources)==18
for path,digest in sources.items():assert sha(repo/path)==digest==sha(base/'final-source'/path),path
qualifier=sources['evaluation/dependencies/postgres_controls/qualify.py'];assert qualifier=='df83b4e65d620872f1b4ec19221888642bbf980642cd3ab21667e0128e842082'
expected=next(ast.literal_eval(n.value) for n in ast.parse((repo/'evaluation/dependencies/postgres_controls/qualify.py').read_bytes()).body if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='EXPECTED_CASES' for t in n.targets))
main=json.loads((base/'native/main/evidence.json').read_text())
assert main['script_sha256']==qualifier and main['status']=='expected_observations'
assert len(main['cases'])==13 and {c['id']:c['status'] for c in main['cases']}==expected
negative=[c['id'] for c in main['cases'] if c['status']=='behavior_failure'];assert len(negative)==4
assert main['bounds']['stalled_child_seconds']=={'stalled-managed':5,'stalled-unclosed':3}
assert main['bounds']['live_cases_seconds']==45 and main['bounds']['cpu_seconds']==60
assert all(main['shutdown'].values()) and main['identity']['server']==['160016',None,'raggard_eval']
for directory in ['main','term-cluster','int-cluster']:
 report=json.loads((base/'native'/directory/'evidence.json').read_text())
 assert report['script_sha256']==qualifier and all(report['shutdown'].values())
 for command in report['commands']:
  for stream in ['stdout','stderr']:assert sha(base/'native'/directory/command[stream])==command[stream+'_sha256']
budgets=[]
for name,budget in [('stalled-managed',5),('stalled-unclosed',3)]:
 case=next(c for c in main['cases'] if c['id']==name)
 command=next(c for c in main['commands'] if c['stdout']==name+'.stdout')
 standalone=json.loads((base/'native/main'/(name+'.json')).read_text())
 assert case['process']==command==standalone
 assert command['timeout_seconds']==budget==main['bounds']['stalled_child_seconds'][name]
 events=[json.loads(line) for line in (base/'native/main'/command['stdout']).read_text().splitlines()]
 assert events==case['events'] and [e['event'] for e in events][:2]==['accepted_startup','main_error']
 assert not command['output_limited']
 if name=='stalled-managed':
  assert command['exit_code']==0 and not command['timed_out']
  assert [e['event'] for e in events][-2:]==['explicit_close','error_propagated']
 else:
  assert command['exit_code']==-15 and command['timed_out']
  assert any(w['cancelling']>0 and not w['done'] for e in events if e['event']=='cancellation_snapshot' for w in e['workers'])
 budgets.append({'case':name,'budget_seconds':budget,'observed_seconds':command['seconds'],'exit_code':command['exit_code'],'timed_out':command['timed_out'],'classification':case['status'],'standalone_aggregate_consistent':True})
signals=[]
for name,number in [('term',15),('int',2)]:
 r=json.loads((base/'native'/name/'result.json').read_text());cluster=json.loads((base/'native'/(name+'-cluster')/'evidence.json').read_text())
 assert r['passed'] and r['signal_sent'] and r['signal_number']==number and r['exit_code']==128+number
 assert r['cases_before_signal']>=1 and r['script_sha256']==qualifier
 assert not any(r[k] for k in ['pidfile_after_exit','socket_after_exit','owned_process_after_exit'])
 assert all(r['reported_shutdown'].values()) and r['final_pidfile_absent'] and r['final_socket_absent']
 assert not r.get('forced_kill') and not r.get('fallback_cleanup')
 assert cluster['status']=='interrupted' and cluster['interruption_signal']==number
 signals.append({'signal':number,'child_exit_code':r['exit_code'],'passed':True,'forced_kill':False,'fallback_cleanup':False,'reported_shutdown':r['reported_shutdown']})
historical=[]
for p in (base/'native/historical').glob('test_*.json'):
 d=json.loads(p.read_text());assert d['status']=='passed' and not d['audit_violations']
 assert d['input_inventory_before']==d['input_inventory_after'] and d['process_socket_before']==d['process_socket_after']
 assert all(d['source_hashes'][name]==sources['evaluation/dependencies/postgres_controls/'+name] for name in d['source_hashes'])
 for event in d['audit_allowed']:
  if event['event']=='subprocess.Popen':assert Path(event['executable']).name not in ('postgres','postmaster','pg_ctl','initdb')
 historical.append({'case':d['case'],'phase':d['phase'],'status':'passed','inputs_and_process_socket_states_restored':True,'audit_violations':[]})
assert len(historical)==6
regressions=[]
for r in json.loads((base/'regression/results.json').read_text()):
 p=base/'regression'/r['log'];text=p.read_text();counts=re.findall(r'Ran (\d+) tests? in ',text)
 assert r['exit_code']==0 and len(counts)==1 and '\nOK\n' in text
 assert p.read_bytes()==(Path('/tmp/raggard-pg-budget-20/regression')/p.name).read_bytes()
 regressions.append({'log':r['log'],'tests':int(counts[0]),'sha256':sha(p)})
assert sum(r['tests'] for r in regressions)==173
commands=json.loads((base/'commands.json').read_text())
for c in commands:
 assert c['observed_exit_code']==0
 assert (base/c['log']).read_bytes()==(Path('/tmp/raggard-pg-budget-20')/c['log']).read_bytes()
normal=next(c for c in commands if c['name']=='candidate-normal')
assert normal['argv'][:7]==['/usr/bin/env','-i','PATH=/usr/bin:/bin','LANG=C.UTF-8','timeout','--kill-after=20s','90s']
preflight={}
for name in ['candidate','namespace','index']:
 d=json.loads((base/(name+'-preflight.log')).read_text())
 if name=='candidate':assert d['profile']=='pgdg16-alias' and d['native_member_count']==1945
 else:assert d['status']=='verified_inputs_only' and d['namespace']['generated_bootstrap_execution'] is False
 preflight[name]='passed_inputs_only'
preserved=[]
for task in ['postgres-credentials-18','postgres-timing-19']:
 directory=repo/'docs/phase0/execution'/task;manifest=json.loads((directory/'manifest.json').read_text())
 for r in manifest['files']:assert sha(directory/r['path'])==r['sha256'] and (directory/r['path']).stat().st_size==r['bytes']
 preserved.append({'task':task,'files':len(manifest['files']),'unchanged':True})
report={'task':'RG-P0-PG-BUDGET-20','verdict':'PASS_SCOPED_LOCAL_VERIFICATION','findings':[],'copied_raw_files_verified':64,'current_and_final_source_hashes_verified':18,'qualifier_sha256':qualifier,'normal':{'status':main['status'],'expected_classifications_matched':13,'total_cases':13,'known_negative_controls':negative,'children':budgets,'shutdown':main['shutdown']},'signals':signals,'historical':historical,'regressions':regressions,'regression_tests_total':173,'preflights':preflight,'prior_evidence':preserved,'outer_launcher':{'command_record_sha256':sha(base/'commands.json'),'normal_recorded_argv_prefix':normal['argv'][:7],'observed_exit_code':normal['observed_exit_code'],'evidence_scope':'Independently checked lead commands.json contains exact timeout --kill-after=20s90s argv and observed_exit_code0. Lead separately cited exec_command chunk553ece/session3289 and write_stdin chunkda0977 exit0; those parent tool calls are relayed evidence, not independently visible in this reviewer transcript. Child receipts do not independently attest the outer wrapper; no separate kernel attestation claimed.'},'acceptance':'Approved Budget20 scoped evaluator amendment satisfies observed local verification:13expected classifications, signals,173regressions,6historical provenance cases and3input preflights. Broader dependency/production adoption, full task3.3 closure, tenant/RLS authorization, benchmark superiority and real credential-lookup prevention are not established.','limitations':['The four behavior_failure controls remain expected observed failures;13/13 means expected classifications, not13positive passes.','Managed3.153s belongs to the approved5s contract; it does not erase or pass the earlier3s Credentials18 failure.','One local run does not establish a statistically reliable5s budget or original timeout causation.','Cleanup claims follow specific receipts and historical audit states; no independent whole-system/process-group census.'],'reviewer_actions':'Read-only source/hash/JSON/AST/log audit only. No native rerun, package execution, credential access or repository edits.'}
(out/'actual-review.json').write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps({k:report[k] for k in ['verdict','copied_raw_files_verified','current_and_final_source_hashes_verified','regression_tests_total','acceptance']},indent=2))
