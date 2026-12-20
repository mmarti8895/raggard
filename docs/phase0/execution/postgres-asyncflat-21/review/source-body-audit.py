import ast,hashlib,importlib.util,io,json,pathlib,types,unittest
base=pathlib.Path('/home/mars/Desktop/projects/raggard/docs/phase0/execution/postgres-asyncflat-21/baseline-source')
root=pathlib.Path('/tmp/raggard-pg-asyncflat-21/worker')
report={'source_comparison':{},'mutations':[]}
for filename in ('test_postgres_index.py','index.py','test_index_interruption.py'):
    after=root/filename if filename=='test_postgres_index.py' else root/'postgres_controls'/filename
    def functions(path):
        text=path.read_text();tree=ast.parse(text)
        return {n.name:ast.get_source_segment(text,n) for n in tree.body if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef,ast.ClassDef))}
    before_functions=functions(base/filename);after_functions=functions(after)
    report['source_comparison'][filename]={'unchanged':[n for n,v in before_functions.items() if after_functions.get(n)==v],'changed':[n for n,v in before_functions.items() if n in after_functions and after_functions[n]!=v],'added':[n for n in after_functions if n not in before_functions]}
assert report['source_comparison']['index.py']['changed']==['accept_observations']
assert not report['source_comparison']['test_index_interruption.py']['changed']
assert report['source_comparison']['test_postgres_index.py']['changed']==['cases']
assert report['source_comparison']['test_postgres_index.py']['added']==['resolve_case','bootstrap_flat']
print(json.dumps(report,indent=2))
