import hashlib,importlib.util,io,json,pathlib,types,unittest
root=pathlib.Path('/tmp/raggard-pg-asyncflat-21/worker')
path=root/'postgres_controls/test_index.py';source=(root/'test_postgres_index.py').read_text()
assert hashlib.sha256(path.read_bytes()).hexdigest()=='95c03d04729736db9c43eba40efc5cb5ff612f0f47730ac9f7e7b5c7c9d43dea'
assert hashlib.sha256(source.encode()).hexdigest()=='3f3f75fe2cc9da67e7e902fe3910334bbef0683b3ec53f4e6d6e4cbaa7433e3e'
spec=importlib.util.spec_from_file_location('focused_tests',path);tests=importlib.util.module_from_spec(spec);spec.loader.exec_module(tests)
needle="if supplemental and setup_state!=record['bootstrap']['state']:"
assert source.count(needle)==1
fixture=types.ModuleType('inert_mutated_fixture');fixture.__file__=str(root/'test_postgres_index.py')
exec(compile(source.replace(needle,'if False:'),fixture.__file__,'exec'),fixture.__dict__)
tests.f=fixture
stream=io.StringIO();result=unittest.TextTestRunner(stream=stream).run(unittest.defaultTestLoader.loadTestsFromTestCase(tests.PublicFlowChecks))
report={'mutation':'omit_handoff_state_equality','killed':not result.wasSuccessful(),'methods':result.testsRun,'failures':len(result.failures),'errors':len(result.errors),'log':stream.getvalue()}
print(json.dumps(report,indent=2))
assert report['killed'] and report['failures']==1 and report['errors']==0
