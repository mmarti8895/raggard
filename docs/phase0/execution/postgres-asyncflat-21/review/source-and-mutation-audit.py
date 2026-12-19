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
path=root/'postgres_controls/test_index.py'
spec=importlib.util.spec_from_file_location('independent_tests',path);tests=importlib.util.module_from_spec(spec);spec.loader.exec_module(tests)
original=tests.f;source=(root/'test_postgres_index.py').read_text()
mutants={
 'omit_bootstrap_closed_guard':("if bootstrap['connection_closed'] is not True:raise ValueError('Bootstrap connection did not close')",'pass'),
 'omit_runtime_closed_guard':("if record['connection_closed'] is not True:raise ValueError('Async runtime connection did not close')",'pass'),
 'omit_handoff_state_equality':("if supplemental and setup_state!=record['bootstrap']['state']:",'if False:'),
 'omit_handoff_resolution_identity':("if supplemental and (record['resolution']!=record['bootstrap']['resolution'] or record['extension']!=record['bootstrap']['extension']):",'if False:'),
 'omit_final_table_identity':("if supplemental and any(record['state'][key]!=record['bootstrap']['state'][key] for key in ('tables','store_migrations','vector_migrations')):",'if False:')}
for name,(needle,replacement) in mutants.items():
    assert source.count(needle)==1,name
    fixture=types.ModuleType('inert_mutated_fixture');fixture.__file__=str(root/'test_postgres_index.py')
    exec(compile(source.replace(needle,replacement),fixture.__file__,'exec'),fixture.__dict__)
    tests.f=fixture
    stream=io.StringIO();result=unittest.TextTestRunner(stream=stream).run(unittest.defaultTestLoader.loadTestsFromTestCase(tests.PublicFlowChecks))
    item={'mutation':name,'killed':not result.wasSuccessful(),'methods':result.testsRun,'failures':len(result.failures),'errors':len(result.errors),'log':stream.getvalue()}
    assert item['killed'],name
    report['mutations'].append(item)
tests.f=original
print(json.dumps(report,indent=2))
