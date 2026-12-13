import ast,hashlib,json,re
from pathlib import Path
repo=Path('/home/mars/Desktop/projects/raggard')
base=repo/'docs/phase0/execution/postgres-timing-19'
run=Path('/tmp/raggard-resume-05/pg-lab/timing19-managed-01')
out=Path('/tmp/raggard-pg-timing-19/security')
def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
result=json.loads((run/'result.json').read_text());raw=json.loads((run/'probe.json').read_text())
assert all(result[k]==v for k,v in raw.items())
for stream in ['stdout','stderr']:assert sha(run/raw[stream])==raw[stream+'_sha256']
events=[json.loads(line) for line in (run/'probe.stderr').read_text().splitlines()]
assert events==result['events']
assert all(set(e)=={'stage','monotonic_ns'} for e in events)
assert all(events[i]['monotonic_ns']<=events[i+1]['monotonic_ns'] for i in range(len(events)-1))
assert len({e['stage'] for e in events})==len(events)
assert events[-1]['stage']=='close_begin'
assert not any(e['stage'] in ['close_end','loop_exception','loop_exit','cleanup_end','child_result'] for e in events)
assert raw['exit_code']==-15 and raw['timed_out'] and not raw['output_limited']
assert result['diagnostic_only'] and result['qualification_acceptance']=='not_evaluated' and not result['function_complete']
assert raw['environment']=={'PATH':'/usr/bin:/bin','LANG':'C.UTF-8'}
command=raw['argv'];assert command[:7]==['/usr/bin/prlimit','--as=1073741824','--cpu=60','--nofile=256','--nproc=3247','--fsize=268435456','--']
assert command[7:11]==['/usr/bin/python3.12','-I','-B','-S']
assert command[11]==str(base/'diagnostic/diagnostic.py')
assert command[12:]==['--child','--run',str(run),'--sha256','af044f551ba409a6df2097aa06527aefc9559ad2dc204fb78552dc9f4f8f79f7']
source=repo/'evaluation/dependencies/postgres_controls/qualify.py'
assert sha(source)==result['binding']['qualifier_sha256']=='83c5a97829943d7b5538280f64c729d4157598708ebca4bb792b1936ca715740'
assert sha(Path('/usr/bin/python3.12'))==result['binding']['host_sha256']=='6aadb2fdb67d93edade833a074619e6be6b060d25ef47b0cebb6f0aa952bd410'
assert sha(base/'diagnostic/diagnostic.py')==result['binding']['observer_sha256']=='af044f551ba409a6df2097aa06527aefc9559ad2dc204fb78552dc9f4f8f79f7'
function=next(n for n in ast.parse(source.read_bytes()).body if isinstance(n,ast.FunctionDef) and n.name=='stalled_child')
original=''.join(source.read_text().splitlines(keepends=True)[function.lineno-1:function.end_lineno])
derived=(base/'worker/derived-stalled-child.py').read_text()
assert hashlib.sha256(original.encode()).hexdigest()==result['binding']['original_function_sha256']
assert hashlib.sha256(derived.encode()).hexdigest()==result['binding']['derived_function_sha256']
stripped=''.join(line for line in derived.splitlines(keepends=True) if not re.fullmatch(r"\s*_timing19\('[a-z_]+'\)\n",line))
assert stripped==original
stamps={e['stage']:e['monotonic_ns'] for e in events}
duration={name:(stamps[name+'_end']-stamps[name+'_begin'])/1e9 for name in ['verify','activate','imports','identity']}
offset=(stamps['close_begin']-stamps['child_start'])/1e9
stdout=[json.loads(line) for line in (run/'probe.stdout').read_text().splitlines()]
assert [e['event'] for e in stdout]==['accepted_startup','main_error','cancellation_snapshot']
assert stdout[-1]['workers']==[{'name':'rgpg05-stalled-worker-0','cancelling':0,'done':False}]
report={'task':'RG-P0-PG-TIMING-19','audit_status':'PASS','qualification_acceptance':'not_evaluated','source_bindings_verified':result['binding'],'raw_files':{name:sha(run/name) for name in ['result.json','probe.json','probe.stdout','probe.stderr']},'controls':'Reviewed original process() total3s pre-spawn supervisor and prlimit flags preserved; clean pinned host/source/observer matched. No source or artifact amendment.','observation':{'child_exit_code':raw['exit_code'],'timed_out':raw['timed_out'],'supervisor_seconds':raw['seconds'],'last_stage':'close_begin','function_complete':False,'stage_seconds':duration,'close_begin_seconds_after_child_start':offset,'nominal_remaining_seconds_upper_bound':3-offset,'nominal_remaining_explanation':'Parent3s timer begins before child_start; exact offset unavailable. Upper bound is arithmetic, not a measured remaining deadline.','socket_path_present':result['socket_path_present'],'socket_path_is_socket':result['socket_path_is_socket'],'kernel_socket_present':result['kernel_socket_present'],'cleanup_scope':result['cleanup_scope']},'supported_conclusions':['In this instrumented run verification and activation consumed approximately2.546529054s combined; managed close was reached2.671705199s after first child marker.','At most0.328294801s of the nominal3s budget remained when close began, less than its configured0.5s grace. The actual kill/readiness timestamps are not recorded.','No close-end/loop-exit/cleanup-end event was observed before deadline termination.','Original supervisor reaped its child; a filesystem socket node remained and no matching kernel socket was reported at receipt collection.'], 'not_established':['Exact original Credentials18 cause or counterfactual timing without instrumentation.','Whether managed close or loop teardown would finish with more time.','That5s is sufficient or statistically reliable.','Calibrated timestamp/logging/bootstrap overhead or exact parent/child start offset.','Whole-process-group absence or complete filesystem cleanup.','Qualification/dependency acceptance.'],'reviewer_actions':'Read-only JSON/source/hash/AST arithmetic audit; no further execution, selected imports, native code, credentials or repository edits.'}
(out/'actual-review.json').write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps({'audit_status':'PASS','stage_seconds':duration,'close_begin_offset':offset,'nominal_remaining_upper_bound':3-offset,'receipt':str(out/'actual-review.json')},indent=2))
