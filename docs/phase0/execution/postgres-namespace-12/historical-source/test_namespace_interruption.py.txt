"""Observe signal cleanup through the same verified namespace entry."""

import argparse
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import signal
import subprocess
import sys
import time


ENTRY_SHA256 = '49a13b44a7faac17392b0480fe533ee33a82e79da635927bfada3d5278260080'
ENTRY = Path(__file__).with_name('namespace.py').resolve()


def load_entry():
    if hashlib.sha256(ENTRY.read_bytes()).hexdigest() != ENTRY_SHA256:
        raise ValueError('Namespace entry changed after interruption review')
    spec = importlib.util.spec_from_file_location('namespace_signal_entry', ENTRY)
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


def acceptable(record):
    return (record.get('signal_sent') is True
            and record.get('exit_code') == 128 + record['signal_number']
            and record.get('parent_status') == 'interrupted'
            and record.get('interruption_signal') == record['signal_number']
            and record.get('owned_process_absent') is True
            and record.get('matrix_child_absent') is True
            and record.get('pidfile_absent') is True
            and record.get('socket_absent') is True
            and record.get('child_termination_recorded') is True
            and record.get('child_group_absent') is True
            and record.get('forced_kill') is False
            and record.get('fallback_cleanup') is False
            and record.get('parent_cleanup_passed') is True)


def run(args):
    n = load_entry()
    run = n.RunPaths.from_path(args.run)
    verified, pg = n.verify_namespace(run)
    n.safe_path(args.evidence)
    args.evidence.mkdir(mode=0o700)
    signum = getattr(signal, args.signal)
    command = [n.HOST, '-I', '-B', '-S', str(ENTRY), '--run', str(run.root)]
    record = {'command': command, 'entry_sha256': ENTRY_SHA256, 'signal_number': signum,
              'signal_sent': False, 'forced_kill': False, 'fallback_cleanup': False, 'passed': False}
    child = None
    binding = None
    matrix_child = None
    with (args.evidence / 'stdout.log').open('xb') as out, (args.evidence / 'stderr.log').open('xb') as err:
        try:
            child = subprocess.Popen(command, env=n.CLEAN_ENV, stdout=out, stderr=err, start_new_session=True)
            record['parent_pid'] = child.pid
            deadline = time.monotonic() + 45
            while time.monotonic() < deadline and child.poll() is None:
                ready_path, matrix_path = run.root / 'server-ready.json', run.root / 'matrix-child.json'
                if ready_path.exists() and matrix_path.exists():
                    ready = json.loads(n.file_bytes(ready_path, limit=8192))
                    binding = ready['owned_postmaster']
                    n.bound_run(run)
                    n.inspect_postmaster(run, verified.native.inputs.native_root, binding)
                    matrix_child = json.loads(n.file_bytes(matrix_path, limit=4096))
                    pid = matrix_child['pid']
                    if (Path('/proc', str(pid)).exists() and n.process_start(pid) == matrix_child['start_ticks']
                            and os.readlink(Path('/proc', str(pid), 'exe')) == n.HOST):
                        record['owned_postmaster'] = binding
                        record['matrix_child'] = matrix_child
                        child.send_signal(signum)
                        record['signal_sent'] = True
                        break
                time.sleep(0.005)
            child.wait(timeout=20)
            record['exit_code'] = child.returncode
        except Exception as exc:
            record['error'] = {'type': type(exc).__name__, 'message': str(exc)}
        finally:
            if child is not None and child.poll() is None:
                record['fallback_cleanup'] = True
                child.terminate()
                try:
                    child.wait(timeout=20)
                except subprocess.TimeoutExpired:
                    child.kill()
                    record['forced_kill'] = True
                    child.wait(timeout=2)
            if child is not None:
                record['exit_code'] = child.returncode
            try:
                evidence = run.root / 'evidence.json'
                if evidence.exists():
                    report = json.loads(n.file_bytes(evidence, limit=1024 * 1024))
                    record['parent_status'] = report.get('status')
                    record['interruption_signal'] = report.get('interruption_signal')
                    shutdown = report.get('shutdown', {})
                    record['parent_cleanup_passed'] = bool(shutdown) and all(shutdown.values()) and 'cleanup_error' not in report
                    matrix = next((c for c in report.get('commands', []) if c.get('stdout') == 'matrix.stdout'), None)
                    record['child_termination_recorded'] = bool(matrix and matrix['termination_sent']
                                                                and matrix['interruption_signal'] == signum)
                    record['child_group_absent'] = bool(matrix and not matrix['process_group_alive'])
                    record['forced_kill'] |= any(c.get('forced_kill', False) for c in report.get('commands', []))
                if (run.data / 'postmaster.pid').exists():
                    record['fallback_cleanup'] = True
                    binding = n.inspect_postmaster(run, verified.native.inputs.native_root, binding)
                    cleanup = n.supervise([str(verified.native.inputs.native_root / 'usr/lib/postgresql/16/bin/pg_ctl'),
                                           '-D', str(run.data), '-m', 'fast', '-w', '-t', '10', 'stop'],
                                          pg.native_environment(verified.native), args.evidence, 'fallback-stop', 15)
                    record['fallback_stop'] = cleanup
                    record['forced_kill'] |= cleanup['forced_kill']
            except Exception as exc:
                record['cleanup_error'] = {'type': type(exc).__name__, 'message': str(exc)}
            record['owned_process_absent'] = binding is not None and not Path('/proc', str(binding['pid'])).exists()
            record['matrix_child_absent'] = matrix_child is not None and not Path('/proc', str(matrix_child['pid'])).exists()
            record['pidfile_absent'] = not (run.data / 'postmaster.pid').exists()
            record['socket_absent'] = not (run.socket / ('.s.PGSQL.' + str(run.port))).exists()
            record['passed'] = acceptable(record)
            n.write_json(args.evidence / 'result.json', record)
    print(json.dumps(record, indent=2))
    return 0 if record['passed'] else 1


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--run', type=Path, required=True)
    parser.add_argument('--evidence', type=Path, required=True)
    parser.add_argument('--signal', choices=('SIGINT', 'SIGTERM'), required=True)
    raise SystemExit(run(parser.parse_args()))
