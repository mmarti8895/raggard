"""Inert independent test audit. Never imports selected adapters or starts native code."""
import ast
import contextlib
import copy
import hashlib
import importlib.util
import io
import json
from pathlib import Path
import sys
import unittest

ROOT = Path('/home/mars/Desktop/projects/raggard')
OUT = Path('/tmp/raggard-pg-index-14/test-audit/corrected-scratch')
spec = importlib.util.spec_from_file_location('audit_tests', Path('/tmp/raggard-pg-index-14/runtime/test_index.py'))
t = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = t
spec.loader.exec_module(t)
f = t.f

def run_suite(label):
    log = io.StringIO()
    with contextlib.redirect_stdout(log), contextlib.redirect_stderr(log):
        result = unittest.TextTestRunner(stream=log, verbosity=2).run(unittest.defaultTestLoader.loadTestsFromModule(t))
    (OUT/(label+'.txt')).write_text(log.getvalue())
    return {'tests': result.testsRun, 'failures': len(result.failures), 'errors': len(result.errors), 'successful': result.wasSuccessful()}

report = {'baseline': run_suite('baseline'), 'mutations': {}}
vectors = copy.deepcopy(f.VECTORS)
f.VECTORS['beta'], f.VECTORS['gamma'] = f.VECTORS['gamma'], f.VECTORS['beta']
report['mutations']['swap_beta_gamma_contract_vectors'] = run_suite('mutant-vectors')
f.VECTORS.clear()
f.VECTORS.update(vectors)

source = (ROOT/'evaluation/dependencies/test_postgres_index.py').read_text()
fn = next(node for node in ast.parse(source).body if isinstance(node, ast.FunctionDef) and node.name == 'validate_adverse')
original = f.validate_adverse
function_source = ast.get_source_segment(source, fn)
for clause in (" or frames[-1].get('file')!=selected", " or frames[-1].get('function')!='setup'", "or frames[-1].get('line')!=285 or frames[-1].get('migration')!=2", "or frames[-1].get('index_type')!='flat'"):
    replacement = '' if clause.startswith(' ') else ''
    function_source = function_source.replace(clause, replacement)
exec(compile(function_source, '<inert-audit-provenance-mutant>', 'exec'), f.__dict__)
report['mutations']['remove_all_terminal_frame_provenance_checks'] = run_suite('mutant-provenance')
f.validate_adverse = original

error = {'type':'ValueError', 'message':'Invalid index_type for pgvector: flat', 'frames':[{'file':'/synthetic/site/langgraph/store/postgres/aio.py', 'line':285, 'function':'setup', 'migration':2, 'index_type':'flat'}]}
report['direct_negative_probes'] = {}
for key, bad in [('file','/wrong/aio.py'),('line',286),('function','put'),('migration',1),('index_type','hnsw')]:
    changed = copy.deepcopy(error)
    changed['frames'][-1][key] = bad
    try:
        f.validate_adverse(changed,t.state(adverse=True),[],Path('/synthetic/site'),'rgidx_0123456789ab_ext')
    except ValueError:
        report['direct_negative_probes'][key] = 'rejected'
    else:
        report['direct_negative_probes'][key] = 'accepted'

report['additional_oracle_probes'] = {}
for field, bad in [('dimension',4), ('vector_type_schema','public'), ('store_migrations',[0,1,2])]:
    changed=t.state()
    changed[field]=bad
    try:
        f.validate_state(changed,'flat',False,'rgidx_0123456789ab_ext')
    except ValueError:
        report['additional_oracle_probes'][field]='rejected'
    else:
        report['additional_oracle_probes'][field]='accepted'
changed=t.state('hnsw')
changed['indexes'][0]['opclass_schema']='public'
try:
    f.validate_state(changed,'hnsw',False,'rgidx_0123456789ab_ext')
except ValueError:
    report['additional_oracle_probes']['opclass_schema']='rejected'
else:
    report['additional_oracle_probes']['opclass_schema']='accepted'

# This is generated inert Python at a synthetic filename, not selected adapter code.
synthetic_lines=['def setup():','    v=2','    it="flat"']+['']*281+['    raise ValueError("Invalid index_type for pgvector: flat")']
inert={}
exec(compile('\n'.join(synthetic_lines),'/synthetic/site/langgraph/store/postgres/aio.py','exec'),inert)
try:
    inert['setup']()
except ValueError as exc:
    observed=f.error_record(exc)
    f.validate_adverse(observed,t.state(adverse=True),[],Path('/synthetic/site'),'rgidx_0123456789ab_ext')
    report['synthetic_traceback_extraction']={'terminal_frame':observed['frames'][-1], 'traceback_retained':bool(observed['traceback']), 'validated':True}

configs=[f.configuration(kind,[]) for kind in ('flat','hnsw','flat','hnsw')]
report['fresh_config_objects']=len({id(c) for c in configs})==4 and len({id(c['ann_index_config']) for c in configs})==4 and len({id(c['fields']) for c in configs})==4

receipt = json.loads((ROOT/'docs/phase0/execution/postgres-index-14/source-receipt.json').read_text())
report['source_receipt'] = {name: {'expected':expected, 'actual':hashlib.sha256((ROOT/name).read_bytes()).hexdigest()} for name, expected in receipt['sources'].items()}
site = Path('/tmp/raggard-pg-namespace-04/venv/lib/python3.12/site-packages/langgraph/store/postgres')
report['adapter_byte_hashes'] = {name:hashlib.sha256((site/name).read_bytes()).hexdigest() for name in ('base.py','aio.py','__init__.py')}
report['selected_modules_loaded'] = [name for name in sys.modules if name.split('.')[0] in ('psycopg','psycopg_pool','langgraph','langchain_core')]
(OUT/'results.json').write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps(report,indent=2))
