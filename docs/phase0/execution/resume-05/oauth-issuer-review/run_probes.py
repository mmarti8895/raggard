import json
from pathlib import Path
import subprocess
import time

r=Path(__file__).resolve().parent
runner='/tmp/raggard-resume-02/candidate-venv/bin/python'
checks=[
 ('feature-red','issuer',1),
 ('feature-red','synthetic_cli',1),
 ('mutant-skip-issuer','issuer_rejections',1),
 ('mutant-normalize-slash','issuer_rejections',1),
 ('mutant-require-issuer','issuer_absent_or_exact',1),
 ('mutant-skip-duplicate','issuer_rejections',1),
 ('mutant-skip-unknown','issuer_rejections',1),
 ('mutant-skip-state-with-issuer','issuer_with_wrong_state',1),
]
results=[]
for snapshot,selection,expected in checks:
    args=[runner,'-I','-B','-m','unittest','discover','-s',str(r/snapshot/'tests'),'-v','-k',selection]
    started=time.monotonic()
    p=subprocess.run(args,capture_output=True,text=True,timeout=30)
    output=p.stdout+p.stderr
    log=snapshot+'-'+selection+'.log'
    (r/log).write_text(output)
    row={'snapshot':snapshot,'selection':selection,'command':args,'expected_exit':expected,'actual_exit':p.returncode,'seconds':round(time.monotonic()-started,3),'summary':[line for line in output.splitlines() if line.startswith(('Ran ','OK','FAILED'))],'assertion_failure':'AssertionError:' in output,'runtime_errors':'errors=' in output,'log':log}
    results.append(row)
    (r/'probe-results.json').write_text(json.dumps(results,indent=2)+'\n')
    print(json.dumps(row,sort_keys=True),flush=True)
    if p.returncode!=expected or not row['assertion_failure'] or row['runtime_errors']:
        raise SystemExit('Unexpected result preserved: '+log)
