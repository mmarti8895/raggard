import hashlib
import importlib.util
import json
import os
from pathlib import Path
import signal
import subprocess
import sys
import time
from types import SimpleNamespace
from unittest.mock import patch

source = Path('/tmp/raggard-pg-namespace-12/implementation/namespace.py')
spec = importlib.util.spec_from_file_location('review_namespace_fixed', source)
n = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = n
spec.loader.exec_module(n)
original_scan = n.owned_processes
native = SimpleNamespace(inputs=SimpleNamespace(native_root=Path('/tmp/inert-native-not-executed')))
pg = SimpleNamespace(native_environment=lambda _: n.CLEAN_ENV)
results = []
for mode in ('late-postmaster', 'cleanup-error'):
    run = n.RunPaths.from_path(Path('/tmp/raggard-resume-02/pgdg16-namespace-review-recheck-' + mode + '-' + str(time.time_ns())))
    verified = n.VerifiedNamespace(native, Path('/tmp/inert'), Path('/tmp/inert/site'), run, {}, {})
    detached = []
    def simulated_command(command, env, directory, name, timeout, on_started=None):
        result = {'command': command, 'pid': None, 'exit_code': 0, 'timed_out': False, 'output_limited': False,
                  'termination_sent': False, 'forced_kill': False, 'interruption_signal': None,
                  'stdout': name + '.stdout', 'stderr': name + '.stderr', 'process_group_alive': False}
        if name == 'init':
            run.data.mkdir(mode=0o700)
            return result
        if name == 'start':
            if mode == 'late-postmaster':
                ready = run.root / 'synthetic-ready'
                code = 'import signal,sys,time;from pathlib import Path;signal.signal(signal.SIGINT,lambda *_:sys.exit(0));Path(' + repr(str(ready)) + ').write_text("ready");time.sleep(30)'
                child = subprocess.Popen([sys.executable, '-I', '-B', '-S', '-c', code, '-D', str(run.data)],
                                         env=n.CLEAN_ENV, start_new_session=True)
                detached.append(child)
                deadline = time.monotonic() + 3
                while not ready.exists() and time.monotonic() < deadline:
                    time.sleep(0.005)
                assert ready.exists()
            else:
                result['cleanup_error'] = {'type': 'OSError', 'message': 'synthetic supervisor cleanup failure'}
            result.update(exit_code=-signal.SIGTERM, termination_sent=True, interruption_signal=signal.SIGTERM)
            return result
        raise AssertionError('Unexpected simulated command: ' + name)
    try:
        with patch.object(n, 'verify_namespace', return_value=(verified, pg)), \
             patch.object(n, 'activate', return_value=(None, n.BootstrapGuard(), {})), \
             patch.object(n, 'resource_limits', return_value=([], 64)), \
             patch.object(n, 'supervise', side_effect=simulated_command), \
             patch.object(n, 'owned_processes', side_effect=lambda paths, executable: original_scan(paths, Path(sys.executable))):
            exit_code = n.qualify(run)
        report = json.loads((run.root / 'evidence.json').read_text())
        if mode == 'late-postmaster':
            detached[0].wait(timeout=2)
            assert detached[0].returncode == 0
            assert exit_code == 143 and report['status'] == 'interrupted' and all(report['shutdown'].values())
            assert [row['pid'] for row in report['startup_reconciliation']['signals']] == [detached[0].pid]
            assert report['startup_reconciliation']['remaining'] == []
        results.append({'mode': mode, 'exit_code': exit_code, 'status': report['status'],
                        'shutdown': report.get('shutdown'), 'cleanup_error': report.get('cleanup_error'),
                        'startup_reconciliation': report.get('startup_reconciliation'),
                        'command_cleanup_error': report['commands'][1].get('cleanup_error'),
                        'original_evidence': str(run.root / 'evidence.json')})
    finally:
        for child in detached:
            if child.poll() is None:
                child.terminate()
            child.wait(timeout=5)
receipt = {'scope': 'Synthetic lifecycle control-flow checks. Verification/activation and native commands replaced by inert fixtures. Scanner retains exact executable/-D/start-identity logic with host Python substituting for PostgreSQL. No selected dependency/native/server execution.',
           'source_sha256': hashlib.sha256(source.read_bytes()).hexdigest(), 'results': results}
Path('/tmp/raggard-pg-namespace-12/reviewer/startup-race-recheck.json').write_text(json.dumps(receipt, indent=2) + '\n')
print(json.dumps(receipt, indent=2))
