import importlib.util
import json
import os
from pathlib import Path
import signal
import subprocess
import sys
from types import SimpleNamespace
from unittest.mock import patch

source = Path('/tmp/raggard-pg-namespace-12/implementation/namespace.py')
spec = importlib.util.spec_from_file_location('review_namespace', source)
n = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = n
spec.loader.exec_module(n)
run = n.RunPaths.from_path(Path('/tmp/raggard-resume-02/pgdg16-namespace-review-start-race-' + str(os.getpid())))
native = SimpleNamespace(inputs=SimpleNamespace(native_root=Path('/tmp/inert-native-not-executed')))
verified = n.VerifiedNamespace(native, Path('/tmp/inert'), Path('/tmp/inert/site'), run, {}, {})
pg = SimpleNamespace(native_environment=lambda _: n.CLEAN_ENV)
detached = []

def simulated_command(command, env, directory, name, timeout, on_started=None):
    result = {'command': command, 'pid': None, 'exit_code': 0, 'timed_out': False, 'output_limited': False,
              'termination_sent': False, 'forced_kill': False, 'interruption_signal': None,
              'stdout': name + '.stdout', 'stderr': name + '.stderr', 'process_group_alive': False}
    if name == 'init':
        run.data.mkdir(mode=0o700)
        return result
    if name == 'start':
        child = subprocess.Popen([sys.executable, '-I', '-B', '-S', '-c', 'import time; time.sleep(2)'],
                                 env=n.CLEAN_ENV, start_new_session=True)
        detached.append(child)
        result.update(exit_code=-signal.SIGTERM, termination_sent=True, interruption_signal=signal.SIGTERM)
        return result
    raise AssertionError('Unexpected simulated command: ' + name)

try:
    with patch.object(n, 'verify_namespace', return_value=(verified, pg)), \
         patch.object(n, 'activate', return_value=(None, n.BootstrapGuard(), {})), \
         patch.object(n, 'resource_limits', return_value=([], 64)), \
         patch.object(n, 'supervise', side_effect=simulated_command):
        exit_code = n.qualify(run)
    report = json.loads((run.root / 'evidence.json').read_text())
    alive = detached[0].poll() is None
    assert exit_code == 143 and report['status'] == 'interrupted'
    assert all(report['shutdown'].values()) and alive
    receipt = {'finding': 'Early-start interruption falsely reports owned_process_absent when no binding or pidfile exists',
               'scope': 'Synthetic lifecycle simulation using unchanged qualify control flow. No selected dependency/native/server execution.',
               'exit_code': exit_code, 'status': report['status'], 'shutdown': report['shutdown'],
               'simulated_detached_postmaster_pid': detached[0].pid,
               'simulated_detached_postmaster_alive_at_cleanup_acceptance': alive,
               'original_evidence': str(run.root / 'evidence.json')}
finally:
    for child in detached:
        child.wait(timeout=5)
receipt['synthetic_process_exited'] = all(child.returncode == 0 for child in detached)
Path('/tmp/raggard-pg-namespace-12/reviewer/startup-race.json').write_text(json.dumps(receipt, indent=2) + '\n')
print(json.dumps(receipt, indent=2))
