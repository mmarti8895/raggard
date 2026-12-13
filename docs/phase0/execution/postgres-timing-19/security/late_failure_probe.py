import importlib.util,json,sys
from pathlib import Path
from unittest.mock import patch
worker=Path('/tmp/raggard-pg-timing-19/worker')
spec=importlib.util.spec_from_file_location('timing19_independent_tests',worker/'test_diagnostic.py')
t=importlib.util.module_from_spec(spec);sys.modules[spec.name]=t;spec.loader.exec_module(t)
d=t.d
records=[]
for stage in d.FUNCTION_STAGES[8:]:
 stack,f=t.ObserverTests().fixture();run=d.LAB/'timing19-independent-fake'
 def recorder(actual):
  f.stages.append(actual)
  if actual==stage:raise BrokenPipeError('synthetic marker failure')
 install=d.install
 with stack,patch.object(d,'check_run'),patch.object(d,'install',side_effect=lambda pg,raw:install(pg,raw,recorder)),patch.object(d,'emit',side_effect=recorder),patch.object(f.pg,'main',side_effect=lambda argv:f.pg.stalled_child(run/'peer',True,f.inputs)):
  try:d.child(f.pg,run)
  except RuntimeError as e:assert str(e)=='Diagnostic recording failed after owned cleanup'
  else:raise AssertionError('Late marker failure accepted')
 f.pool.close.assert_awaited_once_with(timeout=0.5)
 f.listener.return_value.close.assert_called_once_with()
 f.thread.return_value.join.assert_called_once_with(timeout=1)
 assert 'cleanup_end' in f.stages and 'child_result' not in f.stages
 records.append({'failed_marker':stage,'pool_close_preserved':True,'listener_close_preserved':True,'thread_join_preserved':True,'diagnostic_failure_observed':True})
Path('/tmp/raggard-pg-timing-19/security/late_failure_probe.json').write_text(json.dumps({'status':'passed','cases':records},indent=2)+'\n')
print(json.dumps({'status':'passed','independent_late_failure_cases':len(records)}))
