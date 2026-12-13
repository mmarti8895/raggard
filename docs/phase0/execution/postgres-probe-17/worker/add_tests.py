from pathlib import Path
p=Path('/tmp/raggard-pg-probe-17/worker/test_index.py')
s=p.read_text().replace('import copy\n','import copy\nfrom contextlib import contextmanager\nimport builtins\nimport hashlib\n')
addition=r'''

class ProbeInitializerChecks(unittest.TestCase):
    """Only inert generated sources run; no selected dependency is imported."""
    @contextmanager
    def package(self, action=None, tail=None):
        with tempfile.TemporaryDirectory() as directory:
            environment=Path(directory)/'environment';site=environment/'lib/python3.12/site-packages'
            target=site/'urllib3/util/connection.py';target.parent.mkdir(parents=True)
            (site/'urllib3/__init__.py').write_text('')
            (target.parent/'__init__.py').write_text('')
            lines=['']*137
            lines[0]='import socket\nfrom builtins import _raggard_test_guard as guard'
            # Account for the two-line preamble while preserving frozen probe line numbers.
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
            'guard("socket.bind", (socket.socket(socket.AF_INET), (host, 0)))',
            'guard("socket.bind", (type("Subclass", (socket.socket,), {})(socket.AF_INET6), (host, 0)))',
        ]
        for action in actions:
            with self.subTest(action=action),self.package(action) as (guard,proof,target):
                with self.assertRaises(ValueError):guard.initialize_probe(proof)
                self.assert_failed(guard)
                self.assertEqual(guard.violations,['socket.bind'])

    def test_wrong_or_missing_required_frames_reject(self):
        for field,value in [('line',126),('function','forged'),('file','<unknown>')]:
            for position in (0,1):
                with self.subTest(field=field,position=position),self.package() as (guard,proof,target):
                    original=guard.record_bind
                    def altered(args):
                        original(args);guard.bind_events[0]['frames'][position][field]=value
                    with patch.object(guard,'record_bind',side_effect=altered):
                        with self.assertRaises(ValueError):guard.initialize_probe(proof)
                    self.assert_failed(guard)
        with self.package() as (guard,proof,target):
            original=guard.record_bind
            def shortened(args):original(args);guard.bind_events[0]['frames']=guard.bind_events[0]['frames'][:1]
            with patch.object(guard,'record_bind',side_effect=shortened):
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
        for mode in ('capture','overflow'):
            with self.subTest(mode=mode),self.package() as (guard,proof,target):
                original=guard.record_bind
                def fail(args):
                    if mode=='capture':raise RuntimeError('capture failed')
                    original(args);guard.bind_events_overflow=True
                with patch.object(guard,'record_bind',side_effect=fail):
                    with self.assertRaises(ValueError):guard.initialize_probe(proof)
                self.assert_failed(guard)
                self.assertEqual(guard.violations,['socket.bind'])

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
            target.write_text(target.read_text().replace('guard("socket.bind", (sock, (host, 0)))','sock.bind((host, 0))'))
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
'''
s=s.replace("if __name__=='__main__':unittest.main(verbosity=2)",addition+"\nif __name__=='__main__':unittest.main(verbosity=2)")
p.write_text(s)
