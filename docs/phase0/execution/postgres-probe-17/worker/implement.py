from pathlib import Path
p=Path('/tmp/raggard-pg-probe-17/worker/index.py');s=p.read_text()
s=s.replace('import importlib.util','import importlib\nimport importlib.machinery\nimport importlib.util')
s=s.replace("CASES=('sync_flat'", "PROBE_MODULE='urllib3.util.connection'\nPROBE_SHA='2633bbdb69731e5ccb5cf4e4afd65605d86c7979cc5633126f50c92d5ad74a74'\nCASES=('sync_flat'")
s=s.replace("'psycopg','psycopg_pool','langgraph','langchain_core')+PROVIDERS:","'psycopg','psycopg_pool','langgraph','langchain_core','urllib3')+PROVIDERS:")
s=s.replace("self.violations=[];self.allowed=[];self.temporary_outputs=set()", "self.violations=[];self.allowed=[];self.temporary_outputs=set()\n        self.site=site;self.probe_state='NEW';self.probe_receipt=None")
marker='    def record_bind(self,args):'
methods='''    def initialize_probe(self,proof):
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

'''
s=s.replace(marker,methods+marker)
s=s.replace("('activation','server_identity','context','fixture_import','fixture_run','result','final_checks')", "('activation','probe_initialization','server_identity','context','fixture_import','fixture_run','result','final_checks')")
s=s.replace("'frames':[],'frames_overflow':False}","'frames':[],'frames_overflow':False,'probe_shape':False}")
s=s.replace("family=args[0].family\n            record", "family=args[0].family\n            address=args[1]\n            record['probe_shape']=(self.probe_state=='ACTIVE' and args[0].fileno()>=0\n                and family==socket.AF_INET6 and type(address) is tuple and len(address)==2\n                and type(address[0]) is str and address[0]=='::1'\n                and type(address[1]) is int and address[1]==0)\n            record")
s=s.replace("'bind_events_overflow':self.bind_events_overflow,'bind_capture_failed':self.bind_capture_failed,", "'bind_events_overflow':self.bind_events_overflow,'bind_capture_failed':self.bind_capture_failed,\n            'probe_initialization':dict(self.probe_receipt) if self.probe_receipt is not None else {'state':self.probe_state,'disposition':None},")
s=s.replace("if self.violations:raise ValueError('Forbidden case attempts remain fatal')", "if (self.probe_state in ('ACTIVE','FAILED') or self.violations and\n            not (self.probe_state=='COMPLETE' and self.matching_probe())):\n            raise ValueError('Forbidden case attempts remain fatal')")
s=s.replace("handle,bootstrap,client=activate_client(proof,ns)\n        guard.stage='server_identity'", "handle,bootstrap,client=activate_client(proof,ns)\n        guard.initialize_probe(proof)\n        ns.write_json(run.root/'probe-initialization.json',guard.audit_record())\n        guard.stage='server_identity'")
p.write_text(s)
