import hashlib,importlib.util,json,os,shutil,sys
from pathlib import Path
root=Path('/tmp/raggard-resume-05/deps-review/corrected')
source=Path('/tmp/raggard-resume-05/postgres/evaluation/dependencies/postgres_controls/qualify.py')
spec=importlib.util.spec_from_file_location('review_pg',source);m=importlib.util.module_from_spec(spec);sys.modules[spec.name]=m;spec.loader.exec_module(m)
lab=Path('/tmp/raggard-resume-05/pg-lab/review-corrected-file-kinds-01');lab.mkdir(mode=0o700)
native=lab/'native-root';shutil.copytree('/tmp/raggard-resume-02/native-root',native,symlinks=True)
wheels=lab/'artifacts/wheels';wheels.mkdir(parents=True)
for name in ('psycopg-3.3.9-py3-none-any.whl','psycopg_pool-3.3.3-py3-none-any.whl'):shutil.copyfile(Path('/tmp/raggard-resume-02/artifacts/wheels')/name,wheels/name)
fifo=native/'usr/lib/x86_64-linux-gnu/libssl.so.3';os.mkfifo(fifo,0o600)
record={'source_sha256':hashlib.sha256(source.read_bytes()).hexdigest(),'extra_fifo':str(fifo),'candidate_code_executed':False,'server_started':False}
try:
 result=m.verify_inputs(native,source.parents[3]/'docs/phase0/execution/resume-02/native-artifacts.json');record.update(accepted=True,native_member_count=result['native_member_count'])
except Exception as e:record.update(accepted=False,error=type(e).__name__+': '+str(e))
(root/'additional-boundary-result.json').write_text(json.dumps(record,indent=2)+'\n');print(json.dumps(record,indent=2))
