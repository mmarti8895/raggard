import hashlib,json,pathlib
root=pathlib.Path('/home/mars/Desktop/projects/raggard/evaluation/dependencies/postgres_controls')
path=root/'test_index.py'
text=path.read_text()
assert hashlib.sha256(text.encode()).hexdigest()=='390c0f7a78786d8498d63402ae86438f0b68a41b9c5d1f840744ea55a4324f61'
needle="                self.closed=True;events.append(('close',self.pid,self.schema))"
replacement="                if fault=='noop_bootstrap' and self.schema==fifth and not self.asynchronous:return\n                if fault=='noop_runtime' and self.schema==fifth and self.asynchronous:return\n"+needle
assert text.count(needle)==1
namespace={'__file__':str(path),'__name__':'independent_capture'}
exec(compile(text.replace(needle,replacement),str(path),'exec'),namespace)
case=namespace['PublicFlowChecks']()
results=[]
for fault in ('noop_bootstrap','noop_runtime'):
    o=case.exercise(fault)
    results.append({'fault':fault,'error':str(o.error) if o.error else None,'connections':len(o.connections),'fifth_positive':bool(o.result and o.result[-1]['classification']=='positive'),'bootstrap_closed':o.connections[4].closed,'runtime_closed':o.connections[5].closed if len(o.connections)>5 else None})
print(json.dumps(results,indent=2))
