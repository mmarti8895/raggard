import hashlib
from contextlib import nullcontext
import importlib.util
import io
import json
import os
from pathlib import Path
import signal
import stat
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch
from types import ModuleType, SimpleNamespace
import zipfile

spec = importlib.util.spec_from_file_location('namespace_entry', Path(__file__).with_name('namespace.py'))
n = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = n
spec.loader.exec_module(n)


class NamespaceBoundary(unittest.TestCase):
    def fixture(self, root):
        environment = root / 'venv'
        environment.mkdir()
        (environment / 'site').mkdir()
        (environment / 'site/example.py').write_bytes(b'value = 1\n')
        (environment / '.lock').write_bytes(b'')
        (environment / '.lock').chmod(0o666)
        (environment / 'alias').symlink_to('site')
        records = []
        for path in sorted(environment.rglob('*')):
            st = path.lstat()
            record = {'path': path.relative_to(environment).as_posix(), 'mode': oct(stat.S_IMODE(st.st_mode)),
                      'uid': st.st_uid, 'gid': st.st_gid}
            if path.is_symlink():
                record.update(type='symlink', target=os.readlink(path))
            elif path.is_dir():
                record.update(type='directory')
            else:
                raw = path.read_bytes()
                record.update(type='regular', bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())
            records.append(record)
        st = environment.stat()
        return environment, {'environment_root': {'type': 'directory','mode': oct(stat.S_IMODE(st.st_mode)),
                                                  'uid': st.st_uid, 'gid': st.st_gid}, 'members': records}

    def test_exact_snapshot_includes_inert_lock_and_literal_link(self):
        with tempfile.TemporaryDirectory() as root:
            environment, snapshot = self.fixture(Path(root))
            self.assertEqual(n.verify_snapshot(environment, snapshot), 4)

    def test_changed_missing_extra_and_fifo_snapshot_members_fail(self):
        for mutation in ('changed', 'missing', 'extra', 'fifo', 'mode', 'link'):
            with self.subTest(mutation=mutation), tempfile.TemporaryDirectory() as root:
                environment, snapshot = self.fixture(Path(root))
                if mutation == 'changed': (environment / 'site/example.py').write_bytes(b'changed\n')
                if mutation == 'missing': (environment / 'site/example.py').unlink()
                if mutation == 'extra': (environment / 'site/extra.py').write_bytes(b'unbound')
                if mutation == 'fifo': os.mkfifo(environment / 'site/fifo')
                if mutation == 'mode': (environment / 'site/example.py').chmod(0o777)
                if mutation == 'link':
                    (environment / 'alias').unlink()
                    (environment / 'alias').symlink_to('/tmp')
                with self.assertRaises(ValueError): n.verify_snapshot(environment, snapshot)

    def test_snapshot_symlink_ancestor_rejected(self):
        with tempfile.TemporaryDirectory() as root:
            root = Path(root)
            environment, snapshot = self.fixture(root)
            alias = root / 'parent'
            alias.symlink_to(environment, target_is_directory=True)
            with self.assertRaises(ValueError): n.verify_snapshot(alias, snapshot)

    def test_wheel_body_and_script_mapping_match_without_execution(self):
        with tempfile.TemporaryDirectory() as root:
            root = Path(root)
            wheels, environment = root / 'wheels', root / 'venv'
            wheels.mkdir(); environment.mkdir(); (environment/'bin').mkdir(); (environment/'site').mkdir()
            wheel = wheels/'jsonpointer.whl'
            with zipfile.ZipFile(wheel,'w') as archive:
                archive.writestr('jsonpointer.py', b'value = 1\n')
                archive.writestr('jsonpointer-3.12.data/scripts/jsonpointer', b'#!python\nprint("inert")\n')
                archive.writestr('jsonpointer.dist-info/RECORD', b'inert metadata')
            (environment/'site/jsonpointer.py').write_bytes(b'value = 1\n')
            (environment/'bin/jsonpointer').write_bytes(b'#!'+str(environment/'bin/python').encode()+b'\nprint("inert")\n')
            selection=[{'name':'jsonpointer','filename':wheel.name,'size':wheel.stat().st_size,
                        'sha256':hashlib.sha256(wheel.read_bytes()).hexdigest()}]
            self.assertEqual(n.verify_wheels(environment, environment/'site', wheels, selection), 2)
            (environment/'bin/jsonpointer').write_bytes(b'#!bad\nprint("inert")\n')
            with self.assertRaises(ValueError): n.verify_wheels(environment,environment/'site',wheels,selection)

    def test_snapshot_cannot_grant_unbound_wheel_bytes(self):
        with tempfile.TemporaryDirectory() as root:
            root=Path(root); root.joinpath('wheels').mkdir(); root.joinpath('venv').mkdir()
            wheel=root/'wheels/example.whl'
            with zipfile.ZipFile(wheel,'w') as z: z.writestr('example.py', b'original')
            (root/'venv/example.py').write_bytes(b'changed')
            selection=[{'name':'example','filename':wheel.name,'size':wheel.stat().st_size,
                        'sha256':hashlib.sha256(wheel.read_bytes()).hexdigest()}]
            with self.assertRaises(ValueError): n.verify_wheels(root/'venv',root/'venv',root/'wheels',selection)

    def test_result_requires_all_128_cases_and_schemas(self):
        result={'tests_run':128,'failures':[],'errors':[],'skipped':[],'retained_schema_count':128,
                'schemas_match_cases':True,'successful':True,'retained_schema_prefix':'rgpg_0123456789ab_'}
        n.accept_result(result)
        for field,value in [('tests_run',127),('failures',['one']),('errors',['one']),('skipped',['one']),
                            ('retained_schema_count',127),('successful',False),('schemas_match_cases',False)]:
            with self.subTest(field=field),self.assertRaises(ValueError): n.accept_result({**result,field:value})

    def test_bootstrap_import_guard_is_sticky(self):
        guard=n.BootstrapGuard()
        for name in ('_virtualenv','sitecustomize','usercustomize'):
            with self.assertRaises(ValueError): guard('import',(name,None,[],[],[]))
        with self.assertRaises(ValueError): guard.check()

    def test_run_paths_cannot_escape_or_use_other_socket_contract(self):
        good=n.RunPaths.from_path(Path('/tmp/raggard-resume-02/pgdg16-namespace-unit'))
        self.assertEqual(good.port,55436)
        self.assertEqual(good.socket,good.root/'socket')
        for path in ('/tmp/other','/tmp/raggard-resume-02/pgdg16-namespace-a/../escape',
                     '/tmp/raggard-resume-02/other','/tmp/raggard-resume-02/pgdg16-namespace-a/b'):
            with self.subTest(path=path), self.assertRaises(ValueError): n.RunPaths.from_path(Path(path))


class CredentialIsolation(unittest.TestCase):
    def test_parent_identity_supplies_explicit_synthetic_password(self):
        run = n.RunPaths.from_path(Path('/tmp/raggard-resume-02/pgdg16-namespace-credentials-unit'))
        expected = ('160016', None, run.role, run.database, str(run.data), str(run.port), '', 'off')
        captured = {}
        driver, conninfo = ModuleType('psycopg'), ModuleType('psycopg.conninfo')
        def make_conninfo(**options):
            captured.update(options)
            return 'inert-dsn'
        conninfo.make_conninfo = make_conninfo
        connection = SimpleNamespace(execute=lambda query: SimpleNamespace(fetchone=lambda: expected))
        driver.connect = lambda dsn, **options: nullcontext(connection)
        proof = SimpleNamespace(run=run, native=SimpleNamespace(inputs=SimpleNamespace(native_root=Path('/inert'))))
        with patch.dict(sys.modules, {'psycopg': driver, 'psycopg.conninfo': conninfo}), \
             patch.object(n, 'bound_run'), patch.object(n, 'inspect_postmaster'), \
             patch.object(Path, 'lstat', return_value=SimpleNamespace(st_mode=stat.S_IFSOCK | 0o700)):
            self.assertEqual(n.server_identity(proof, {}), expected)
        self.assertEqual(captured, {'host': str(run.socket), 'port': 55436, 'dbname': 'postgres',
                                    'user': 'raggard_eval', 'connect_timeout': 3,
                                    'password': 'raggard-synthetic-only'})

    def matrix(self, previous, failure, guard_failure=False):
        run = n.RunPaths.from_path(Path('/tmp/raggard-resume-02/pgdg16-namespace-credentials-unit'))
        events = []
        guard_environments = []
        def verified(_):
            events.append(('verify', os.environ.get('PGPASSWORD')))
            return SimpleNamespace(namespace_proof={}), None
        def check():
            guard_environments.append(os.environ.get('PGPASSWORD'))
            if guard_failure:
                raise RuntimeError('inert guard failure')
        guard = SimpleNamespace(check=check)
        def activated(_):
            events.append(('activate', os.environ.get('PGPASSWORD')))
            return None, guard, {}
        def fixture(*args, **kwargs):
            events.append(('fixture', os.environ.get('PGPASSWORD')))
            raise failure
        with patch.dict(os.environ, n.CLEAN_ENV, clear=True), patch.object(sys, 'argv', []):
            if previous is not None:
                os.environ['PGPASSWORD'] = previous
            with patch.object(n, 'verify_namespace', side_effect=verified), \
                 patch.object(n, 'activate', side_effect=activated), \
                 patch.object(n, 'file_bytes', return_value=b'{}'), \
                 patch.object(n, 'server_identity', return_value=()), \
                 patch.object(n.runpy, 'run_path', side_effect=fixture):
                try:
                    result = n.run_matrix(run)
                except Exception as exc:
                    result = type(exc).__name__
            restored = os.environ.get('PGPASSWORD')
        return events, restored, result, guard_environments

    def test_matrix_password_is_scoped_after_verification_and_activation(self):
        events, restored, result, guard_environments = self.matrix(None, SystemExit(0))
        self.assertEqual(events, [('verify', None), ('activate', None),
                                  ('fixture', 'raggard-synthetic-only')])
        self.assertIsNone(restored)
        self.assertEqual(result, 0)
        self.assertEqual(guard_environments, [None])

    def test_matrix_restores_synthetic_prior_state_on_error_and_guard_failure(self):
        for previous in (None, '', 'previous-synthetic-sentinel'):
            for failure, guard_failure in ((ValueError('inert fixture failure'), False),
                                            (SystemExit(0), True),
                                            (ValueError('inert fixture failure'), True)):
                with self.subTest(previous=previous, guard_failure=guard_failure, failure=type(failure).__name__):
                    events, restored, result, guard_environments = self.matrix(previous, failure, guard_failure)
                    self.assertEqual(events, [('verify', previous), ('activate', previous),
                                              ('fixture', 'raggard-synthetic-only')])
                    self.assertEqual(restored, previous)
                    self.assertEqual(result, 'RuntimeError' if guard_failure else 'ValueError')
                    self.assertEqual(guard_environments, [previous])


class InterruptionAcceptance(unittest.TestCase):
    def test_cleanup_requires_observed_child_and_server_with_no_fallback(self):
        spec=importlib.util.spec_from_file_location('signal_acceptance',Path(__file__).with_name('test_namespace_interruption.py'))
        module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
        record={'signal_sent':True,'signal_number':15,'exit_code':143,'parent_status':'interrupted',
                'interruption_signal':15,'owned_process_absent':True,'matrix_child_absent':True,
                'pidfile_absent':True,'socket_absent':True,'child_termination_recorded':True,
                'child_group_absent':True,'forced_kill':False,'fallback_cleanup':False,'parent_cleanup_passed':True}
        self.assertTrue(module.acceptable(record))
        for key in ('signal_sent','owned_process_absent','matrix_child_absent','pidfile_absent','socket_absent',
                    'child_termination_recorded','child_group_absent','parent_cleanup_passed'):
            with self.subTest(key=key):self.assertFalse(module.acceptable({**record,key:False}))
        for key in ('forced_kill','fallback_cleanup'):
            with self.subTest(key=key):self.assertFalse(module.acceptable({**record,key:True}))


class ParentCleanupAcceptance(unittest.TestCase):
    def run_synthetic_parent(self, root, *, cleanup_error=False, matrix_group_alive=False):
        run=n.RunPaths(root/'run',root/'run/data',root/'run/socket')
        native=SimpleNamespace(inputs=SimpleNamespace(native_root=root/'native'))
        verified=SimpleNamespace(native=native,namespace_proof={})
        pg=SimpleNamespace(native_environment=lambda _:n.CLEAN_ENV)
        binding={'pid':2147483647,'start_ticks':'0','executable':str(root/'native/postgres'),
                 'data':str(run.data),'socket':str(run.socket),'port':run.port}
        stops=[]
        def supervise(command,env,directory,name,timeout,on_started=None):
            receipt={'command':command,'environment':env,'exit_code':0,'timed_out':False,
                     'output_limited':False,'forced_kill':False,'interruption_signal':None,
                     'termination_sent':False,'process_group_alive':False,'pid':2147483647,
                     'stdout':name+'.stdout','stderr':name+'.stderr'}
            if name=='init':run.data.mkdir(mode=0o700)
            if name=='start':(run.data/'postmaster.pid').write_text('synthetic owned marker')
            if name=='matrix':
                n.write_json(run.root/'matrix-child.json',{'pid':2147483647,'start_ticks':'0'})
                receipt.update(exit_code=-15,interruption_signal=15,termination_sent=True,
                               process_group_alive=matrix_group_alive)
                if cleanup_error:receipt['cleanup_error']={'type':'OSError','message':'synthetic supervisor cleanup failure'}
            if name=='stop':
                stops.append('attempted')
                (run.data/'postmaster.pid').unlink()
            return receipt
        with patch.object(n,'verify_namespace',return_value=(verified,pg)), \
             patch.object(n,'activate',return_value=(None,SimpleNamespace(check=lambda:None),{})), \
             patch.object(n,'resource_limits',return_value=([],64)), \
             patch.object(n,'supervise',side_effect=supervise), \
             patch.object(n,'inspect_postmaster',return_value=binding), \
             patch.object(n,'server_identity',return_value=('synthetic',)):
            code=n.qualify(run)
        return code,json.loads((run.root/'evidence.json').read_text()),stops

    def test_interrupted_parent_fails_cleanup_error_after_attempting_server_stop(self):
        with tempfile.TemporaryDirectory() as root:
            code,report,stops=self.run_synthetic_parent(Path(root),cleanup_error=True)
            self.assertEqual(code,2)
            self.assertEqual(report['status'],'setup_failure')
            self.assertEqual(stops,['attempted'])
            self.assertFalse(report['shutdown']['command_cleanup_errors_absent'])

    def test_interrupted_parent_requires_matrix_group_absence(self):
        with tempfile.TemporaryDirectory() as root:
            code,report,stops=self.run_synthetic_parent(Path(root),matrix_group_alive=True)
            self.assertEqual(code,2)
            self.assertEqual(report['status'],'setup_failure')
            self.assertEqual(stops,['attempted'])
            self.assertFalse(report['shutdown']['matrix_process_groups_absent'])

    def test_clean_interruption_keeps_signal_exit_after_observed_teardown(self):
        with tempfile.TemporaryDirectory() as root:
            code,report,stops=self.run_synthetic_parent(Path(root))
            self.assertEqual((code,report['status']),(143,'interrupted'))
            self.assertEqual(stops,['attempted'])
            self.assertTrue(all(report['shutdown'].values()))


class SupervisorBehavior(unittest.TestCase):
    def run_process(self, root, code, timeout=2, on_started=None):
        return n.supervise([sys.executable,'-I','-B','-S','-c',code], n.CLEAN_ENV,root,'test',timeout,on_started)

    def test_success_retains_output_and_no_escalation(self):
        with tempfile.TemporaryDirectory() as root:
            root=Path(root); result=self.run_process(root,'print("observed")')
            self.assertEqual(result['exit_code'],0)
            self.assertEqual((root/'test.stdout').read_text(),'observed\n')
            self.assertFalse(result['forced_kill'])
            self.assertFalse(result['termination_sent'])

    def test_timeout_is_recorded_and_owned_child_exits(self):
        with tempfile.TemporaryDirectory() as root:
            result=self.run_process(Path(root),'import time; time.sleep(30)',0.1)
            self.assertTrue(result['timed_out'])
            self.assertTrue(result['termination_sent'])
            self.assertFalse(result['forced_kill'])
            self.assertFalse(Path('/proc',str(result['pid'])).exists())

    def test_interruption_retains_signal_and_termination_receipt(self):
        def interrupt(pid): raise n.RunInterrupted(signal.SIGTERM)
        with tempfile.TemporaryDirectory() as root:
            result=self.run_process(Path(root),'import time; time.sleep(30)',on_started=interrupt)
            self.assertEqual(result['interruption_signal'],signal.SIGTERM)
            self.assertTrue(result['termination_sent'])
            self.assertFalse(result['forced_kill'])
            self.assertFalse(Path('/proc',str(result['pid'])).exists())

    def test_ignored_termination_forces_kill_and_cannot_pass_cleanup(self):
        with tempfile.TemporaryDirectory() as root:
            root=Path(root);ready=root/'ready'
            code='import signal,time;from pathlib import Path;signal.signal(signal.SIGTERM,signal.SIG_IGN);Path('+repr(str(ready))+').write_text("ready");time.sleep(30)'
            def ready_then_interrupt(pid):
                import time
                deadline=time.monotonic()+3
                while not ready.exists() and time.monotonic()<deadline:time.sleep(0.005)
                self.assertTrue(ready.exists())
                raise n.RunInterrupted(signal.SIGTERM)
            result=self.run_process(root,code,on_started=ready_then_interrupt)
            self.assertTrue(result['forced_kill'])
            self.assertTrue(result['termination_sent'])
            self.assertFalse(Path('/proc',str(result['pid'])).exists())
            with self.assertRaises(RuntimeError):n.successful_command(result)

    def test_startup_reconciliation_stops_only_exact_owned_data_process(self):
        with tempfile.TemporaryDirectory() as root:
            root=Path(root);data=root/'data';data.mkdir();socket=root/'socket';socket.mkdir()
            run=n.RunPaths(root,data,socket)
            ready=root/'ready'
            code='import signal,time,sys;from pathlib import Path;signal.signal(signal.SIGINT,lambda *_:sys.exit(0));Path('+repr(str(ready))+').write_text("ready");time.sleep(30)'
            owned=subprocess.Popen([sys.executable,'-I','-B','-S','-c',code,'-D',str(data)],env=n.CLEAN_ENV)
            other=subprocess.Popen([sys.executable,'-I','-B','-S','-c','import time;time.sleep(30)','-D',str(root/'other')],env=n.CLEAN_ENV)
            try:
                import time
                deadline=time.monotonic()+3
                while not ready.exists() and time.monotonic()<deadline:time.sleep(0.005)
                self.assertTrue(ready.exists())
                receipt=n.reconcile_startup(run,Path(sys.executable),settle_seconds=0.05)
                owned.wait(timeout=2)
                self.assertEqual(owned.returncode,0)
                self.assertEqual([x['pid'] for x in receipt['signals']],[owned.pid])
                self.assertEqual(receipt['remaining'],[])
                self.assertIsNone(other.poll())
            finally:
                for process in (owned,other):
                    if process.poll() is None:process.terminate()
                    process.wait(timeout=2)

    def test_output_overflow_fails_with_bounded_receipt(self):
        with tempfile.TemporaryDirectory() as root:
            root=Path(root);result=self.run_process(root,'print("x"*100000)')
            self.assertTrue(result['output_limited'])
            self.assertLessEqual((root/'test.stdout').stat().st_size,65536)


if __name__=='__main__': unittest.main(verbosity=2)
