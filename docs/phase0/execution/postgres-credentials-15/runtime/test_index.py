import asyncio
import copy
import importlib.util
import json
import os
from pathlib import Path
import signal
import socket
import sys
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import patch

ROOT = Path(__file__).parent
SOURCE_ROOT = ROOT if (ROOT/'index_profile.py').exists() else Path('/home/mars/Desktop/projects/raggard/evaluation/dependencies/postgres_controls')

def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module

n = load('index_under_test', ROOT / 'index.py')
FIXTURE_PATH=SOURCE_ROOT.parent/'test_postgres_index.py'
f = load('index_fixture_under_test', FIXTURE_PATH)
o = load('index_observer_under_test', SOURCE_ROOT / 'test_index_interruption.py')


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
        # Only this five-line synthetic function executes; the filename is metadata.
        # No selected source is read, imported, compiled, or executed.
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
    def test_all_four_public_calls_continue_after_exact_async_finding(self):
        events=[];saved=[];connections=[]
        class Conn:
            def __init__(self):self.schema=None;self.writes=0;connections.append(self)
            @classmethod
            def connect(cls,*args,**kwargs):return cls()
            def close(self):events.append(('close',self.schema))
        class AsyncConn(Conn):
            @classmethod
            async def connect(cls,*args,**kwargs):return cls()
            async def close(self):events.append(('close',self.schema))
        class Store:
            def __init__(self,conn,*,index):self.conn=conn;self.index=index
            def setup(self):events.append(('setup',self.conn.schema))
            def put(self,namespace,key,value):
                self.assert_config();self.index['embed']([value['text']]);self.conn.writes+=1
                events.append(('put',self.conn.schema,key))
            def assert_config(self):
                assert self.index['dims']==3 and self.index['fields']==['text'] and self.index['distance_type']=='cosine'
                assert self.index['ann_index_config']=={'kind':self.conn.schema.split('_')[-1],'vector_type':'vector'}
            def search(self,namespace,*,query,limit):
                self.index['embed']([query]);assert limit==3
                events.append(('search',self.conn.schema))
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
                if statement[0].startswith('CREATE SCHEMA'):conn.schema=statement[1][0]
                return []
            return [{'schema':conn.schema,'vector_oid':5,'expected_oid':5,'search_path':conn.schema+', rgidx_0123456789ab_ext'}]
        async def current_state(conn,schema,sql):
            result=state(schema.split('_')[-1],conn.writes==0);old=result['schema'];result['schema']=schema
            for row in result['tables']+result['indexes']:row['schema']=schema
            return result
        async def identity(*args):return {'process':{'pid':1,'start_ticks':'2','uid':os.getuid(),'ppid':3,'executable':'inert'}}
        async def extension(*args):return {}
        async def inventory(*args):return []
        error={'type':'ValueError','message':'Invalid index_type for pgvector: flat','frames':[{'file':'/synthetic/site/langgraph/store/postgres/aio.py','line':285,'function':'setup','migration':2,'index_type':'flat'}]}
        ctx={'prefix':'rgidx_0123456789ab_','extension_schema':'rgidx_0123456789ab_ext','site':'/synthetic/site','dsn':'inert','record':lambda name,value:saved.append(copy.deepcopy(value))}
        with patch.object(f,'query',query),patch.object(f,'state_of',current_state),patch.object(f,'connection_identity',identity),patch.object(f,'check_extension',extension),patch.object(f,'inventory',inventory),patch.object(f,'error_record',return_value=error):
            result=asyncio.run(f.cases(ctx,SimpleNamespace(Connection=Conn,AsyncConnection=AsyncConn),SimpleNamespace(SQL=SQL,Identifier=lambda x:x),None,Store,AsyncStore))
        self.assertEqual([r['classification'] for r in result],['positive','positive','dependency_finding','positive'])
        self.assertEqual([c.writes for c in connections],[3,3,0,3])
        self.assertEqual(sum(e[0]=='close' for e in events),4)
        self.assertEqual([r['case'] for r in result],list(f.CASES))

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
        result={'cases':[{'case':case,'classification':'dependency_finding' if case=='async_flat' else 'positive'} for case in ('sync_flat','sync_hnsw','async_flat','async_hnsw')],
                'extension_creation':{'passed':True}}
        def fixture_run(context):contexts.append(context);return result
        with patch.dict(sys.modules,{'psycopg':SimpleNamespace(),'psycopg.conninfo':SimpleNamespace(make_conninfo=make_conninfo)}),patch.object(n,'verify_entry',return_value=(proof,ns,None)),patch.object(sys,'addaudithook'),patch.object(n,'activate_client',return_value=(None,SimpleNamespace(check=lambda:None),{})),patch.object(n,'server_identity',return_value=()),patch.object(n,'checked_module',return_value=SimpleNamespace(run=fixture_run)):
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

if __name__=='__main__':unittest.main(verbosity=2)
