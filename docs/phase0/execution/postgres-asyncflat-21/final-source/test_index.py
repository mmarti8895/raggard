import asyncio
import copy
from contextlib import contextmanager
import builtins
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import signal
import socket
import subprocess
import sys
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import patch

ROOT = Path(__file__).parent

def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module

n = load('index_under_test', ROOT / 'index.py')
FIXTURE_PATH=ROOT.parent/'test_postgres_index.py'
f = load('index_fixture_under_test', FIXTURE_PATH)
o = load('index_observer_under_test', ROOT / 'test_index_interruption.py')


def state(kind='flat', adverse=False):
    schema = 'rgidx_0123456789ab_sync_' + kind
    return {'schema': schema, 'tables': [
        {'name': name, 'schema': schema, 'oid': i, 'kind': 'r'}
        for i, name in enumerate(('store', 'store_migrations', 'store_vectors', 'vector_migrations'), 100)],
        'dimension': 3, 'vector_type_schema': 'rgidx_0123456789ab_ext',
        'store_migrations': [0,1,2,3], 'vector_migrations': [0,1] if kind=='flat' else [0,1,2],
        'indexes': [] if kind=='flat' else [{'name': 'store_vectors_embedding_idx', 'schema': schema,
             'table_oid': 102, 'method': 'hnsw', 'valid': True, 'ready': True,
             'opclass': 'vector_cosine_ops', 'opclass_schema': 'rgidx_0123456789ab_ext', 'extension_owned': True}],
        'store_rows': [] if adverse else [{'prefix': 'synthetic.index13', 'key': k, 'value': {'text': k}} for k in ('alpha','beta','gamma')],
        'vector_rows': [] if adverse else [{'prefix': 'synthetic.index13','key': k,'field_name':'text','embedding': list(v)} for k,v in (('alpha',(1.,0.,0.)),('beta',(0.,1.,0.)),('gamma',(0.,0.,1.)))]}


class FixtureChecks(unittest.TestCase):
    def test_exact_positive_states(self):
        for kind in ('flat','hnsw'):
            value=state(kind); f.validate_state(value,kind,False,'rgidx_0123456789ab_ext')

    def test_wrong_vectors_field_namespace_and_extra_rows_rejected(self):
        for field, value in [('embedding',[0.,0.,1.]),('field_name','other'),('prefix','other')]:
            sample=state(); sample['vector_rows'][0][field]=value
            with self.assertRaises(ValueError): f.validate_state(sample,'flat',False,'rgidx_0123456789ab_ext')
        sample=state(); sample['vector_rows'].append(dict(sample['vector_rows'][0]))
        with self.assertRaises(ValueError): f.validate_state(sample,'flat',False,'rgidx_0123456789ab_ext')

    def test_bad_hnsw_and_schema_fallback_rejected(self):
        for field,value in [('valid',False),('ready',False),('method','btree'),('extension_owned',False),('table_oid',999),('schema','public'),('opclass','vector_l2_ops')]:
            sample=state('hnsw');sample['indexes'][0][field]=value
            with self.assertRaises(ValueError):f.validate_state(sample,'hnsw',False,'rgidx_0123456789ab_ext')
        sample=state(); sample['tables'][0]['schema']='public'
        with self.assertRaises(ValueError):f.validate_state(sample,'flat',False,'rgidx_0123456789ab_ext')

    def test_flat_rejects_ann_and_migration_two(self):
        sample=state();sample['indexes']=[{'method':'ivfflat'}]
        with self.assertRaises(ValueError):f.validate_state(sample,'flat',False,'rgidx_0123456789ab_ext')
        sample=state();sample['vector_migrations']=[0,1,2]
        with self.assertRaises(ValueError):f.validate_state(sample,'flat',False,'rgidx_0123456789ab_ext')

    def test_adverse_requires_exact_trace_and_observed_zero_state(self):
        error={'type':'ValueError','message':'Invalid index_type for pgvector: flat',
          'frames':[{'file':'/synthetic/site/langgraph/store/postgres/aio.py','line':285,'function':'setup', 'migration':2,'index_type':'flat'}]}
        f.validate_adverse(error,state(adverse=True),[],Path('/synthetic/site'),'rgidx_0123456789ab_ext')
        for changed in ({'type':'RuntimeError'},{'message':'Invalid index_type for pgvector: flat extra'}, {'frames':[]}):
            bad={**error,**changed}
            with self.assertRaises(ValueError): f.validate_adverse(bad,state(adverse=True),[],Path('/synthetic/site'),'rgidx_0123456789ab_ext')
        with self.assertRaises(ValueError):f.validate_adverse(error,state(),[],Path('/synthetic/site'),'rgidx_0123456789ab_ext')
        with self.assertRaises(ValueError):f.validate_adverse(error,state(adverse=True),[['alpha']],Path('/synthetic/site'),'rgidx_0123456789ab_ext')

    def test_adverse_rejects_each_wrong_terminal_provenance_field(self):
        correct={'file':'/synthetic/site/langgraph/store/postgres/aio.py','line':285,
                 'function':'setup','migration':2,'index_type':'flat'}
        for field,bad_value in [('file','/synthetic/site/forged/aio.py'),('function','other_setup'),
                                ('line',286),('migration',1),('index_type','hnsw')]:
            with self.subTest(field=field):
                error={'type':'ValueError','message':'Invalid index_type for pgvector: flat',
                       'frames':[{**correct,field:bad_value}]}
                with self.assertRaises(ValueError):
                    f.validate_adverse(error,state(adverse=True),[],Path('/synthetic/site'),'rgidx_0123456789ab_ext')

        error={'type':'ValueError','message':'Invalid index_type for pgvector: flat',
               'frames':[correct,{**correct,'file':'/unrelated/terminal.py','function':'caller'}]}
        with self.assertRaises(ValueError):
            f.validate_adverse(error,state(adverse=True),[],Path('/synthetic/site'),'rgidx_0123456789ab_ext')

    def test_adverse_extracts_real_inert_traceback_and_locals(self):
        synthetic='\n'*280+'def setup():\n    v=2\n    it="flat"\n    marker="synthetic-only"\n    raise ValueError("Invalid index_type for pgvector: flat")\n'
        namespace={}
        exec(compile(synthetic,'/synthetic/site/langgraph/store/postgres/aio.py','exec'),namespace)
        try:
            namespace['setup']()
        except ValueError as exc:
            observed=f.error_record(exc)
        else:
            self.fail('Synthetic exception was not raised')
        self.assertEqual(observed['frames'][-1],{'file':'/synthetic/site/langgraph/store/postgres/aio.py',
            'line':285,'function':'setup','migration':2,'index_type':'flat'})
        self.assertEqual(observed['type'],'ValueError')
        self.assertEqual(observed['message'],'Invalid index_type for pgvector: flat')
        self.assertIn('ValueError: Invalid index_type for pgvector: flat',observed['traceback'])
        self.assertIn('line 285, in setup',observed['traceback'])
        f.validate_adverse(observed,state(adverse=True),[],Path('/synthetic/site'),'rgidx_0123456789ab_ext')

    def test_all_four_embeddings_match_independent_literal_oracle(self):
        calls=[];embed=f.local_embed(calls)
        expected={'alpha':[1.,0.,0.],'beta':[0.,1.,0.],'gamma':[0.,0.,1.],'query-nearest':[1.,0.,0.]}
        for text,vector in expected.items():
            with self.subTest(text=text):
                actual=embed([text])
                self.assertEqual(actual,[vector])
                self.assertTrue(all(type(value) is float for value in actual[0]))
        self.assertEqual(calls,[['alpha'],['beta'],['gamma'],['query-nearest']])

    def test_search_checks_full_value_namespace_finite_score(self):
        result=[{'key':'alpha','namespace':['synthetic','index13'],'value':{'text':'alpha'},'score':1.0}]
        f.validate_search(result)
        for field,value in [('score',float('nan')),('value',{'text':'beta'}),('namespace',['victim']),('key','beta')]:
            with self.assertRaises(ValueError):f.validate_search([{**result[0],field:value}])

    def test_embed_is_local_bounded_and_fresh(self):
        calls=[]; embed=f.local_embed(calls)
        first=embed(['alpha']);first[0][0]=9
        self.assertEqual(embed(['alpha']),[[1.,0.,0.]])
        for items in (['unknown'],['alpha']*4,[], 'alpha'):
            with self.assertRaises(ValueError):embed(items)


class PublicFlowChecks(unittest.TestCase):
    def exercise(self,fault=None):
        events=[];saved=[];connections=[];schemas={}
        prefix='rgidx_0123456789ab_';fifth=prefix+'async_flat_sync_bootstrap'
        class Conn:
            asynchronous=False
            def __init__(self):
                self.schema=None;self.writes=0;self.closed=False;self.pid=len(connections)+10;connections.append(self)
                events.append(('connect',self.pid,self.asynchronous))
            @classmethod
            def connect(cls,*args,**kwargs):return cls()
            def close(self):
                if fault=='bootstrap_close' and self.schema==fifth and not self.asynchronous:raise ValueError('injected bootstrap close failure')
                if self.schema==fifth and (fault=='bootstrap_noop_close' and not self.asynchronous or fault=='runtime_noop_close' and self.asynchronous):return
                self.closed=True;events.append(('close',self.pid,self.schema))
        class AsyncConn(Conn):
            asynchronous=True
            @classmethod
            async def connect(cls,*args,**kwargs):return cls()
            async def close(self):super().close()
        class Store:
            def __init__(self,conn,*,index):
                self.conn=conn;self.index=index
                events.append(('construct',conn.pid,conn.schema,type(self).__name__))
            def setup(self):
                events.append(('setup',self.conn.pid,self.conn.schema))
                if fault=='bootstrap_setup' and self.conn.schema==fifth:raise ValueError('injected bootstrap setup failure')
                schemas[self.conn.schema]['setup']=True
            def put(self,namespace,key,value):
                self.assert_config();assert namespace==('synthetic','index13') and value=={'text':key}
                if fault=='runtime_put' and self.conn.schema==fifth:raise ValueError('injected runtime put failure')
                self.index['embed']([value['text']]);self.conn.writes+=1;schemas[self.conn.schema]['writes']+=1
                events.append(('put',self.conn.pid,self.conn.schema,key))
            def assert_config(self):
                assert self.index['dims']==3 and self.index['fields']==['text'] and self.index['distance_type']=='cosine'
                assert self.index['ann_index_config']=={'kind':self.conn.schema.removeprefix(prefix).split('_')[1],'vector_type':'vector'}
            def search(self,namespace,*,query,limit):
                self.index['embed']([query]);assert limit==3
                events.append(('search',self.conn.pid,self.conn.schema))
                return [SimpleNamespace(key='alpha',namespace=('synthetic','index13'),value={'text':'alpha'},score=1.)]
        class AsyncStore(Store):
            async def setup(self):
                super().setup()
                if self.conn.schema.endswith('async_flat'):raise ValueError('Invalid index_type for pgvector: flat')
            async def aput(self,*args):return super().put(*args)
            async def asearch(self,*args,**kwargs):return super().search(*args,**kwargs)
        class SQL:
            def __init__(self,value):self.value=value
            def format(self,*args):return (self.value,args)
        async def query(conn,statement,params=None):
            if isinstance(statement,tuple):
                if statement[0].startswith('CREATE SCHEMA'):
                    schema=statement[1][0];assert schema not in schemas
                    schemas[schema]={'setup':False,'writes':0}
                    events.append(('create_schema',conn.pid,schema))
                elif statement[0].startswith('SET search_path'):
                    conn.schema=statement[1][0];assert conn.schema in schemas
                return []
            events.append(('resolution',conn.pid,conn.schema))
            result={'schema':conn.schema,'vector_oid':5,'expected_oid':5,'search_path':conn.schema+', '+prefix+'ext'}
            if conn.schema==fifth and conn.asynchronous:
                if fault=='schema':result['schema']='public'
                if fault=='search_path':result['search_path']='public'
                if fault=='vector_oid':result.update(vector_oid=9,expected_oid=9)
            return [result]
        async def current_state(conn,schema,sql):
            assert schemas[schema]['setup']
            result=state(schema.removeprefix(prefix).split('_')[1],schemas[schema]['writes']==0);result['schema']=schema
            for row in result['tables']+result['indexes']:row['schema']=schema
            if schema==fifth and conn.asynchronous:
                if fault=='handoff_oid' or fault=='runtime_oid' and conn.writes:
                    result['tables'][0]['oid']=999
                if fault=='handoff_migration':result['vector_migrations']=[0,1,2]
            events.append(('state',conn.pid,schema,schemas[schema]['writes']))
            return result
        async def identity(conn,ctx,sql,stage):
            events.append(('identity',conn.pid,conn.schema,stage))
            pid=conn.pid
            if conn.schema==fifth and stage.startswith('after'):
                if fault=='bootstrap_backend' and not conn.asynchronous or fault=='runtime_backend' and conn.asynchronous:pid+=100
            return {'process':{'pid':pid,'start_ticks':'2','uid':os.getuid(),'ppid':3,'executable':'inert'}}
        async def extension(conn,ctx):
            events.append(('extension',conn.pid,conn.schema))
            return {'extension':{'oid':6 if fault=='extension' and conn.schema==fifth and conn.asynchronous else 5}}
        async def inventory(conn,ctx,completed):
            events.append(('inventory',conn.pid,tuple(completed)))
            assert set(schemas)=={prefix+case for case in completed}
            return [{'schema':schema,'name':table} for schema in schemas for table in f.TABLES]
        error={'type':'ValueError','message':'Invalid index_type for pgvector: flat','frames':[{'file':'/synthetic/site/langgraph/store/postgres/aio.py','line':285,'function':'setup','migration':2,'index_type':'flat'}]}
        ctx={'prefix':prefix,'extension_schema':prefix+'ext','site':'/synthetic/site','dsn':'inert','record':lambda name,value:saved.append(copy.deepcopy(value))}
        caught=None;result=None
        with patch.object(f,'query',query),patch.object(f,'state_of',current_state),patch.object(f,'connection_identity',identity),patch.object(f,'check_extension',extension),patch.object(f,'inventory',inventory),patch.object(f,'error_record',return_value=error):
            try:result=asyncio.run(f.cases(ctx,SimpleNamespace(Connection=Conn,AsyncConnection=AsyncConn),SimpleNamespace(SQL=SQL,Identifier=lambda x:x),None,Store,AsyncStore))
            except ValueError as exc:caught=exc
        return SimpleNamespace(result=result,error=caught,events=events,saved=saved,connections=connections,fifth=fifth)

    def test_original_four_outcomes_and_additive_fifth_public_lifecycle(self):
        observed=self.exercise();self.assertIsNone(observed.error)
        expected=['sync_flat','sync_hnsw','async_flat','async_hnsw','async_flat_sync_bootstrap']
        self.assertEqual([r['case'] for r in observed.result],expected)
        self.assertEqual([r['classification'] for r in observed.result],['positive','positive','dependency_finding','positive','positive'])
        self.assertEqual([c.writes for c in observed.connections],[3,3,0,3,0,3])
        self.assertTrue(all(c.closed for c in observed.connections))
        fifth=observed.result[-1];bootstrap,runtime=observed.connections[-2:]
        self.assertFalse(bootstrap.asynchronous);self.assertTrue(runtime.asynchronous)
        self.assertIs(fifth['bootstrap']['connection_closed'],True)
        self.assertIs(fifth['connection_closed'],True)
        events=observed.events
        self.assertLess(events.index(('close',bootstrap.pid,observed.fifth)),events.index(('connect',runtime.pid,True)))
        self.assertEqual([e for e in events if e[0]=='setup' and e[2]==observed.fifth],[('setup',bootstrap.pid,observed.fifth)])
        for conn in (bootstrap,runtime):
            self.assertEqual(sum(e[0]=='resolution' and e[1]==conn.pid for e in events),1)
            self.assertEqual(sum(e[0]=='extension' and e[1]==conn.pid for e in events),1)
            self.assertEqual(sum(e[0]=='identity' and e[1]==conn.pid for e in events),2)
        self.assertEqual(fifth['bootstrap']['state'],fifth['setup_state'])
        self.assertEqual(fifth['bootstrap']['state']['tables'],fifth['state']['tables'])
        self.assertEqual(fifth['bootstrap']['state']['vector_migrations'],[0,1])
        self.assertEqual(fifth['embedding_calls'],[['alpha'],['beta'],['gamma'],['query-nearest']])
        self.assertEqual(len(fifth['inventory']),20)
        self.assertEqual(fifth['setup_adapter'],'PostgresStore.setup')
        self.assertEqual(fifth['runtime_adapter'],'AsyncPostgresStore.aput/asearch')
        self.assertEqual(fifth['upstream_support'],'unverified')
        self.assertIn('Upstream support unverified',fifth['lifecycle_caveat'])
        self.assertEqual(fifth['lifecycle'],['Connection.connect','PostgresStore.setup','Connection.close','AsyncConnection.connect',
                                           'AsyncPostgresStore.aput:alpha','AsyncPostgresStore.aput:beta','AsyncPostgresStore.aput:gamma',
                                           'AsyncPostgresStore.asearch','AsyncConnection.close'])
        self.assertEqual(observed.saved[-1]['lifecycle'],fifth['lifecycle'])

    def test_handoff_mismatches_fail_closed_and_close_owned_connections(self):
        for fault in ('schema','search_path','vector_oid','extension','handoff_oid','handoff_migration','runtime_oid'):
            with self.subTest(fault=fault):
                observed=self.exercise(fault)
                self.assertIsInstance(observed.error,ValueError)
                self.assertEqual(len(observed.connections),6)
                if fault!='runtime_oid':self.assertEqual(observed.connections[-1].writes,0)
                self.assertTrue(all(c.closed for c in observed.connections))
                self.assertFalse(any(r.get('classification')=='positive' and r['case']=='async_flat_sync_bootstrap' for r in observed.saved))

    def test_bootstrap_runtime_errors_and_backend_changes_close_connections(self):
        for fault,count in [('bootstrap_setup',5),('bootstrap_backend',5),('runtime_put',6),('runtime_backend',6)]:
            with self.subTest(fault=fault):
                observed=self.exercise(fault)
                self.assertIsInstance(observed.error,ValueError)
                self.assertEqual(len(observed.connections),count)
                self.assertTrue(all(c.closed for c in observed.connections))

    def test_failed_sync_close_prevents_async_runtime_open(self):
        observed=self.exercise('bootstrap_close')
        self.assertIsInstance(observed.error,ValueError)
        self.assertEqual(len(observed.connections),5)
        self.assertFalse(observed.connections[-1].asynchronous)
        self.assertFalse(observed.connections[-1].closed)
        self.assertEqual(observed.connections[-1].writes,0)

    def test_noop_close_cannot_open_runtime_or_record_positive(self):
        for fault,count in [('bootstrap_noop_close',5),('runtime_noop_close',6)]:
            with self.subTest(fault=fault):
                observed=self.exercise(fault)
                self.assertIsInstance(observed.error,ValueError)
                self.assertEqual(len(observed.connections),count)
                self.assertFalse(observed.connections[-1].closed)
                self.assertFalse(any(r.get('classification')=='positive' and r['case']=='async_flat_sync_bootstrap' for r in observed.saved))

    def test_entry_requires_all_five_without_waiving_original_finding(self):
        names=['sync_flat','sync_hnsw','async_flat','async_hnsw','async_flat_sync_bootstrap']
        cases=[{'case':name,'classification':'dependency_finding' if name=='async_flat' else 'positive'} for name in names]
        good={'cases':cases,'extension_creation':{'passed':True}}
        n.accept_observations(good)
        for bad in (cases[:-1],cases[1:],list(reversed(cases)),[{**c,'classification':'positive'} for c in cases]):
            with self.assertRaises(ValueError):n.accept_observations({**good,'cases':bad})

class CredentialChecks(unittest.TestCase):
    def inert_context(self):
        run=SimpleNamespace(root=Path('/inert/run'),socket=Path('/inert/run/socket'),data=Path('/inert/run/data'),
            port=55436,database='postgres',role='raggard_eval')
        proof=SimpleNamespace(base=SimpleNamespace(run=run,site=Path('/inert/site'),
            native=SimpleNamespace(inputs=SimpleNamespace(native_root=Path('/inert/original')))),
            combined_root=Path('/inert/prefix'),combined_tree_digest='inert')
        ns=SimpleNamespace(bound_run=lambda run:None,inspect_postmaster=lambda *args:None,
            file_bytes=lambda *args,**kwargs:b'{"pid":99999998}',write_json=lambda *args:None,process_start=lambda pid:'1')
        expected={'host':'/inert/run/socket','port':55436,'dbname':'postgres','user':'raggard_eval',
            'connect_timeout':3,'password':'raggard-synthetic-only'}
        return run,proof,ns,expected

    def test_actual_server_connect_includes_nonempty_synthetic_password(self):
        run,proof,ns,expected=self.inert_context();captured=[]
        observed=('160016',None,'raggard_eval','postgres','/inert/run/data','55436','','off')
        class Connection:
            def __enter__(self):return self
            def __exit__(self,*args):return False
            def execute(self,query):return SimpleNamespace(fetchone=lambda:observed)
        def connect(**kwargs):captured.append(kwargs);return Connection()
        with patch.dict(sys.modules,{'psycopg':SimpleNamespace(connect=connect)}),patch.object(Path,'lstat',return_value=SimpleNamespace(st_mode=0o140700)),patch.object(Path,'read_text',return_value=''):
            self.assertEqual(n.server_identity(proof,ns,{'pid':99999998}),observed)
        self.assertEqual(captured,[{**expected,'autocommit':True}])

    def test_actual_case_child_dsn_includes_nonempty_synthetic_password(self):
        run,proof,ns,expected=self.inert_context();captured=[];contexts=[]
        def make_conninfo(**kwargs):captured.append(kwargs);return 'inert synthetic DSN'
        result={'cases':[{'case':case,'classification':'dependency_finding' if case=='async_flat' else 'positive'} for case in n.CASES],
                'extension_creation':{'passed':True}}
        def fixture_run(context):contexts.append(context);return result
        with patch.dict(sys.modules,{'psycopg':SimpleNamespace(),'psycopg.conninfo':SimpleNamespace(make_conninfo=make_conninfo)}),patch.object(n,'verify_entry',return_value=(proof,ns,None)),patch.object(sys,'addaudithook'),patch.object(n,'activate_client',return_value=(None,SimpleNamespace(check=lambda:None),{})),patch.object(n,'server_identity',return_value=()),patch.object(n.CaseGuard,'initialize_probe'),patch.object(n,'checked_module',return_value=SimpleNamespace(run=fixture_run)):
            self.assertEqual(n.run_cases(run.root),0)
        self.assertEqual(captured,[expected])
        self.assertEqual(contexts[0]['dsn'],'inert synthetic DSN')

class BoundaryChecks(unittest.TestCase):
    def test_checked_source_graph_finishes_before_activation(self):
        events=[]
        profile=SimpleNamespace(verify_index=lambda path:(events.append('proof') or ('proof','namespace')))
        with patch.object(n,'clean_host',side_effect=lambda:events.append('host')),patch.object(n,'checked_module',side_effect=lambda *args:events.append('profile-pin') or profile),patch.object(n,'checked_bytes',side_effect=lambda *args:events.append('fixture-pin')):
            self.assertEqual(n.verify_entry(Path('/inert')),('proof','namespace',profile))
        self.assertEqual(events,['host','profile-pin','proof','fixture-pin'])

    def test_fixture_pin_failure_prevents_client_activation(self):
        profile=SimpleNamespace(verify_index=lambda path:('proof','namespace'))
        with patch.object(n,'clean_host'),patch.object(n,'checked_module',return_value=profile),patch.object(n,'checked_bytes',side_effect=ValueError('fixture changed')),patch.object(n,'activate_client',side_effect=AssertionError('activated')):
            with self.assertRaises(ValueError):n.run_cases(Path('/inert'))

    def test_changed_source_rejected_before_import(self):
        with tempfile.TemporaryDirectory() as temp:
            p=Path(temp)/'bad.py';p.write_text('raise AssertionError("import ran")')
            with self.assertRaises(ValueError):n.checked_module(p,'0'*64,'bad')

    def test_preflight_never_activates(self):
        proof=SimpleNamespace(combined_tree_digest='digest',base=SimpleNamespace(namespace_proof={}))
        with patch.object(n,'verify_entry',return_value=(proof,SimpleNamespace(),SimpleNamespace())),patch.object(n,'activate_client',side_effect=AssertionError('activation')):
            self.assertEqual(n.preflight(Path('/synthetic')),0)

    def test_proof_failure_never_activates_or_launches(self):
        with patch.object(n,'verify_entry',side_effect=ValueError('proof')),patch.object(n,'activate_client',side_effect=AssertionError('activation')):
            with self.assertRaises(ValueError):n.qualify(Path('/synthetic'))

    def test_library_map_exact_identity_and_no_jit(self):
        path=Path('/synthetic/vector.so');info=SimpleNamespace(st_ino=123,st_dev=os.makedev(8,1))
        good='1000-2000 r-xp 0000 08:01 123 /synthetic/vector.so'
        self.assertEqual(n.validate_library_maps(good,path,info),[good])
        for text in (good+' (deleted)',good.replace('123','999'),good.replace('08:01','08:02'),good.replace('/synthetic','/wrong'),good+'\n2000-3000 r-xp 0 08:01 44 /lib/libLLVM.so'):
            with self.assertRaises(ValueError): n.validate_library_maps(text,path,info)

    def test_backend_binding_rejects_pid_reuse_parent_executable_uid(self):
        expected={'pid':10,'start_ticks':'2','ppid':9,'executable':'/prefix/postgres','uid':os.getuid()}
        n.validate_backend_identity(expected,expected,{'pid':9},Path('/prefix/postgres'))
        for key,value in [('pid',11),('start_ticks','3'),('ppid',7),('executable','/wrong/postgres'),('uid',os.getuid()+1)]:
            with self.assertRaises(ValueError): n.validate_backend_identity({**expected,key:value},expected,{'pid':9},Path('/prefix/postgres'))

    def test_guard_denials_remain_sticky(self):
        for event,args in [('socket.connect',(SimpleNamespace(family=socket.AF_INET),('127.0.0.1',1))),('socket.getaddrinfo',('host',1)),('subprocess.Popen',('/bin/sh',['/bin/sh'],None,None)),('import',('openai',)),('os.system',('true',))]:
            guard=n.CaseGuard(Path('/owned/socket'),Path('/original/lib'))
            with self.assertRaises(ValueError):guard(event,args)
            with self.assertRaises(ValueError):guard.check()

    def test_guard_exact_owned_unix_and_discovery_allowances(self):
        guard=n.CaseGuard(Path('/owned/socket'),Path('/original/lib'))
        guard('socket.connect',(SimpleNamespace(family=socket.AF_UNIX),'/owned/socket/.s.PGSQL.55436'))
        guard('subprocess.Popen',('/sbin/ldconfig',['/sbin/ldconfig','-p'],None,{'LC_ALL':'C','LANG':'C'}))
        guard.check()
        with self.assertRaises(ValueError):guard('socket.connect',(SimpleNamespace(family=socket.AF_UNIX),'/other/socket'))

    def test_qualification_never_accepts_cleanup_or_partial_classifications(self):
        good={'cases':[{'case':case,'classification':'dependency_finding' if case=='async_flat' else 'positive'} for case in n.CASES], 'extension_creation':{'passed':True}}
        n.accept_observations(good)
        for change in ({'cases':good['cases'][:3]},{'extension_creation':{'passed':False}},{'cases':[{**c,'classification':'positive'} for c in good['cases']]}):
            with self.assertRaises(ValueError):n.accept_observations({**good,**change})
        for c in ({'forced_kill':True},{'cleanup_error':{}},{'process_group_alive':True}):
            with self.assertRaises(ValueError):n.check_command_cleanup(c)

    def test_signal_requires_verified_extension_loaded_and_clean_shutdown(self):
        good={key:True for key in o.REQUIRED_TRUE}
        good.update(signal_number=signal.SIGTERM,exit_code=128+signal.SIGTERM,parent_status='interrupted',interruption_signal=signal.SIGTERM,forced_kill=False,fallback_cleanup=False)
        self.assertTrue(o.acceptable(good))
        for key in o.REQUIRED_TRUE:
            self.assertFalse(o.acceptable({**good,key:False}))
        for key in ('forced_kill','fallback_cleanup'):
            self.assertFalse(o.acceptable({**good,key:True}))

class LifecycleChecks(unittest.TestCase):
    def fake(self, root, mode):
        run=SimpleNamespace(root=root/'run',data=root/'run/data',socket=root/'run/socket',port=55436,role='raggard_eval',database='postgres')
        base=SimpleNamespace(run=run,namespace_proof={})
        proof=SimpleNamespace(base=base,combined_root=root/'prefix',combined_tree_digest='inert')
        records={};events=[]
        class Interrupted(Exception):
            def __init__(self,signum):self.signum=signum
        def write(path,value):records[path.name]=copy.deepcopy(value);path.write_text(json.dumps(value))
        def supervisor(command,env,directory,name,timeout,on_started=None):
            events.append(name)
            if name=='init':run.data.mkdir()
            if name=='start' and mode=='early_interrupt':raise Interrupted(signal.SIGTERM)
            if name=='start':(run.data/'postmaster.pid').write_text('inert')
            if name=='stop' and mode!='stop_error':(run.data/'postmaster.pid').unlink(missing_ok=True)
            if name=='stop' and mode=='stop_error':raise ValueError('stop failed')
            if name=='matrix':
                result={'cases':[{'case':c,'classification':'dependency_finding' if c=='async_flat' else 'positive'} for c in n.CASES],'extension_creation':{'passed':True}}
                (directory/'matrix.stdout').write_text('INDEX_RESULT_JSON '+json.dumps(result)+'\n')
            return {'stdout':name+'.stdout','forced_kill':mode=='forced_kill' and name=='matrix','process_group_alive':mode=='survivor' and name=='matrix','pid':99999999,'exit_code':0,'timed_out':False,'output_limited':False,'interruption_signal':None}
        def reconcile(*args):
            events.append('reconcile');(run.data/'postmaster.pid').unlink(missing_ok=True)
            return {'remaining':[],'quiescent':True}
        ns=SimpleNamespace(safe_path=lambda p:p,resource_limits=lambda:([],100),OUTPUT_LIMIT=65536,
            interrupt=lambda *args:None,supervise=supervisor,successful_command=lambda r:None,
            inspect_postmaster=lambda *args:{'pid':99999998},write_json=write,process_start=lambda p:'1',
            file_bytes=lambda p,**kw:p.read_bytes(),reconcile_startup=reconcile,group_exists=lambda p:False,
            owned_processes=lambda *args:[],RunInterrupted=Interrupted)
        profile=SimpleNamespace(index_native_environment=lambda p:dict(n.CLEAN_ENV))
        return run,proof,ns,profile,records,events

    def exercise(self,mode):
        with tempfile.TemporaryDirectory() as temp:
            run,proof,ns,profile,records,events=self.fake(Path(temp),mode)
            with patch.object(n,'verify_entry',return_value=(proof,ns,profile)),patch.object(n,'activate_client',return_value=(None,SimpleNamespace(check=lambda:None),{})),patch.object(n,'server_identity',return_value=()):
                result=n.qualify(run.root)
            return result,records['evidence.json'],events

    def test_positive_inert_lifecycle_reaches_and_cleans_child(self):
        code,report,events=self.exercise('positive')
        self.assertEqual(code,0);self.assertEqual(events,['init','start','matrix','stop'])
        self.assertTrue(all(report['shutdown'].values()))

    def test_early_interrupt_reconciles_without_pidfile(self):
        code,report,events=self.exercise('early_interrupt')
        self.assertEqual(code,128+signal.SIGTERM);self.assertIn('reconcile',events)

    def test_forced_kill_and_surviving_case_group_cannot_pass(self):
        for mode in ('forced_kill','survivor'):
            code,report,events=self.exercise(mode)
            self.assertEqual(code,2);self.assertIn('stop',events)

    def test_stop_error_still_reconciles_owned_processes_and_is_fatal(self):
        code,report,events=self.exercise('stop_error')
        self.assertEqual(code,2);self.assertIn('reconcile',events)
        self.assertIn('cleanup_error',report)

    def test_connection_identity_cannot_rebind_between_before_and_after(self):
        before={'pid':10,'start_ticks':'2','ppid':9,'executable':'/prefix/postgres','uid':os.getuid()}
        after={**before,'pid':11}
        with self.assertRaises(ValueError):f.validate_connection_continuity(before,after)


class BindDiagnosticChecks(unittest.TestCase):
    def guard(self):
        return n.CaseGuard(Path('/owned/socket'),Path('/original/lib'),Path('/synthetic/site'))

    def denied(self,guard,args):
        with self.assertRaisesRegex(ValueError,'Forbidden case action: socket.bind'):
            guard('socket.bind',args)
        with self.assertRaisesRegex(ValueError,'attempts remain fatal'):guard.check()

    def test_real_audit_hook_denies_bind_without_creating_listener(self):
        code = """
import importlib.util,json,pathlib,socket,sys
spec=importlib.util.spec_from_file_location('guard_module',sys.argv[1])
n=importlib.util.module_from_spec(spec);spec.loader.exec_module(n)
g=n.CaseGuard(pathlib.Path('/owned'),pathlib.Path('/original'))
with socket.socket(socket.AF_INET,socket.SOCK_STREAM) as sock:
    sys.addaudithook(g)
    try:sock.bind(('127.0.0.1',0))
    except ValueError:pass
    else:raise AssertionError('bind permitted')
    assert sock.getsockname()==('0.0.0.0',0)
try:sys.audit('socket.bind',object(),('/secret/path',12345))
except ValueError:pass
else:raise AssertionError('synthetic event permitted')
try:g.check()
except ValueError:pass
else:raise AssertionError('failure was not sticky')
print(json.dumps(g.audit_record()))
"""
        result=subprocess.run(['/usr/bin/python3.12','-I','-B','-S','-c',code,str(ROOT/'index.py')],capture_output=True,text=True,env=n.CLEAN_ENV,timeout=10)
        self.assertEqual(result.returncode,0,result.stderr)
        record=json.loads(result.stdout)
        self.assertEqual(record['violations'],['socket.bind','socket.bind'])
        self.assertEqual(record['bind_events'][0]['family'],'AF_INET')
        self.assertEqual(record['bind_events'][0]['address'],'127.0.0.1')
        self.assertIs(record['bind_events'][0]['port_zero'],True)
        self.assertNotIn('/secret/path',result.stdout)

    def test_addresses_are_classified_without_raw_addresses_or_ports(self):
        for family,address,label,zero in (
            (socket.AF_INET,('127.0.0.1',0),'127.0.0.1',True),
            (socket.AF_INET,('0.0.0.0',12345),'any',False),
            (socket.AF_INET,('192.0.2.88',23456),'other',False),
            (socket.AF_INET6,('::1',0,0,0),'::1',True),
            (socket.AF_INET6,('::',0),'any',True),
            (socket.AF_UNIX,'/private/credential.sock','other',None)):
            with self.subTest(family=family,address=address),socket.socket(family) as sock:
                guard=self.guard();self.denied(guard,(sock,address))
                record=guard.audit_record()['bind_events'][0]
                self.assertEqual(record['family'],family.name)
                self.assertEqual(record['address'],label)
                self.assertIs(record['port_zero'],zero)
                encoded=json.dumps(guard.audit_record())
                for secret in ('192.0.2.88','12345','23456','/private/credential.sock'):
                    self.assertNotIn(secret,encoded)

    def test_hostile_arguments_never_invoke_properties_or_stringification(self):
        calls=[]
        class Hostile:
            @property
            def family(self):calls.append('family');raise AssertionError('accessed')
            def __str__(self):calls.append('str');raise AssertionError('converted')
            def __repr__(self):calls.append('repr');raise AssertionError('converted')
            def __eq__(self,other):calls.append('eq');raise AssertionError('compared')
            def __len__(self):calls.append('len');raise AssertionError('measured')
            def __getitem__(self,item):calls.append('getitem');raise AssertionError('indexed')
        bad=Hostile()
        for args in (bad,(bad,bad),(),(bad,), (bad,(bad,bad))):
            guard=self.guard();self.denied(guard,args)
            record=guard.audit_record()['bind_events'][0]
            self.assertEqual(record['family'],'unknown')
            self.assertEqual(record['address'],'other')
            self.assertIsNone(record['port_zero'])
        with socket.socket() as sock:
            guard=self.guard();self.denied(guard,(sock,(bad,bad)))
        self.assertEqual(calls,[])

    def test_socket_subclass_cannot_supply_a_fake_family_property(self):
        class FakeSocket(socket.socket):
            @property
            def family(self):raise AssertionError('subclass property accessed')
        sock=FakeSocket.__new__(FakeSocket)
        guard=self.guard();self.denied(guard,(sock,('127.0.0.1',0)))
        self.assertEqual(guard.audit_record()['bind_events'][0]['family'],'unknown')

    def test_known_source_frame_is_sanitized_and_unknown_filename_is_redacted(self):
        guard=self.guard();namespace={'guard':guard}
        source='def _has_ipv6():\n    secret="synthetic-password-must-not-appear"\n    guard("socket.bind",(None,("::1",0)))\n_has_ipv6()'
        with self.assertRaises(ValueError):
            exec(compile(source,'/synthetic/site/urllib3/util/connection.py','exec'),namespace)
        frames=guard.audit_record()['bind_events'][0]['frames']
        self.assertIn({'file':'site/urllib3/util/connection.py','line':3,'function':'_has_ipv6'},frames)
        guard=self.guard();namespace={'guard':guard}
        with self.assertRaises(ValueError):
            exec(compile(source.replace('_has_ipv6','secret_function'),'/synthetic/site/private/synthetic-password-must-not-appear.py','exec'),namespace)
        text=json.dumps(guard.audit_record())
        self.assertNotIn('synthetic-password-must-not-appear',text)
        self.assertNotIn('secret_function',text)
        self.assertNotIn('/synthetic',text)

    def test_bind_event_and_frame_caps_report_overflow(self):
        guard=self.guard()
        def recurse(depth):
            if depth:return recurse(depth-1)
            self.denied(guard,(None,('secret-host',34567)))
        for _ in range(7):recurse(30)
        audit=guard.audit_record()
        self.assertEqual(len(audit['bind_events']),4)
        self.assertIs(audit['bind_events_overflow'],True)
        self.assertEqual(audit['violations'],['socket.bind']*7)
        for event in audit['bind_events']:
            self.assertEqual(len(event['frames']),16)
            self.assertIs(event['frames_overflow'],True)

    def test_recorder_failure_preserves_denial_and_sticky_violation(self):
        guard=self.guard()
        with patch.object(guard,'record_bind',side_effect=KeyboardInterrupt('sensitive error')):
            self.denied(guard,(None,('secret-host',34567)))
        self.assertIs(guard.audit_record()['bind_capture_failed'],True)
        self.assertNotIn('sensitive error',json.dumps(guard.audit_record()))


class AuditPersistenceChecks(unittest.TestCase):
    def exercise(self,stage,write_failure=False,bootstrap_failure=False,bind_attempt=True):
        run,proof,ns,_=CredentialChecks().inert_context();records={};guards=[];checks=[]
        original=n.CaseGuard
        def capture(*args):
            guard=original(*args);guards.append(guard)
            check=guard.check
            def checked():checks.append('guard');return check()
            guard.check=checked
            return guard
        def bind():
            if not bind_attempt:return
            try:guards[0]('socket.bind',(None,('sensitive-host',65432)))
            except ValueError:pass
        def activate(*args):
            if stage=='activate':bind();raise RuntimeError('early')
            return None,SimpleNamespace(check=bootstrap_check),{}
        def bootstrap_check():
            checks.append('bootstrap')
            if bootstrap_failure:bind();raise RuntimeError('bootstrap failed')
        def identity(*args):
            if stage=='server':bind();raise RuntimeError('server failed')
            return ()
        def fixture(*args):
            if stage=='import':bind();raise RuntimeError('import failed')
            return SimpleNamespace(run=fixture_run)
        def fixture_run(ctx):
            if stage=='run':bind();raise RuntimeError('run failed')
            if stage=='sticky':bind()
            return {'cases':[{'case':case,'classification':'dependency_finding' if case=='async_flat' else 'positive'} for case in n.CASES],'extension_creation':{'passed':True}}
        def write(path,value):
            if path.name=='cases-result.json' and stage=='result':bind();raise RuntimeError('result failed')
            if path.name=='audit.json' and write_failure:raise OSError('write failed')
            records[path.name]=copy.deepcopy(value)
        ns.write_json=write
        with patch.dict(sys.modules,{'psycopg':SimpleNamespace(),'psycopg.conninfo':SimpleNamespace(make_conninfo=lambda **kwargs:'inert')}),patch.object(n,'verify_entry',return_value=(proof,ns,None)),patch.object(sys,'addaudithook'),patch.object(n,'CaseGuard',side_effect=capture),patch.object(n,'activate_client',side_effect=activate),patch.object(n,'server_identity',side_effect=identity),patch.object(original,'initialize_probe'),patch.object(n,'checked_module',side_effect=fixture):
            with self.assertRaisesRegex(ValueError if bind_attempt else RuntimeError,'attempts remain fatal' if bind_attempt else 'early|failed'):
                n.run_cases(run.root)
        return records,checks

    def test_early_late_and_caught_failures_persist_separate_audit(self):
        for stage,label in (('activate','activation'),('server','server_identity'),('import','fixture_import'),('run','fixture_run'),('sticky','fixture_run'),('result','result')):
            with self.subTest(stage=stage):
                records,checks=self.exercise(stage)
                self.assertIn('audit.json',records)
                self.assertEqual(records['audit.json']['violations'],['socket.bind'])
                self.assertEqual(records['audit.json']['bind_events'][0]['stage'],label)
                self.assertIn('guard',checks)

    def test_failures_without_bind_attempt_still_persist_audit(self):
        for stage in ('activate','server','import','run','result'):
            with self.subTest(stage=stage):
                records,checks=self.exercise(stage,bind_attempt=False)
                self.assertEqual(records['audit.json']['violations'],[])
                self.assertEqual(records['audit.json']['bind_events'],[])
                self.assertIn('guard',checks)

    def test_diagnostic_write_failure_cannot_skip_guard_check(self):
        _,checks=self.exercise('sticky',write_failure=True)
        self.assertEqual(checks,['bootstrap','guard'])

    def test_bootstrap_check_failure_cannot_skip_audit_or_guard_check(self):
        records,checks=self.exercise('none',bootstrap_failure=True)
        self.assertEqual(checks,['bootstrap','guard'])
        self.assertEqual(records['audit.json']['violations'],['socket.bind'])
        self.assertEqual(records['audit.json']['bind_events'][0]['stage'],'final_checks')



class ProbeInitializerChecks(unittest.TestCase):
    @contextmanager
    def package(self, action=None, tail=None):
        with tempfile.TemporaryDirectory() as directory:
            environment=Path(directory)/'environment';site=environment/'lib/python3.12/site-packages'
            target=site/'urllib3/util/connection.py';target.parent.mkdir(parents=True)
            (site/'urllib3/__init__.py').write_text('')
            (target.parent/'__init__.py').write_text('')
            lines=['']*137
            lines[0]='import socket; from builtins import _raggard_test_guard as guard'
            lines[113]='def _has_ipv6(host):'
            lines[114]='    sock=socket.socket(socket.AF_INET6)'
            lines[115]='    try:'
            lines[126]='        '+(action or 'guard("socket.bind", (sock, (host, 0)))')
            lines[127]='        return True'
            lines[128]='    except ValueError:'
            lines[129]='        return False'
            lines[130]='    finally:'
            lines[131]='        sock.close()'
            lines[136]='HAS_IPV6=_has_ipv6("::1")'
            if tail:lines.append(tail)
            target.write_text('\n'.join(lines)+'\n')
            members=[]
            for path in sorted(site.rglob('*')):
                item={'path':str(path.relative_to(environment)),'type':'directory' if path.is_dir() else 'regular'}
                if path.is_file():item['sha256']=hashlib.sha256(path.read_bytes()).hexdigest()
                members.append(item)
            snapshot=Path(directory)/'snapshot.json'
            snapshot.write_text(json.dumps({'environment':str(environment),'site':str(site),'members':members}))
            base=SimpleNamespace(environment=environment,site=site,manifest={'snapshot':{
                'path':str(snapshot),'sha256':hashlib.sha256(snapshot.read_bytes()).hexdigest()}})
            proof=SimpleNamespace(base=base)
            guard=n.CaseGuard(Path('/owned'),Path('/original'),site);guard.stage='activation'
            originals={key:value for key,value in sys.modules.items() if key=='urllib3' or key.startswith('urllib3.')}
            for key in originals:del sys.modules[key]
            try:
                with patch.object(sys,'path',[str(site),*sys.path]),patch.object(sys,'dont_write_bytecode',True),patch.object(builtins,'_raggard_test_guard',guard,create=True),patch.object(n,'PROBE_SHA',hashlib.sha256(target.read_bytes()).hexdigest(),create=True):
                    yield guard,proof,target
            finally:
                for key in list(sys.modules):
                    if key=='urllib3' or key.startswith('urllib3.'):del sys.modules[key]
                sys.modules.update(originals)

    def assert_failed(self,guard):
        self.assertEqual(guard.probe_state,'FAILED')
        with self.assertRaisesRegex(ValueError,'attempts remain fatal'):guard.check()
        self.assertIsNone(guard.audit_record()['probe_initialization']['disposition'])

    def test_expected_denial_keeps_raw_violation_and_explicit_receipt(self):
        with self.package() as (guard,proof,target):
            guard.initialize_probe(proof)
            guard.check()
            record=guard.audit_record()
            self.assertEqual(record['violations'],['socket.bind'])
            self.assertEqual(record['probe_initialization'],{
                'state':'COMPLETE','disposition':'expected_denied','module':'urllib3.util.connection',
                'source':'site/urllib3/util/connection.py','source_sha256':n.PROBE_SHA,
                'has_ipv6':False,'bind_event_index':0})
            event=record['bind_events'][0]
            self.assertEqual(event['stage'],'probe_initialization')
            self.assertEqual(event['frames'][:2],[
                {'file':'site/urllib3/util/connection.py','line':127,'function':'_has_ipv6'},
                {'file':'site/urllib3/util/connection.py','line':137,'function':'<module>'}])
            self.assertEqual(guard.stage,'activation')

    def test_missing_or_additional_probe_never_qualifies(self):
        for action,tail in [('pass',None),(None,'HAS_IPV6=_has_ipv6("::1")')]:
            with self.subTest(action=action,tail=tail),self.package(action,tail) as (guard,proof,target):
                with self.assertRaises(ValueError):guard.initialize_probe(proof)
                self.assert_failed(guard)
                self.assertEqual(len(guard.violations),0 if action else 2)

    def test_wrong_address_port_family_shape_and_socket_subclass_reject(self):
        actions=[
            'guard("socket.bind", (sock, ("127.0.0.1", 0)))',
            'guard("socket.bind", (sock, (host, 1)))',
            'guard("socket.bind", (sock, (host, False)))',
            'guard("socket.bind", (sock, (host, 0, 0, 0)))',
            'guard("socket.bind", (sock, [host, 0]))',
            'guard("socket.bind", (None, (host, 0)))',
            'sock.close(); sock=socket.socket(socket.AF_INET); guard("socket.bind", (sock, (host, 0)))',
            'sock.close(); sock=type("Subclass", (socket.socket,), {})(socket.AF_INET6); guard("socket.bind", (sock, (host, 0)))',
        ]
        for action in actions:
            with self.subTest(action=action),self.package(action) as (guard,proof,target):
                with self.assertRaises(ValueError):guard.initialize_probe(proof)
                self.assert_failed(guard)
                self.assertEqual(guard.violations,['socket.bind'])

    def test_wrong_or_missing_required_frames_reject(self):
        changes=[(position,field,value) for position in (0,1) for field,value in
                 [('line',126),('function','forged'),('file','<unknown>')]]+[(None,None,None)]
        for position,field,value in changes:
            with self.subTest(field=field,position=position),self.package() as (guard,proof,target):
                real_import=n.importlib.import_module
                def altered(name):
                    module=real_import(name)
                    self.assertTrue(guard.matching_probe())
                    if position is None:guard.bind_events[0]['frames']=guard.bind_events[0]['frames'][:1]
                    else:guard.bind_events[0]['frames'][position][field]=value
                    return module
                with patch.object(n.importlib,'import_module',side_effect=altered):
                    with self.assertRaises(ValueError):guard.initialize_probe(proof)
                self.assert_failed(guard)

    def test_outer_frame_truncation_is_explicit_and_not_a_provenance_claim(self):
        with self.package() as (guard,proof,target):
            def recurse(depth):
                if depth:return recurse(depth-1)
                return guard.initialize_probe(proof)
            recurse(25);guard.check()
            self.assertIs(guard.bind_events[0]['frames_overflow'],True)
            self.assertEqual(len(guard.bind_events[0]['frames']),16)

    def test_capture_failure_or_event_overflow_reject(self):
        with self.package() as (guard,proof,target):
            with patch.object(guard,'record_bind',side_effect=RuntimeError('capture failed')):
                with self.assertRaises(ValueError):guard.initialize_probe(proof)
            self.assert_failed(guard)
            self.assertEqual(guard.violations,['socket.bind'])
        with self.package() as (guard,proof,target):
            real_import=n.importlib.import_module
            def overflow(name):
                module=real_import(name)
                self.assertTrue(guard.matching_probe())
                guard.bind_events_overflow=True
                return module
            with patch.object(n.importlib,'import_module',side_effect=overflow):
                with self.assertRaises(ValueError):guard.initialize_probe(proof)
            self.assert_failed(guard)

    def test_preloaded_target_parent_and_prior_violation_reject_before_import(self):
        for name in ('urllib3','urllib3.util','urllib3.util.connection',None):
            with self.subTest(name=name),self.package() as (guard,proof,target):
                if name:sys.modules[name]=SimpleNamespace()
                else:
                    with self.assertRaises(ValueError):guard('socket.getaddrinfo',())
                with patch.object(n.importlib,'import_module',side_effect=AssertionError('import reached')):
                    with self.assertRaises(ValueError):guard.initialize_probe(proof)
                self.assert_failed(guard)

    def test_repeat_nesting_and_wrong_stage_poison_initializer(self):
        with self.package() as (guard,proof,target):
            guard.initialize_probe(proof)
            with self.assertRaises(ValueError):guard.initialize_probe(proof)
            self.assert_failed(guard)
        with self.package('guard.initialize_probe(guard.test_proof)') as (guard,proof,target):
            guard.test_proof=proof
            with self.assertRaises(ValueError):guard.initialize_probe(proof)
            self.assert_failed(guard)
        for stage in ('unknown','fixture_import','fixture_run','result','final_checks'):
            with self.subTest(stage=stage),self.package() as (guard,proof,target):
                guard.stage=stage
                with self.assertRaises(ValueError):guard.initialize_probe(proof)
                self.assert_failed(guard)

    def test_late_or_other_forbidden_action_remains_fatal(self):
        for event,args in [('socket.bind',(None,('::1',0))),('socket.getaddrinfo',()),
                           ('import',('openai',)),('socket.connect',(None,('example',1))),
                           ('subprocess.Popen',('/bin/sh',['/bin/sh'],None,None))]:
            with self.subTest(event=event),self.package() as (guard,proof,target):
                guard.initialize_probe(proof)
                with self.assertRaises(ValueError):guard(event,args)
                with self.assertRaises(ValueError):guard.check()
                self.assertEqual(guard.violations,['socket.bind',event])
        with self.package('guard("socket.getaddrinfo", ())') as (guard,proof,target):
            with self.assertRaises(ValueError):guard.initialize_probe(proof)
            self.assert_failed(guard)

    def test_failed_import_or_nonfalse_capability_reject(self):
        for tail in ('raise RuntimeError("inert import failure")','HAS_IPV6=True','HAS_IPV6=0','del HAS_IPV6'):
            with self.subTest(tail=tail),self.package(tail=tail) as (guard,proof,target):
                with self.assertRaises((ValueError,RuntimeError)):guard.initialize_probe(proof)
                self.assert_failed(guard)
                self.assertEqual(guard.violations,['socket.bind'])

    def test_changed_source_snapshot_extra_member_and_origin_reject(self):
        for mode in ('source','snapshot','extra','during_import','origin','loader','closure_source'):
            with self.subTest(mode=mode),self.package() as (guard,proof,target):
                real_import=n.importlib.import_module
                def import_changed(name):
                    module=real_import(name)
                    if mode=='during_import':target.write_text(target.read_text()+'# changed\n')
                    if mode=='origin':module.__spec__.origin='/forged/connection.py'
                    if mode=='loader':module.__loader__=object()
                    if mode=='closure_source':(target.parent/'__init__.py').write_text('# changed\n')
                    return module
                if mode=='source':target.write_text(target.read_text()+'# changed\n')
                if mode=='snapshot':Path(proof.base.manifest['snapshot']['path']).write_text('{}')
                if mode=='extra':(target.parent/'unexpected.py').write_text('')
                with patch.object(n.importlib,'import_module',side_effect=import_changed):
                    with self.assertRaises(ValueError):guard.initialize_probe(proof)
                self.assert_failed(guard)

    def test_incomplete_initializer_check_is_fatal(self):
        with self.package() as (guard,proof,target):
            guard.probe_state='ACTIVE'
            with self.assertRaises(ValueError):guard.check()

    def test_real_cpython_denial_and_persisted_raw_classification(self):
        # Run an inert generated source in a child because audit hooks cannot be removed.
        with self.package() as (guard,proof,target):
            target.write_text(target.read_text().replace('guard("socket.bind", (sock, (host, 0)))','sock.bind((host, 0))').replace('        return False',"        assert sock.getsockname()==('::',0,0,0); return False"))
            snapshot=Path(proof.base.manifest['snapshot']['path']);data=json.loads(snapshot.read_text())
            digest=hashlib.sha256(target.read_bytes()).hexdigest()
            for member in data['members']:
                if member['path'].endswith('urllib3/util/connection.py'):member['sha256']=digest
            snapshot.write_text(json.dumps(data));snapshot_digest=hashlib.sha256(snapshot.read_bytes()).hexdigest()
            code=r"""
import builtins,hashlib,importlib.util,json,pathlib,socket,sys,types
spec=importlib.util.spec_from_file_location('probe_guard',sys.argv[1])
n=importlib.util.module_from_spec(spec);spec.loader.exec_module(n)
site=pathlib.Path(sys.argv[2]);sys.path.insert(0,str(site));n.PROBE_SHA=sys.argv[5]
g=n.CaseGuard(pathlib.Path('/owned'),pathlib.Path('/original'),site);g.stage='activation'
builtins._raggard_test_guard=g
base=types.SimpleNamespace(site=site,environment=site.parents[2],manifest={'snapshot':{'path':sys.argv[3],'sha256':sys.argv[4]}})
sys.addaudithook(g)
g.initialize_probe(types.SimpleNamespace(base=base));g.check()
assert sys.modules['urllib3.util.connection'].HAS_IPV6 is False
path=pathlib.Path(sys.argv[6]);path.write_text(json.dumps(g.audit_record()))
print(path.read_text())
"""
            receipt=target.parents[5]/'audit.json'
            result=subprocess.run(['/usr/bin/python3.12','-I','-B','-S','-c',code,str(ROOT/'index.py'),str(proof.base.site),str(snapshot),snapshot_digest,digest,str(receipt)],capture_output=True,text=True,env=n.CLEAN_ENV,timeout=10)
            self.assertEqual(result.returncode,0,result.stderr)
            record=json.loads(receipt.read_text())
            self.assertEqual(record['violations'],['socket.bind'])
            self.assertEqual(record['probe_initialization']['disposition'],'expected_denied')
            self.assertIs(record['probe_initialization']['has_ipv6'],False)
            self.assertEqual(record['bind_events'][0]['family'],'AF_INET6')

    def test_case_flow_persists_initial_receipt_before_fixture_and_final_receipt(self):
        for failure in (None,'initial_write','final_write','import','late'):
            with self.subTest(failure=failure),self.package() as (guard,package_proof,target):
                run,proof,ns,_=CredentialChecks().inert_context();records={};order=[]
                proof.base.site=package_proof.base.site
                proof.base.environment=package_proof.base.environment
                proof.base.manifest=package_proof.base.manifest
                def activate(*args):
                    order.append('activation')
                    self.assertEqual(guard.probe_state,'NEW')
                    return None,SimpleNamespace(check=lambda:None),{}
                def write(path,value):
                    order.append(path.name)
                    if (failure=='initial_write' and path.name=='probe-initialization.json'
                        or failure=='final_write' and path.name=='audit.json'):raise OSError('inert persistence failure')
                    records[path.name]=copy.deepcopy(value)
                def identity(*args):
                    self.assertIn('probe-initialization.json',records)
                    order.append('server')
                    return ()
                def fixture(*args):
                    self.assertEqual(guard.probe_state,'COMPLETE')
                    self.assertEqual(records['probe-initialization.json']['violations'],['socket.bind'])
                    order.append('fixture')
                    if failure=='import':raise RuntimeError('inert fixture import failure')
                    def execute(ctx):
                        if failure=='late':
                            try:guard('socket.bind',(None,('::1',0)))
                            except ValueError:pass
                        return {'cases':[{'case':case,'classification':'dependency_finding' if case=='async_flat' else 'positive'} for case in n.CASES],'extension_creation':{'passed':True}}
                    return SimpleNamespace(run=execute)
                ns.write_json=write
                with patch.dict(sys.modules,{'psycopg':SimpleNamespace(),'psycopg.conninfo':SimpleNamespace(make_conninfo=lambda **kwargs:'inert')}),patch.object(n,'verify_entry',return_value=(proof,ns,None)),patch.object(sys,'addaudithook'),patch.object(n,'CaseGuard',return_value=guard),patch.object(n,'activate_client',side_effect=activate),patch.object(n,'server_identity',side_effect=identity),patch.object(n,'checked_module',side_effect=fixture):
                    if failure:
                        with self.assertRaises((ValueError,RuntimeError,OSError)):n.run_cases(run.root)
                    else:self.assertEqual(n.run_cases(run.root),0)
                self.assertEqual(order[0:2],['activation','probe-initialization.json'])
                if failure=='initial_write':self.assertNotIn('fixture',order)
                if failure!='initial_write':
                    self.assertEqual(records['probe-initialization.json']['probe_initialization']['disposition'],'expected_denied')
                if failure!='final_write':
                    self.assertEqual(records['audit.json']['violations'],['socket.bind']*(2 if failure=='late' else 1))
                    self.assertEqual(records['audit.json']['probe_initialization']['disposition'],'expected_denied')

    def transitive_source_case(self,external):
        helper_name='_raggard_probe17_inert_helper'
        with self.package(tail='import '+helper_name) as (guard,proof,target):
            helper=(proof.base.environment if external else proof.base.site)/(helper_name+'.py')
            helper.write_text('VALUE=1\n' if external else
                "with open(__file__, 'a') as stream: stream.write('# changed after import started\\n')\n")
            if not external:
                snapshot_path=Path(proof.base.manifest['snapshot']['path'])
                snapshot=json.loads(snapshot_path.read_text())
                snapshot['members'].append({'path':str(helper.relative_to(proof.base.environment)),
                    'type':'regular','sha256':hashlib.sha256(helper.read_bytes()).hexdigest()})
                snapshot_path.write_text(json.dumps(snapshot))
                proof.base.manifest['snapshot']['sha256']=hashlib.sha256(snapshot_path.read_bytes()).hexdigest()
            try:
                with patch.object(sys,'path',[str(helper.parent),*sys.path]):
                    with self.assertRaisesRegex(ValueError,'outside verified site' if external else 'Source digest mismatch'):
                        guard.initialize_probe(proof)
                self.assert_failed(guard)
                self.assertEqual(guard.stage,'activation')
                self.assertEqual(guard.violations,['socket.bind'])
                self.assertEqual(sys.modules[helper_name].__file__,str(helper))
            finally:sys.modules.pop(helper_name,None)

    def test_external_transitive_module_origin_rejects(self):
        self.transitive_source_case(external=True)

    def test_selected_site_transitive_module_source_change_rejects(self):
        self.transitive_source_case(external=False)

    def test_closed_real_socket_cannot_qualify_as_actual_probe(self):
        with self.package(action='sock.close(); guard("socket.bind", (sock, (host, 0)))') as (guard,proof,target):
            with self.assertRaisesRegex(ValueError,'did not complete exactly'):
                guard.initialize_probe(proof)
            self.assert_failed(guard)
            self.assertEqual(guard.stage,'activation')
            self.assertEqual(guard.violations,['socket.bind'])
            self.assertFalse(guard.bind_events[0]['probe_shape'])

if __name__=='__main__':unittest.main(verbosity=2)
