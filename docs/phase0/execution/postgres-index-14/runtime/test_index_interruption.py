"""Bounded signal observation at verified child + extension-loaded rendezvous.

This observes interruption while the loaded backend connection remains open. It does
not claim interruption during a SQL mutation or adapter setup.
"""
import argparse
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import signal
import stat
import subprocess
import sys
import time

ENTRY=Path(__file__).with_name('index.py').absolute()
ENTRY_SHA256='UNINTEGRATED_ENTRY_PIN_FAIL_CLOSED'
REQUIRED_TRUE=('signal_sent','owned_process_absent','matrix_child_absent','pidfile_absent','socket_absent',
               'child_termination_recorded','child_group_absent','parent_cleanup_passed','child_verified',
               'extension_loaded','parent_group_absent')


def load_entry():
    for parent in ENTRY.parents:
        if not stat.S_ISDIR(parent.lstat().st_mode):raise ValueError('Entry unsafe ancestor')
    info=ENTRY.lstat()
    if not stat.S_ISREG(info.st_mode) or info.st_mode&0o6000 or info.st_size>2*1024*1024:raise ValueError('Unsafe index entry')
    if hashlib.sha256(ENTRY.read_bytes()).hexdigest()!=ENTRY_SHA256:raise ValueError('Index entry changed after review')
    spec=importlib.util.spec_from_file_location('index_signal_entry',ENTRY)
    module=importlib.util.module_from_spec(spec);sys.modules[spec.name]=module;spec.loader.exec_module(module)
    return module


def acceptable(record):
    return (all(record.get(key) is True for key in REQUIRED_TRUE)
      and record.get('signal_number') in (signal.SIGINT,signal.SIGTERM)
      and record.get('exit_code')==128+record['signal_number']
      and record.get('parent_status')=='interrupted'
      and record.get('interruption_signal')==record['signal_number']
      and record.get('forced_kill') is False and record.get('fallback_cleanup') is False
      and 'error' not in record and 'cleanup_error' not in record)


def ready_observation(run,proof,n,ns):
    paths=[run.root/name for name in ('server-ready.json','matrix-child.json','child-verified.json','extension-loaded.json')]
    if not all(p.exists() for p in paths):return None
    ready,child,verified,loaded=[json.loads(ns.file_bytes(p,limit=32768)) for p in paths]
    binding=ready['owned_postmaster'];ns.bound_run(run);ns.inspect_postmaster(run,proof.combined_root,binding)
    pid=child['pid']
    if (type(pid) is not int or pid<=1 or ns.process_start(pid)!=child['start_ticks']
        or os.readlink(Path('/proc',str(pid),'exe'))!=n.HOST or Path('/proc',str(pid)).stat().st_uid!=os.getuid()
        or verified['pid']!=pid or loaded['pid']!=pid or verified['start_ticks']!=child['start_ticks']
        or loaded['start_ticks']!=child['start_ticks'] or loaded.get('rendezvous') is not True
        or verified.get('tree_digest')!=proof.combined_tree_digest):raise ValueError('Signal child proof/identity differs')
    argv=Path('/proc',str(pid),'cmdline').read_bytes().split(b'\0')
    expected=[n.HOST,'-I','-B','-S',str(ENTRY),'--run',str(run.root),'--case-child','--signal-rendezvous']
    if argv!=[part.encode() for part in expected]+[b'']:raise ValueError('Signal child command binding differs')
    backend=loaded['backend']['process']
    observed=n.backend_identity(proof,ns,binding,backend['pid'],backend,True)
    return binding,child,{'child_verified':True,'extension_loaded':True,'loaded_backend':observed,'observation_stage':'bounded post-extension-load rendezvous; no active SQL mutation claimed'}


def run(args):
    n=load_entry();proof,ns,profile=n.verify_entry(args.run);run=proof.base.run
    ns.safe_path(args.evidence)
    if args.evidence.parent!=Path('/tmp/raggard-pg-index-14') or not args.evidence.name.startswith('signal-'):raise ValueError('Evidence must be a fresh signal-* child of index14 scratch root')
    args.evidence.mkdir(mode=0o700)
    signum=getattr(signal,args.signal)
    command=[n.HOST,'-I','-B','-S',str(ENTRY),'--run',str(run.root),'--signal-rendezvous']
    record={'command':command,'entry_sha256':ENTRY_SHA256,'signal_number':signum,'signal_sent':False,'forced_kill':False,'fallback_cleanup':False,'passed':False}
    child=None;binding=None;matrix_child=None
    with (args.evidence/'stdout.log').open('xb') as out,(args.evidence/'stderr.log').open('xb') as err:
        try:
            child=subprocess.Popen(command,env=n.CLEAN_ENV,stdout=out,stderr=err,start_new_session=True)
            record['parent_pid']=child.pid;parent_start=ns.process_start(child.pid)
            deadline=time.monotonic()+45
            while time.monotonic()<deadline and child.poll() is None:
                observation=ready_observation(run,proof,n,ns)
                if observation:
                    binding,matrix_child,markers=observation;record.update(markers)
                    if ns.process_start(child.pid)!=parent_start:raise ValueError('Parent PID reused')
                    record['owned_postmaster']=binding;record['matrix_child']=matrix_child
                    child.send_signal(signum);record['signal_sent']=True;break
                if out.tell()>65536 or err.tell()>65536:raise ValueError('Observer output bound exceeded')
                time.sleep(0.005)
            child.wait(timeout=20);record['exit_code']=child.returncode
        except Exception as exc:record['error']={'type':type(exc).__name__,'message':str(exc)}
        finally:
            if child is not None and child.poll() is None:
                record['fallback_cleanup']=True;child.terminate()
                try:child.wait(timeout=20)
                except subprocess.TimeoutExpired:
                    child.kill();record['forced_kill']=True;child.wait(timeout=2)
            if child is not None:record['exit_code']=child.returncode
            try:
                evidence=run.root/'evidence.json'
                if evidence.exists():
                    report=json.loads(ns.file_bytes(evidence,limit=1024*1024))
                    record['parent_status']=report.get('status');record['interruption_signal']=report.get('interruption_signal')
                    shutdown=report.get('shutdown',{})
                    record['parent_cleanup_passed']=bool(shutdown) and all(shutdown.values()) and 'cleanup_error' not in report
                    matrix=next((c for c in report.get('commands',[]) if c.get('stdout')=='matrix.stdout'),None)
                    record['child_termination_recorded']=bool(matrix and matrix['termination_sent'] and matrix['interruption_signal']==signum)
                    record['child_group_absent']=bool(matrix and not matrix['process_group_alive'] and not ns.group_exists(matrix['pid']))
                    record['forced_kill']|=any(c.get('forced_kill',False) for c in report.get('commands',[]))
                if (run.data/'postmaster.pid').exists():
                    record['fallback_cleanup']=True
                    binding=ns.inspect_postmaster(run,proof.combined_root,binding)
                    stop=ns.supervise([str(proof.combined_root/'usr/lib/postgresql/16/bin/pg_ctl'),'-D',str(run.data),'-m','fast','-w','-t','10','stop'],profile.index_native_environment(proof),args.evidence,'fallback-stop',15)
                    record['fallback_stop']=stop;record['forced_kill']|=stop['forced_kill']
                # Also reconcile interrupted startup with no usable postmaster.pid.
                if binding is None:
                    record['fallback_cleanup']=True
                    record['startup_reconciliation']=ns.reconcile_startup(run,proof.combined_root/'usr/lib/postgresql/16/bin/postgres')
            except Exception as exc:record['cleanup_error']={'type':type(exc).__name__,'message':str(exc)}
            record['owned_process_absent']=binding is not None and not Path('/proc',str(binding['pid'])).exists() and not ns.owned_processes(run,proof.combined_root/'usr/lib/postgresql/16/bin/postgres')
            record['matrix_child_absent']=matrix_child is not None and not Path('/proc',str(matrix_child['pid'])).exists()
            record['parent_group_absent']=child is not None and not ns.group_exists(child.pid)
            record['pidfile_absent']=not (run.data/'postmaster.pid').exists()
            record['socket_absent']=not (run.socket/('.s.PGSQL.'+str(run.port))).exists()
            record['passed']=acceptable(record);ns.write_json(args.evidence/'result.json',record)
    print(json.dumps(record,indent=2));return 0 if record['passed'] else 1

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--run',type=Path,required=True)
    parser.add_argument('--evidence',type=Path,required=True)
    parser.add_argument('--signal',choices=('SIGINT','SIGTERM'),required=True)
    raise SystemExit(run(parser.parse_args()))
