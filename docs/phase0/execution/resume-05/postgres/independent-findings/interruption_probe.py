import json, os, subprocess, time
from pathlib import Path
out=Path('/tmp/raggard-resume-05/deps-review')
lab=Path('/tmp/raggard-resume-05/pg-lab/review-interruption-01')
source='/tmp/raggard-resume-05/postgres/evaluation/dependencies/postgres_controls/qualify.py'
native=Path('/tmp/raggard-resume-02/native-root')
env={'PATH':'/usr/bin:/bin','LANG':'C.UTF-8','LD_LIBRARY_PATH':str(native/'usr/lib/x86_64-linux-gnu')}
command=['/tmp/raggard-resume-02/candidate-venv/bin/python','-I','-B',source,'--native-root',str(native),'--native-manifest','/home/mars/Desktop/projects/raggard/docs/phase0/execution/resume-02/native-artifacts.json','--evidence-dir',str(lab)]
record={'argv':command,'trigger':'SIGTERM after literal first prepared-case evidence; matches timeout default signal','server_started':False}
with (out/'interruption.stdout').open('xb') as stdout,(out/'interruption.stderr').open('xb') as stderr:
 child=subprocess.Popen(command,env=env,stdout=stdout,stderr=stderr,start_new_session=True)
 try:
  deadline=time.monotonic()+15
  while time.monotonic()<deadline and child.poll() is None:
   evidence=lab/'evidence.json'
   if evidence.exists():
    try:d=json.loads(evidence.read_text())
    except json.JSONDecodeError:continue
    if d.get('cases'):
     record['server_started']=True;record['cases_before_signal']=len(d['cases']);break
   time.sleep(.01)
  if record['server_started'] and child.poll() is None:
   child.terminate();record['signal_sent']='SIGTERM'
   try:child.wait(timeout=3)
   except subprocess.TimeoutExpired:child.kill();child.wait(timeout=3)
   time.sleep(.1)
  record['evaluator_exit_code']=child.poll()
  pidfile=lab/'data/postmaster.pid'
  record['pidfile_remains_after_evaluator_exit']=pidfile.exists()
  record['socket_remains_after_evaluator_exit']=(lab/'socket/.s.PGSQL.55433').exists()
  if pidfile.exists():
   lines=pidfile.read_text().splitlines();pid=int(lines[0]);record['owned_pid']=pid;record['data_directory_matches']=lines[1]==str(lab/'data')
   record['owned_server_process_alive']=Path('/proc',str(pid)).exists()
 finally:
  if child.poll() is None:
   child.terminate()
   try:child.wait(timeout=3)
   except subprocess.TimeoutExpired:child.kill();child.wait(timeout=3)
  pidfile=lab/'data/postmaster.pid'
  if pidfile.exists():
   lines=pidfile.read_text().splitlines()
   if lines[1]!=str(lab/'data'):raise RuntimeError('Refusing to stop non-owned data directory')
   stop=subprocess.run([str(native/'usr/lib/postgresql/16/bin/pg_ctl'),'-D',str(lab/'data'),'-m','fast','-w','-t','10','stop'],env=env,capture_output=True,timeout=15)
   (out/'interruption-stop.stdout').write_bytes(stop.stdout);(out/'interruption-stop.stderr').write_bytes(stop.stderr);record['reviewer_owned_cleanup_exit_code']=stop.returncode
  record['final_pidfile_absent']=not pidfile.exists();record['final_socket_absent']=not (lab/'socket/.s.PGSQL.55433').exists()
 (out/'interruption-result.json').write_text(json.dumps(record,indent=2)+'\n')
print(json.dumps(record,indent=2))
