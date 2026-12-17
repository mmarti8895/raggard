"""Verified five-case PostgreSQL/pgvector evaluation; acceptance remains withheld."""
import argparse
from datetime import datetime, timezone
import hashlib
import importlib
import importlib.machinery
import importlib.util
import json
import os
from pathlib import Path
import re
import signal
import socket
import stat
import sys
import time

REPOSITORY=Path('/home/mars/Desktop/projects/raggard')
HOST='/usr/bin/python3.12'
HOST_SHA='6aadb2fdb67d93edade833a074619e6be6b060d25ef47b0cebb6f0aa952bd410'
CLEAN_ENV={'PATH':'/usr/bin:/bin','LANG':'C.UTF-8'}
PROFILE=Path(__file__).with_name('index_profile.py')
PROFILE_SHA = '17c28081d67ae9f3320d49da15f18802491a76993e6dc14d5124de74e1572e41'
FIXTURE=REPOSITORY/'evaluation/dependencies/test_postgres_index.py'
FIXTURE_SHA='3f3f75fe2cc9da67e7e902fe3910334bbef0683b3ec53f4e6d6e4cbaa7433e3e'
PROBE_MODULE='urllib3.util.connection'
PROBE_SHA='2633bbdb69731e5ccb5cf4e4afd65605d86c7979cc5633126f50c92d5ad74a74'
CASES=('sync_flat','sync_hnsw','async_flat','async_hnsw','async_flat_sync_bootstrap')
PROVIDERS=('openai','anthropic','litellm','boto3','botocore','google','cohere','groq','mistralai','huggingface_hub','transformers','sentence_transformers','langchain_openai','langchain_anthropic','langchain_community','langchain_google_genai','langchain_aws')


def checked_bytes(path,expected=None,limit=2*1024*1024):
    if not path.is_absolute() or '..' in path.parts:raise ValueError('Expected absolute source path')
    for parent in path.parents:
        if not stat.S_ISDIR(parent.lstat().st_mode):raise ValueError('Source has unsafe ancestor')
    info=path.lstat()
    if not stat.S_ISREG(info.st_mode) or info.st_mode & 0o6000 or info.st_size>limit:raise ValueError('Unsafe source file')
    raw=path.read_bytes()
    if len(raw)>limit or expected is not None and hashlib.sha256(raw).hexdigest()!=expected:raise ValueError('Source digest mismatch: '+str(path))
    return raw


def checked_module(path,expected,name):
    checked_bytes(path,expected)
    spec=importlib.util.spec_from_file_location(name,path)
    module=importlib.util.module_from_spec(spec);sys.modules[name]=module
    spec.loader.exec_module(module)
    return module


def clean_host():
    if (sys.executable!=HOST or tuple(sys.version_info[:2])!=(3,12) or not sys.flags.isolated or not sys.flags.no_site
        or not sys.flags.dont_write_bytecode or dict(os.environ)!=CLEAN_ENV):raise ValueError('Use pinned host -I -B -S with exact clean environment')
    checked_bytes(Path(HOST),HOST_SHA,16*1024*1024)
    for name in ('_virtualenv','sitecustomize','usercustomize','psycopg','psycopg_pool','langgraph','langchain_core','urllib3')+PROVIDERS:
        if any(key==name or key.startswith(name+'.') for key in sys.modules):raise ValueError('Selected/bootstrap/provider code loaded before proof')


def verify_entry(run_root):
    clean_host()
    profile=checked_module(PROFILE,PROFILE_SHA,'raggard_verified_index_profile')
    proof,ns=profile.verify_index(run_root)
    checked_bytes(FIXTURE,FIXTURE_SHA)
    return proof,ns,profile


def preflight(run_root):
    proof,ns,profile=verify_entry(run_root)
    print(json.dumps({'status':'verified_inputs_only','tree_digest':proof.combined_tree_digest,'namespace':proof.base.namespace_proof}))
    return 0


def activate_client(proof,ns):
    return ns.activate(proof.base)


class CaseGuard:
    """Sticky Python-visible restrictions; native libpq sockets are DSN-bound, not audited."""
    def __init__(self,socket_directory,library_directory,site=None):
        self.socket=socket_directory/'.s.PGSQL.55436';self.library=library_directory
        self.violations=[];self.allowed=[];self.temporary_outputs=set()
        self.site=site;self.probe_state='NEW';self.probe_receipt=None
        self.bind_events=[];self.bind_events_overflow=False;self.bind_capture_failed=False;self.stage='unknown'
        self.bind_sources={__file__:'controls/index.py',str(FIXTURE):'fixtures/test_postgres_index.py',
            '<frozen importlib._bootstrap>':'stdlib/importlib/_bootstrap',
            '<frozen importlib._bootstrap_external>':'stdlib/importlib/_bootstrap_external'}
        if site is not None:
            for relative in ('urllib3/__init__.py','urllib3/connection.py','urllib3/connectionpool.py',
                'urllib3/util/__init__.py','urllib3/util/connection.py',
                'langgraph/store/postgres/__init__.py','langgraph/store/postgres/aio.py',
                'psycopg/__init__.py','psycopg/conninfo.py'):
                self.bind_sources[str(site/relative)]='site/'+relative
    def initialize_probe(self,proof):
        """Single trusted-runner import; a denied capability probe grants no socket permission.

        The verified static environment and trusted host remain prerequisites. Python
        frame/module metadata is corroboration, not hostile-code authentication.
        """
        previous=self.stage
        try:
            if self.probe_state!='NEW' or previous!='activation':
                raise ValueError('Probe initializer cannot repeat, nest or run outside activation')
            self.check()
            if self.site!=proof.base.site or any(k=='urllib3' or k.startswith('urllib3.') for k in sys.modules):
                raise ValueError('Probe site differs or urllib3 was preloaded')
            snapshot_ref=proof.base.manifest['snapshot']
            snapshot=json.loads(checked_bytes(REPOSITORY/snapshot_ref['path'],snapshot_ref['sha256']))
            if snapshot['environment']!=str(proof.base.environment) or snapshot['site']!=str(self.site):
                raise ValueError('Probe snapshot binding differs')
            sources={str(proof.base.environment/item['path']):item for item in snapshot['members']}
            target=self.site/'urllib3/util/connection.py'
            checked_bytes(target,PROBE_SHA)
            self.verify_probe_package(sources)
            before=set(sys.modules)
            self.stage='probe_initialization';self.probe_state='ACTIVE'
            module=importlib.import_module(PROBE_MODULE)
            if self.probe_state!='ACTIVE':raise ValueError('Probe initializer was reentered')
            self.verify_probe_package(sources)
            checked_bytes(target,PROBE_SHA)
            for name in set(sys.modules)-before:
                loaded=sys.modules[name];spec=getattr(loaded,'__spec__',None)
                origin=getattr(spec,'origin',None)
                if origin in ('built-in','frozen',None):
                    if name=='urllib3' or name.startswith('urllib3.'):
                        raise ValueError('Probe module has no source origin')
                    continue
                if not isinstance(origin,str):raise ValueError('Invalid imported source origin')
                path=Path(origin)
                if path.is_relative_to(self.site):
                    item=sources.get(origin)
                    if item is None or item['type']!='regular' or getattr(loaded,'__file__',None)!=origin:
                        raise ValueError('Imported source is outside verified snapshot')
                    checked_bytes(path,item['sha256'])
                elif name=='urllib3' or name.startswith('urllib3.') or not path.is_relative_to(Path('/usr/lib/python3.12')):
                    raise ValueError('Imported module is outside verified site or trusted host library')
                if name=='urllib3' or name.startswith('urllib3.'):
                    if (type(spec.loader) is not importlib.machinery.SourceFileLoader
                        or loaded.__loader__ is not spec.loader or spec.loader.path!=origin):
                        raise ValueError('Probe source loader differs')
            if (sys.modules.get(PROBE_MODULE) is not module or module.__file__!=str(target)
                or module.__spec__.origin!=str(target) or getattr(module,'HAS_IPV6',None) is not False
                or not self.matching_probe()):raise ValueError('Expected denied probe did not complete exactly')
            self.probe_receipt={'state':'COMPLETE','disposition':'expected_denied','module':PROBE_MODULE,
                'source':'site/urllib3/util/connection.py','source_sha256':PROBE_SHA,
                'has_ipv6':False,'bind_event_index':0}
            self.probe_state='COMPLETE'
            self.check()
        except BaseException:
            self.probe_state='FAILED';self.probe_receipt=None
            raise
        finally:self.stage=previous

    def verify_probe_package(self,sources):
        root=self.site/'urllib3'
        expected={path:item for path,item in sources.items() if Path(path).is_relative_to(root) and Path(path)!=root}
        if {str(path) for path in root.rglob('*')}!=set(expected):
            raise ValueError('Probe package inventory differs')
        for path,item in expected.items():
            if item['type']=='regular':checked_bytes(Path(path),item['sha256'])
            elif item['type']!='directory' or not stat.S_ISDIR(Path(path).lstat().st_mode):
                raise ValueError('Unsafe probe package member')

    def matching_probe(self):
        if (self.violations!=['socket.bind'] or len(self.bind_events)!=1
            or self.bind_events_overflow or self.bind_capture_failed):return False
        event=self.bind_events[0]
        return (event['stage']=='probe_initialization' and event['probe_shape'] is True
            and event['family']=='AF_INET6' and event['address']=='::1' and event['port_zero'] is True
            and event['frames'][:2]==[
                {'file':'site/urllib3/util/connection.py','line':127,'function':'_has_ipv6'},
                {'file':'site/urllib3/util/connection.py','line':137,'function':'<module>'}])

    def record_bind(self,args):
        if len(self.bind_events)>=4:
            self.bind_events_overflow=True;return
        record={'family':'unknown','address':'other','port_zero':None,'stage':self.stage if self.stage in
            ('activation','probe_initialization','server_identity','context','fixture_import','fixture_run','result','final_checks') else 'unknown',
            'frames':[],'frames_overflow':False,'probe_shape':False}
        self.bind_events.append(record)
        if type(args) is tuple and len(args)==2 and type(args[0]) is socket.socket:
            family=args[0].family
            address=args[1]
            record['probe_shape']=(self.probe_state=='ACTIVE' and args[0].fileno()>=0
                and family==socket.AF_INET6 and type(address) is tuple and len(address)==2
                and type(address[0]) is str and address[0]=='::1'
                and type(address[1]) is int and address[1]==0)
            record['family']={socket.AF_INET:'AF_INET',socket.AF_INET6:'AF_INET6',socket.AF_UNIX:'AF_UNIX'}.get(family,'other')
            if family in (socket.AF_INET,socket.AF_INET6) and type(address) is tuple and len(address) in (2,4):
                host,port=address[:2]
                if type(host) is str:
                    if host in ('::1','127.0.0.1'):record['address']=host
                    elif host in ('','::','0.0.0.0'):record['address']='any'
                if type(port) is int:record['port_zero']=port==0
        frame=sys._getframe(2)
        try:
            for _ in range(16):
                if frame is None:break
                code=frame.f_code;known=self.bind_sources.get(code.co_filename)
                function=code.co_name
                record['frames'].append({'file':known or '<unknown>',
                    'line':min(max(frame.f_lineno,0),1000000) if known else 0,
                    'function':function if known and (function=='<module>' or re.fullmatch(r'[A-Za-z_][A-Za-z_0-9]{0,79}',function)) else '<unknown>'})
                frame=frame.f_back
            record['frames_overflow']=frame is not None
        finally:del frame
    def audit_record(self):
        return {'allowed':self.allowed,'violations':self.violations,'bind_events':self.bind_events,
            'bind_events_overflow':self.bind_events_overflow,'bind_capture_failed':self.bind_capture_failed,
            'probe_initialization':dict(self.probe_receipt) if self.probe_receipt is not None else {'state':self.probe_state,'disposition':None},
            'limitation':'Python audit cannot mediate native libpq socket operations; DSN fixed to owned Unix socket. Frame names are diagnostic metadata, not authenticated code identity.'}
    def deny(self,event):
        self.violations.append(event);raise ValueError('Forbidden case action: '+event)
    def check(self):
        if (self.probe_state not in ('NEW','COMPLETE')
            or self.probe_state=='COMPLETE' and not self.matching_probe()
            or self.probe_state=='NEW' and self.violations):
            raise ValueError('Forbidden case attempts remain fatal')
        if any(k.split('.')[0] in PROVIDERS+('_virtualenv','sitecustomize','usercustomize') for k in sys.modules):raise ValueError('Provider/bootstrap module present')
    def __call__(self,event,args):
        if event=='import':
            if not args or not isinstance(args[0],str) or args[0].split('.')[0] in PROVIDERS+('_virtualenv','sitecustomize','usercustomize'):self.deny(event)
        elif event=='socket.bind':
            self.violations.append(event)
            try:self.record_bind(args)
            except BaseException:self.bind_capture_failed=True
            raise ValueError('Forbidden case action: socket.bind')
        elif event in ('socket.getaddrinfo','socket.gethostbyname','socket.gethostbyaddr','os.system','os.exec','os.posix_spawn','os.spawn','os.fork','os.forkpty'):
            self.deny(event)
        elif event=='socket.connect':
            if len(args)!=2 or getattr(args[0],'family',None)!=socket.AF_UNIX or args[1]!=str(self.socket):self.deny(event)
        elif event=='subprocess.Popen':
            if not self.permitted_process(args):self.deny(event)
            self.allowed.append({'event':event,'executable':args[0],'argv':list(args[1])})
        elif event=='tempfile.mkstemp':
            if len(args)!=1 or not isinstance(args[0],str) or not Path(args[0]).is_absolute():self.deny(event)
            self.temporary_outputs.add(args[0])
        elif event=='ctypes.dlopen':
            if len(args)!=1 or args[0] not in (None,str(self.library/'libpq.so.5.16'),'libpq.so.5','libc.so.6'):self.deny(event)
    def permitted_process(self,args):
        if len(args)!=4:return False
        executable,argv,cwd,environment=args
        if (not isinstance(executable,str) or not isinstance(argv,(tuple,list)) or not argv
            or any(not isinstance(a,str) for a in argv) or executable!=argv[0] or cwd is not None):return False
        argv=list(argv)
        if environment is not None and (not isinstance(environment,dict) or any(not isinstance(k,str) or not isinstance(v,str) for k,v in environment.items())):return False
        runtime={**CLEAN_ENV,'PSYCOPG_IMPL':'python'}
        discovery={**runtime,'LD_LIBRARY_PATH':str(self.library)}
        if argv==['/sbin/ldconfig','-p']:return environment=={'LC_ALL':'C','LANG':'C'}
        if argv==['ld','-t','-L',str(self.library),'-o','/dev/null','-lpq']:
            return environment is None and dict(os.environ)==discovery
        if argv[:4]==['/usr/bin/objdump','-p','-j','.dynamic'] and len(argv)==5:
            return environment is None and dict(os.environ)==discovery and argv[4] in (str(self.library/'libpq.so.5.16'),str(self.library/'libpq.so.5'),str(self.library/'libpq.so'))
        if len(argv)==5 and argv[:3]==['/usr/bin/gcc','-Wl,-t','-o'] and argv[-1]=='-lpq' and argv[3] in self.temporary_outputs and environment=={**discovery,'LC_ALL':'C','LANG':'C'}:
            try:
                path=Path(argv[3]);info=path.lstat()
                return all(stat.S_ISDIR(p.lstat().st_mode) for p in path.parents) and stat.S_ISREG(info.st_mode) and info.st_uid==os.getuid() and info.st_size==0
            except OSError:return False
        return False


def reject_jit_maps(text):
    if any('llvm' in line.lower() or 'jit' in line.lower() for line in text.splitlines() if '/' in line):raise ValueError('LLVM/JIT mapping is forbidden')


def validate_library_maps(text,library,info):
    reject_jit_maps(text)
    rows=[line for line in text.splitlines() if 'vector.so' in line]
    if not rows:raise ValueError('Vector library is not mapped in this backend')
    for line in rows:
        parts=line.split(maxsplit=5)
        if len(parts)!=6 or parts[5]!=str(library):raise ValueError('Alternate or deleted vector mapping')
        try:device=tuple(int(p,16) for p in parts[3].split(':'));inode=int(parts[4])
        except ValueError as exc:raise ValueError('Malformed vector mapping') from exc
        if device!=(os.major(info.st_dev),os.minor(info.st_dev)) or inode!=info.st_ino:raise ValueError('Mapped vector device/inode differs')
    return rows


def proc_identity(pid,ns):
    if type(pid) is not int or pid<=1:raise ValueError('Invalid backend PID')
    root=Path('/proc',str(pid))
    start=ns.process_start(pid)
    fields=(root/'stat').read_text().rsplit(')',1)[1].split()
    result={'pid':pid,'start_ticks':start,'ppid':int(fields[1]),'uid':root.stat().st_uid,'executable':os.readlink(root/'exe')}
    if ns.process_start(pid)!=start:raise ValueError('Backend changed during identity inspection')
    return result


def validate_backend_identity(actual,expected,binding,executable):
    if (actual['ppid']!=binding['pid'] or actual['uid']!=os.getuid() or actual['executable']!=str(executable)
        or expected is not None and actual!={k:expected[k] for k in actual}):raise ValueError('Backend ownership/start identity differs')


def backend_identity(proof,ns,binding,pid,expected=None,loaded=True):
    ns.inspect_postmaster(proof.base.run,proof.combined_root,binding)
    executable=proof.combined_root/'usr/lib/postgresql/16/bin/postgres'
    before=proc_identity(pid,ns);validate_backend_identity(before,expected,binding,executable)
    mappings=Path('/proc',str(pid),'maps').read_text();reject_jit_maps(mappings)
    observation=dict(before)
    if loaded:
        library=proof.extension_library
        ns.file_bytes(library,proof.extension_library_sha256)
        info=library.lstat()
        observation['vector_maps']=validate_library_maps(mappings,library,info)
        observation['vector_identity']={'path':str(library),'sha256':proof.extension_library_sha256,'device':info.st_dev,'inode':info.st_ino}
    if proc_identity(pid,ns)!=before:raise ValueError('Backend changed during map inspection')
    return observation


def connection_options(run):
    return {'host':str(run.socket),'port':run.port,'dbname':run.database,'user':run.role,
            'connect_timeout':3,'password':'raggard-synthetic-only'}


def server_identity(proof,ns,binding):
    import psycopg
    run=proof.base.run;ns.bound_run(run);ns.inspect_postmaster(run,proof.combined_root,binding)
    if not stat.S_ISSOCK((run.socket/('.s.PGSQL.'+str(run.port))).lstat().st_mode):raise ValueError('Owned socket missing')
    reject_jit_maps(Path('/proc',str(binding['pid']),'maps').read_text())
    with psycopg.connect(**connection_options(run),autocommit=True) as conn:
        observed=conn.execute("SELECT current_setting('server_version_num'),inet_server_addr(),current_user,current_database(),current_setting('data_directory'),current_setting('port'),current_setting('listen_addresses'),current_setting('jit')").fetchone()
    if observed!=('160016',None,run.role,run.database,str(run.data),str(run.port),'','off'):raise ValueError('Combined server identity differs')
    return observed


def accept_observations(result):
    cases=result.get('cases',[])
    if (len(cases)!=5 or [c.get('case') for c in cases]!=list(CASES)
        or any(c.get('classification')!=('dependency_finding' if c['case']=='async_flat' else 'positive') for c in cases)
        or result.get('extension_creation',{}).get('passed') is not True):raise ValueError('Five exact observations and extension positive control required')


def check_command_cleanup(command):
    if command.get('forced_kill') or 'cleanup_error' in command or command.get('process_group_alive'):raise ValueError('Command cleanup did not pass')


def run_cases(run_root,rendezvous=False):
    proof,ns,profile=verify_entry(run_root)
    run=proof.base.run
    ns.bound_run(run)
    guard=CaseGuard(run.socket,proof.base.native.inputs.native_root/'usr/lib/x86_64-linux-gnu',proof.base.site)
    sys.addaudithook(guard)
    bootstrap=None
    try:
        guard.stage='activation'
        handle,bootstrap,client=activate_client(proof,ns)
        guard.initialize_probe(proof)
        ns.write_json(run.root/'probe-initialization.json',guard.audit_record())
        guard.stage='server_identity'
        binding=json.loads(ns.file_bytes(run.root/'postmaster-binding.json',limit=4096))
        identity=server_identity(proof,ns,binding)
        ns.write_json(run.root/'child-verified.json',{'pid':os.getpid(),'start_ticks':ns.process_start(os.getpid()),'client':client,'server':identity,'tree_digest':proof.combined_tree_digest})
        guard.stage='context'
        from psycopg.conninfo import make_conninfo
        prefix='rgidx_'+hashlib.sha256(str(run.root).encode()).hexdigest()[:12]+'_'
        def ready(control):
            ns.write_json(run.root/'extension-loaded.json',{'pid':os.getpid(),'start_ticks':ns.process_start(os.getpid()),'backend':control['backend'],'rendezvous':rendezvous})
            if rendezvous:
                deadline=time.monotonic()+12
                while time.monotonic()<deadline:time.sleep(0.02)
                raise ValueError('Signal observer did not interrupt bounded extension-loaded rendezvous')
        ctx={'dsn':make_conninfo(**connection_options(run)),
             'role':run.role,'database':run.database,'data':str(run.data),'port':run.port,'site':str(proof.base.site),
             'prefix':prefix,'extension_schema':prefix+'ext',
             'directories':{'BINDIR':str(proof.combined_root/'usr/lib/postgresql/16/bin'),'SHAREDIR':str(proof.combined_root/'usr/share/postgresql/16'),'PKGLIBDIR':str(proof.combined_root/'usr/lib/postgresql/16/lib')},
             'backend_identity':lambda pid,expected,loaded:backend_identity(proof,ns,binding,pid,expected,loaded),
             'record':lambda name,value:ns.write_json(run.root/(name+'.case.json'),value),'ready':ready}
        guard.stage='fixture_import'
        fixture=checked_module(FIXTURE,FIXTURE_SHA,'raggard_index_fixture')
        guard.stage='fixture_run'
        result=fixture.run(ctx);accept_observations(result)
        guard.stage='result'
        result['audit']=guard.audit_record()
        ns.write_json(run.root/'cases-result.json',result)
        print('INDEX_RESULT_JSON '+json.dumps({'cases':[{'case':c['case'],'classification':c['classification']} for c in result['cases']],'extension_creation':{'passed':True}}),flush=True)
    finally:
        guard.stage='final_checks'
        try:
            if bootstrap is not None:bootstrap.check()
        finally:
            try:ns.write_json(run.root/'audit.json',guard.audit_record())
            finally:guard.check()
    return 0


def cleanup_owned(proof,ns,env,report,start_attempted):
    run=proof.base.run;native=proof.combined_root;binary=native/'usr/lib/postgresql/16/bin'
    errors=[]
    def failed(stage,exc):errors.append({'stage':stage,'type':type(exc).__name__,'message':str(exc)})
    try:
        for saved in sorted(run.root.glob('*.process.json')):
            command=json.loads(ns.file_bytes(saved,limit=1024*1024))
            if not any(item['stdout']==command['stdout'] for item in report['commands']):report['commands'].append(command)
    except Exception as exc:failed('command-receipts',exc)
    pidfile=run.data/'postmaster.pid'
    try:
        if pidfile.exists():
            binding=ns.inspect_postmaster(run,native,report['owned_postmaster'])
            report['owned_postmaster']=binding
            stop=ns.supervise([str(binary/'pg_ctl'),'-D',str(run.data),'-m','fast','-w','-t','10','stop'],env,run.root,'stop',15)
            report['commands'].append(stop);ns.successful_command(stop)
    except Exception as exc:failed('owned-stop',exc)
    if start_attempted and (report['owned_postmaster'] is None or errors or pidfile.exists()):
        try:
            reconciliation=ns.reconcile_startup(run,binary/'postgres')
            report['startup_reconciliation']=reconciliation
            if reconciliation['remaining'] or not reconciliation['quiescent']:raise ValueError('Startup ownership unresolved')
        except Exception as exc:failed('startup-reconciliation',exc)
    try:
        binding=report['owned_postmaster']
        matrices=[c for c in report['commands'] if c['stdout']=='matrix.stdout']
        groups_absent=not matrices and not (run.root/'matrix-child.json').exists()
        if len(matrices)==1:
            matrix=matrices[0]
            groups_absent=(matrix.get('process_group_alive') is False and type(matrix.get('pid')) is int and not ns.group_exists(matrix['pid']))
        shutdown={'pidfile_absent':not pidfile.exists(),
          'postgres_socket_absent':not (run.socket/('.s.PGSQL.'+str(run.port))).exists(),
          'owned_process_absent':not ns.owned_processes(run,binary/'postgres') and (binding is None or not Path('/proc',str(binding['pid'])).exists()),
          'forced_kill_absent':not any(c.get('forced_kill') for c in report['commands']),
          'command_cleanup_errors_absent':not any('cleanup_error' in c for c in report['commands']),
          'matrix_process_groups_absent':groups_absent}
        report['shutdown']=shutdown
        if not all(shutdown.values()):raise ValueError('Owned cleanup did not pass')
    except Exception as exc:failed('shutdown-observation',exc)
    if errors:
        report['cleanup_findings']=errors
        raise ValueError('Cleanup failed: '+json.dumps(errors))


def qualify(run_root, rendezvous=False):
    entry_path=Path(__file__).absolute()
    entry_baseline=hashlib.sha256(checked_bytes(entry_path)).hexdigest()
    verified, ns, profile = verify_entry(run_root)
    run=verified.base.run
    ns.safe_path(run.root)
    run.root.mkdir(mode=0o700)
    run.socket.mkdir(mode=0o700)
    handle, guard, client = None, None, {}
    native = verified.combined_root
    binary = native / 'usr/lib/postgresql/16/bin'
    env = profile.index_native_environment(verified)
    limits, nproc = ns.resource_limits()
    report = {'task_id': 'RG-P0-PG-INDEX-14', 'status': 'setup_failure', 'started_utc': datetime.now(timezone.utc).isoformat(),
              'namespace': verified.base.namespace_proof, 'client': client, 'commands': [], 'owned_postmaster': None,
              'bounds': {'address_space_bytes': 1073741824, 'cpu_seconds': 60, 'open_files': 256, 'nproc': nproc,
                         'file_bytes': 268435456, 'output_bytes_per_stream': ns.OUTPUT_LIMIT, 'matrix_wall_seconds': 45},
              'dependency_acceptance': 'withheld', 'functional_index_acceptance':'withheld', 'entry_observed_sha256':entry_baseline, 'combined_tree_digest':verified.combined_tree_digest}
    previous = {s: signal.signal(s, ns.interrupt) for s in (signal.SIGINT, signal.SIGTERM)}
    start_attempted = False
    try:
        handle, guard, client = activate_client(verified, ns)
        report['client']=client
        init = ns.supervise(limits + [str(binary / 'initdb'), '-D', str(run.data), '-L', str(native / 'usr/share/postgresql/16'),
                                   '--no-locale', '--encoding=UTF8', '--auth-local=trust', '--auth-host=reject',
                                   '--username=raggard_eval', '--data-checksums', '--no-clean'], env, run.root, 'init', 15)
        report['commands'].append(init)
        ns.successful_command(init)
        options = (f"-c listen_addresses='' -c unix_socket_directories={run.socket} -c unix_socket_permissions=0700 "
                   '-c shared_buffers=32MB -c max_connections=8 -c jit=off -c work_mem=4MB -c max_parallel_workers=0 '
                   '-c statement_timeout=5000 -c lock_timeout=2000 -c idle_in_transaction_session_timeout=5000 '
                   f'-c timezone=UTC -p {run.port}')
        start_attempted = True
        start = ns.supervise(limits + [str(binary / 'pg_ctl'), '-D', str(run.data), '-l', str(run.root / 'postgres.log'),
                                    '-o', options, '-w', '-t', '10', 'start'], env, run.root, 'start', 15)
        report['commands'].append(start)
        ns.successful_command(start)
        binding = ns.inspect_postmaster(run, native)
        report['owned_postmaster'] = binding
        ns.write_json(run.root / 'postmaster-binding.json', binding)
        report['server'] = server_identity(verified, ns, binding)
        ns.write_json(run.root / 'server-ready.json', {'owned_postmaster': binding, 'server': report['server']})
        checked_bytes(entry_path, entry_baseline)
        command = limits + [HOST, '-I', '-B', '-S', str(entry_path), '--run', str(run.root), '--case-child']
        if rendezvous: command.append('--signal-rendezvous')
        def child_started(pid):
            ns.write_json(run.root / 'matrix-child.json', {'pid': pid, 'start_ticks': ns.process_start(pid)})
        matrix = ns.supervise(command, CLEAN_ENV, run.root, 'matrix', 45, child_started)
        report['commands'].append(matrix)
        ns.successful_command(matrix)
        check_command_cleanup(matrix)
        if matrix['process_group_alive']:
            raise ValueError('Namespace child process group survived')
        lines = (run.root / 'matrix.stdout').read_text().splitlines()
        results = [json.loads(line.removeprefix('INDEX_RESULT_JSON ')) for line in lines if line.startswith('INDEX_RESULT_JSON ')]
        if len(results) != 1:
            raise ValueError('Missing or duplicate namespace result')
        accept_observations(results[0])
        report['matrix_result'] = results[0]
        guard.check()
        report['status'] = 'observations_complete_with_dependency_finding'
    except ns.RunInterrupted as exc:
        report['status'] = 'interrupted'
        report['interruption_signal'] = exc.signum
    except Exception as exc:
        report['error'] = {'type': type(exc).__name__, 'message': str(exc)}
    finally:
        for signum in previous:
            signal.signal(signum, signal.SIG_IGN)
        try:
            cleanup_owned(verified,ns,env,report,start_attempted)
            if guard is not None:guard.check()
        except Exception as exc:
            report['cleanup_error'] = {'type': type(exc).__name__, 'message': str(exc)}
            report['status'] = 'setup_failure'
        finally:
            ns.write_json(run.root / 'evidence.json', report)
            for signum, handler in previous.items():
                signal.signal(signum, handler)
    print(json.dumps({'status': report['status'], 'evidence': str(run.root / 'evidence.json')}))
    if report['status'] == 'interrupted':
        return 128 + report['interruption_signal']
    return 0 if report['status'] == 'observations_complete_with_dependency_finding' else 2


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--run',type=Path,required=True)
    modes=parser.add_mutually_exclusive_group()
    modes.add_argument('--case-child',action='store_true')
    modes.add_argument('--preflight-only',action='store_true')
    parser.add_argument('--signal-rendezvous',action='store_true')
    args=parser.parse_args()
    if args.preflight_only and args.signal_rendezvous:parser.error('Rendezvous requires execution')
    if args.preflight_only:return preflight(args.run)
    return run_cases(args.run,args.signal_rendezvous) if args.case_child else qualify(args.run,args.signal_rendezvous)

if __name__=='__main__':raise SystemExit(main())
