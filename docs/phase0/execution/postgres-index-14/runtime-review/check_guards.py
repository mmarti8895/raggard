import hashlib, importlib.util, json, os, socket, sys, tempfile
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

repo=Path('/home/mars/Desktop/projects/raggard')
receipt=json.loads((repo/'docs/phase0/execution/postgres-index-14/source-receipt.json').read_text())
for name,expected in receipt['sources'].items():
    assert hashlib.sha256((repo/name).read_bytes()).hexdigest()==expected,name
source=repo/'evaluation/dependencies/postgres_controls/index.py'
spec=importlib.util.spec_from_file_location('index_independent_guard_review',source)
n=importlib.util.module_from_spec(spec);sys.modules[spec.name]=n;spec.loader.exec_module(n)
assert n.PROFILE_SHA==receipt['sources']['evaluation/dependencies/postgres_controls/index_profile.py']
assert n.FIXTURE_SHA==receipt['sources']['evaluation/dependencies/test_postgres_index.py']
lib=Path('/inert/original/lib');sock=Path('/inert/run/socket')
runtime={**n.CLEAN_ENV,'PSYCOPG_IMPL':'python'}
discovery={**runtime,'LD_LIBRARY_PATH':str(lib)}
observations=[]
with tempfile.TemporaryDirectory(prefix='index-independent-guard-') as tmp:
    output=Path(tmp)/'gcc-output';output.touch()
    positives=[('/sbin/ldconfig',['/sbin/ldconfig','-p'],None,{'LC_ALL':'C','LANG':'C'}),
       ('ld',['ld','-t','-L',str(lib),'-o','/dev/null','-lpq'],None,None),
       ('/usr/bin/objdump',['/usr/bin/objdump','-p','-j','.dynamic',str(lib/'libpq.so')],None,None),
       ('/usr/bin/gcc',['/usr/bin/gcc','-Wl,-t','-o',str(output),'-lpq'],None,{**discovery,'LC_ALL':'C','LANG':'C'})]
    for args in positives:
        g=n.CaseGuard(sock,lib);g('tempfile.mkstemp',(str(output),))
        with patch.dict(os.environ,discovery,clear=True):g('subprocess.Popen',args)
        g.check();observations.append({'positive_template':args[0],'passed':True})
    negatives=[('subprocess.Popen',('/bin/sh',['/bin/sh','-c','true'],None,None)),
      ('subprocess.Popen',('/usr/bin/gcc',['/usr/bin/gcc','-Wl,-t','-o',str(Path(tmp)/'unallocated'),'-lpq'],None,{**discovery,'LC_ALL':'C','LANG':'C'})),
      ('subprocess.Popen',('ld',['ld','-t','-L','/other','-o','/dev/null','-lpq'],None,None)),
      ('subprocess.Popen',('/usr/bin/objdump',['/usr/bin/objdump','-p','-j','.dynamic','/other/libpq.so'],None,None)),
      ('socket.connect',(SimpleNamespace(family=socket.AF_INET6),('::1',5432))),
      ('socket.connect',(SimpleNamespace(family=socket.AF_UNIX),'/other/socket')),
      ('socket.getaddrinfo',('example.invalid',443)),
      ('import',('langchain_openai.chat_models',)),
      ('os.exec',('/bin/true',[],{})),
      ('os.posix_spawn',('/bin/true',[],{})),
      ('ctypes.dlopen',('/other/vector.so',))]
    for event,args in negatives:
        g=n.CaseGuard(sock,lib)
        with patch.dict(os.environ,discovery,clear=True):
            try:g(event,args)
            except ValueError:pass
            else:raise AssertionError(('allowed negative',event,args))
        try:g.check()
        except ValueError:pass
        else:raise AssertionError('caught violation not sticky')
        observations.append({'negative_event':event,'denied_and_sticky':True})
assert not any(k.split('.')[0] in ('psycopg','psycopg_pool','langgraph','langchain_core') for k in sys.modules)
result={'status':'PASS','source_hashes':receipt['sources'],'observations':observations,'scope':'Direct inert audit-event boundary tests; no audit hooks installed, discovery tools executed, selected imports or native loads.'}
Path('/tmp/raggard-pg-index-14/runtime-review/guard-results.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps({'status':'PASS','positive_templates':4,'negative_sticky_cases':11,'sources_match':True}))
