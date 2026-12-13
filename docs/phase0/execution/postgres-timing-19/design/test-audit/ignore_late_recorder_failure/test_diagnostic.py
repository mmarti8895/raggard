import ast
from contextlib import ExitStack, redirect_stdout
import hashlib
import importlib.util
import io
import json
from pathlib import Path
import sys
import tempfile
from types import ModuleType, SimpleNamespace
import unittest
from unittest.mock import AsyncMock, Mock, patch

spec = importlib.util.spec_from_file_location('timing19', Path(__file__).with_name('diagnostic.py'))
d = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = d
spec.loader.exec_module(d)
SOURCE = Path('/home/mars/Desktop/projects/raggard/evaluation/dependencies/postgres_controls/qualify.py')
RAW = SOURCE.read_bytes()

class ObserverTests(unittest.TestCase):
    def test_hash_mismatch_rejects_before_module_execution(self):
        with patch.object(d, 'SOURCE_SHA', '0' * 64), patch('builtins.exec') as execute:
            with self.assertRaisesRegex(ValueError, 'source'):
                d.load_qualifier()
            execute.assert_not_called()

    def test_insertions_restore_exact_text_and_ast(self):
        original, derived = d.instrument(RAW)
        self.assertEqual(d.strip_markers(derived), original)
        self.assertEqual(ast.dump(ast.parse(d.strip_markers(derived))), ast.dump(ast.parse(original)))
        self.assertIn('await pool.close(timeout=0.5)', derived)
        self.assertIn('password=raggard-synthetic-only', derived)

    def test_missing_duplicate_or_changed_anchors_reject(self):
        original, _ = d.instrument(RAW)
        for altered in (original.replace('    verified = verify_profile(inputs)\n', ''),
                        original.replace('    verified = verify_profile(inputs)\n', '    verified = verify_profile(inputs)\n' * 2),
                        original.replace('timeout=0.5', 'timeout=5')):
            with self.subTest(), self.assertRaises(ValueError):
                d.insert_markers(altered)

    def test_source_change_rejected_before_instrumentation(self):
        with self.assertRaises(ValueError):
            d.instrument(RAW.replace(b'timeout=0.5', b'timeout=5'))

    def fixture(self, reject=None, close_error=None):
        pg = d.load_qualifier()
        stages = []
        d.install(pg, RAW, stages.append)
        inputs = pg.ProfileInputs('pgdg16-alias', Path('/synthetic/native'), Path('/synthetic/manifest'))
        proof = pg.VerifiedProfile(inputs, {})
        stack = ExitStack()
        verify = stack.enter_context(patch.object(pg, 'verify_profile', return_value=proof))
        activate = stack.enter_context(patch.object(pg, 'activate_profile'))
        identity = stack.enter_context(patch.object(pg, 'check_client_identity'))
        if reject:
            {'verify': verify, 'activate': activate, 'identity': identity}[reject].side_effect = ValueError(reject)
        psycopg = ModuleType('psycopg');psycopg.pq = SimpleNamespace(version=lambda:160016, __impl__='python')
        pool_module = ModuleType('psycopg_pool');pool = SimpleNamespace(open=AsyncMock(), close=AsyncMock(side_effect=close_error));pool_module.AsyncConnectionPool=Mock(return_value=pool)
        stack.enter_context(patch.dict(sys.modules, {'psycopg':psycopg,'psycopg_pool':pool_module}))
        stack.enter_context(patch.object(Path, 'read_text', return_value=''))
        stack.enter_context(patch.object(Path, 'mkdir'))
        stack.enter_context(patch.object(pg.importlib.metadata,'version',return_value='synthetic'))
        listener=stack.enter_context(patch.object(pg.socket,'socket'))
        thread=stack.enter_context(patch.object(pg.threading,'Thread'))
        stack.enter_context(patch.object(pg,'wait_until',new=AsyncMock()))
        def run(coroutine):
            try:
                return coroutine.send(None)
            finally:
                coroutine.close()
        stack.enter_context(patch.object(pg.asyncio,'run',side_effect=run))
        stack.enter_context(patch.object(pg.asyncio,'get_running_loop',return_value=Mock()))
        stack.enter_context(patch.object(pg.ctypes,'CDLL',side_effect=AssertionError('native forbidden')))
        stack.enter_context(patch.object(pg.subprocess,'Popen',side_effect=AssertionError('process forbidden')))
        stack.enter_context(redirect_stdout(io.StringIO()))
        return stack, SimpleNamespace(pg=pg,stages=stages,inputs=inputs,activate=activate,listener=listener,pool=pool,thread=thread)

    def test_failed_proof_activation_identity_cannot_reach_listener(self):
        for failure in ('verify','activate','identity'):
            stack, f=self.fixture(failure)
            with self.subTest(failure=failure), stack, self.assertRaisesRegex(ValueError,failure):
                f.pg.stalled_child(d.LAB/'timing19-fake'/'peer',True,f.inputs)
            f.listener.assert_not_called()
            if failure=='verify':f.activate.assert_not_called()
            self.assertNotIn(failure+'_end',f.stages)

    def test_managed_close_stages_and_original_exception_propagation(self):
        stack,f=self.fixture()
        with stack:self.assertEqual(f.pg.stalled_child(d.LAB/'timing19-fake'/'peer',True,f.inputs),0)
        self.assertEqual(f.stages, list(d.FUNCTION_STAGES))
        f.pool.close.assert_awaited_once_with(timeout=0.5)
        f.listener.return_value.close.assert_called_once_with()
        f.thread.return_value.join.assert_called_once_with(timeout=1)
        self.assertEqual(f.pg.__file__,str(SOURCE))
        self.assertNotEqual(f.pg.stalled_child.__code__.co_filename,str(SOURCE))

    def test_failed_close_has_no_close_end_and_error_is_not_swallowed(self):
        stack,f=self.fixture(close_error=RuntimeError('close failed'))
        with stack,self.assertRaisesRegex(RuntimeError,'close failed'):
            f.pg.stalled_child(d.LAB/'timing19-fake'/'peer',True,f.inputs)
        self.assertIn('close_begin',f.stages);self.assertNotIn('close_end',f.stages)
        self.assertIn('loop_exception',f.stages);self.assertIn('cleanup_end',f.stages)

    def test_recorder_failure_prevents_verification(self):
        pg=d.load_qualifier();d.install(pg,RAW,Mock(side_effect=OSError('record')))
        with patch.object(pg,'verify_profile') as verify,self.assertRaisesRegex(OSError,'record'):
            pg.stalled_child(d.LAB/'timing19-fake'/'peer',True,None)
        verify.assert_not_called()

    def test_late_recording_failure_preserves_cleanup_and_fails_diagnostic(self):
        stack,f=self.fixture()
        run=d.LAB/'timing19-fake'
        def recorder(stage):
            f.stages.append(stage)
            if stage in ('close_begin','loop_exit'):
                raise OSError('synthetic closed stderr')
        original_install=d.install
        with stack,patch.object(d,'check_run'),patch.object(d,'install',side_effect=lambda pg,raw:original_install(pg,raw,recorder)),patch.object(d,'emit',side_effect=recorder),patch.object(f.pg,'main',side_effect=lambda argv:f.pg.stalled_child(run/'peer',True,f.inputs)),self.assertRaisesRegex(RuntimeError,'Diagnostic recording failed'):
            d.child(f.pg,run)
        f.pool.close.assert_awaited_once_with(timeout=0.5)
        f.listener.return_value.close.assert_called_once_with()
        f.thread.return_value.join.assert_called_once_with(timeout=1)
        self.assertIn('cleanup_end',f.stages)
        self.assertNotIn('child_result',f.stages)

    def test_bootstrap_rejects_each_missing_flag_wrong_executable_and_environment(self):
        valid=SimpleNamespace(isolated=1,dont_write_bytecode=1,no_site=1)
        hash_result=lambda p:d.HOST_SHA if p==d.HOST else 'a'*64
        cases=[(SimpleNamespace(**dict(vars(valid),**{flag:0})),str(d.HOST),d.CLEAN) for flag in vars(valid)]
        cases += [(valid,'/wrong/python',d.CLEAN),(valid,str(d.HOST),dict(d.CLEAN,PYTHONPATH='/untrusted'))]
        for flags,executable,environment in cases:
            with self.subTest(flags=vars(flags),executable=executable,environment=environment),patch.object(d,'digest',side_effect=hash_result),patch.object(d.sys,'flags',flags),patch.object(d.sys,'executable',executable),patch.dict(d.os.environ,environment,clear=True),self.assertRaises(ValueError):
                d.check_bootstrap('a'*64)

    def test_missing_or_out_of_order_stage_cannot_be_complete(self):
        events=[{'stage':s,'monotonic_ns':i} for i,s in enumerate(d.FUNCTION_STAGES)]
        self.assertTrue(d.assess(events)['function_complete'])
        for index in range(len(events)):
            with self.subTest(missing=index):
                self.assertFalse(d.assess(events[:index]+events[index+1:])['function_complete'])
        duplicate = events[:2] + [{'stage': events[1]['stage'], 'monotonic_ns':2}] + [dict(e,monotonic_ns=e['monotonic_ns']+1) for e in events[2:]]
        self.assertFalse(d.assess(duplicate)['function_complete'])
        swapped=[dict(event) for event in events]
        swapped[1]['stage'],swapped[2]['stage']=swapped[2]['stage'],swapped[1]['stage']
        self.assertFalse(d.assess(swapped)['function_complete'])
        with self.assertRaises(ValueError):d.assess(list(reversed(events)))
        with self.assertRaises(ValueError):d.assess([{'stage':'invented','monotonic_ns':1}])

    def test_supervisor_keeps_three_second_deadline_and_resource_bounds(self):
        pg=d.load_qualifier()
        with tempfile.TemporaryDirectory() as temp:
            run=Path(temp)/'timing19-unit'
            with patch.object(d,'LAB',Path(temp)),patch.object(pg.subprocess,'run',return_value=SimpleNamespace(stdout=b'a\nb\n')),patch.object(pg,'process',return_value={'exit_code':-15,'timed_out':True,'output_limited':False}) as process,patch.object(d,'collect_receipt',return_value={'diagnostic_only':True}):
                d.supervise(pg,run,'a'*64)
            args=process.call_args.args
            self.assertEqual(args[-1],3)
            self.assertEqual(args[1],{'PATH':'/usr/bin:/bin','LANG':'C.UTF-8'})
            self.assertEqual(args[0][:8],['/usr/bin/prlimit','--as=1073741824','--cpu=60','--nofile=256','--nproc=66','--fsize=268435456','--','/usr/bin/python3.12'])
            self.assertIn('--child',args[0]);self.assertEqual(args[0][8:11],['-I','-B','-S'])

    def test_run_path_rejects_outside_existing_and_symlink(self):
        with tempfile.TemporaryDirectory() as temp:
            root=Path(temp)
            with patch.object(d,'LAB',root):
                for path in (root.parent/'timing19-outside',root/'other'):
                    with self.assertRaises(ValueError):d.check_run(path,False)
                used=root/'timing19-used';used.mkdir()
                with self.assertRaises(ValueError):d.check_run(used,False)
                link=root/'timing19-link';link.symlink_to(used,target_is_directory=True)
                with self.assertRaises(ValueError):d.check_run(link,True)

    def test_child_calls_original_main_with_fixed_managed_candidate_route(self):
        pg=d.load_qualifier();run=d.LAB/'timing19-fake'
        with patch.object(d,'check_run'),patch.object(d,'install',return_value={'observer_errors':[]}) as install,patch.object(pg,'main',return_value=2) as main,patch.object(d,'emit'):
            self.assertEqual(d.child(pg,run),2)
        install.assert_called_once()
        self.assertEqual(main.call_args.args[0],['--profile','pgdg16-alias','--native-root',str(d.ROOT/'.local/postgresql-16.16/root'),'--native-manifest',str(d.ROOT/'eval/manifests/postgresql-pgdg16-alias.json'),'--wheel-directory','/tmp/raggard-pg-profile-03/wheels','--python-environment','/tmp/raggard-pg-profile-03/venv','--stalled-child',str(run/'peer'),'--managed'])

    def test_cleanup_receipt_separates_kernel_and_filesystem_socket(self):
        run=d.LAB/'timing19-fake';peer=run/'peer/.s.PGSQL.55434'
        for kernel in (False,True):
            with self.subTest(kernel=kernel),patch.object(Path,'read_text',new=lambda path: '' if path.name=='probe.stderr' else ('header\n' + ('a b '+str(peer) if kernel else ''))),patch.object(Path,'exists',return_value=True),patch.object(Path,'lstat',return_value=SimpleNamespace(st_mode=0o140000)):
                report=d.collect_receipt(run,{'exit_code':-15}, {})
            self.assertTrue(report['socket_path_present']);self.assertTrue(report['socket_path_is_socket'])
            self.assertEqual(report['kernel_socket_present'],kernel)
            self.assertFalse(report['function_complete']);self.assertEqual(report['qualification_acceptance'],'not_evaluated')

    def test_original_supervisor_terminates_timed_out_synthetic_child(self):
        pg=d.load_qualifier()
        with tempfile.TemporaryDirectory() as temp:
            result=pg.process([str(d.HOST),'-I','-B','-S','-c','import time; print("ready", flush=True); time.sleep(10)'],d.CLEAN,Path(temp),'timeout',3)
            self.assertTrue(result['timed_out']);self.assertEqual(result['exit_code'],-15)
            self.assertFalse(result['output_limited']);self.assertEqual((Path(temp)/'timeout.stdout').read_text(),'ready\n')

    def test_original_supervisor_caps_synthetic_output(self):
        pg=d.load_qualifier()
        with tempfile.TemporaryDirectory() as temp:
            result=pg.process([str(d.HOST),'-I','-B','-S','-c','import sys,time; sys.stdout.write("x"*131072); sys.stdout.flush(); time.sleep(10)'],d.CLEAN,Path(temp),'cap',3)
            self.assertTrue(result['output_limited']);self.assertEqual(result['exit_code'],-15)
            self.assertEqual((Path(temp)/'cap.stdout').stat().st_size,65536)

    def test_host_or_script_hash_failure_stops_before_source_load(self):
        for target in ('host','script'):
            with patch.object(d,'digest',side_effect=lambda p:'bad' if (p==d.HOST)==(target=='host') else ('a'*64 if target=='host' else d.HOST_SHA)),self.assertRaises(ValueError):
                d.check_bootstrap('a'*64)

if __name__=='__main__':unittest.main(verbosity=2)
