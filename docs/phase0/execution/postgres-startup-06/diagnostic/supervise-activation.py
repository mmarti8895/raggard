import hashlib
import importlib.util
import json
import os
from pathlib import Path
import subprocess
import sys

ROOT = Path('/home/mars/Desktop/projects/raggard')
BASE = Path('/tmp/raggard-pg-startup-06')
SCRIPT = ROOT / 'evaluation/dependencies/postgres_controls/qualify.py'
spec = importlib.util.spec_from_file_location('pg_startup_supervisor', SCRIPT)
pg = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = pg
spec.loader.exec_module(pg)
mode = sys.argv[1]
directory = BASE / sys.argv[2]
directory.mkdir(mode=0o700, exist_ok=False)
clean = {'PATH': '/usr/bin:/bin', 'LANG': 'C.UTF-8'}
threads = len(subprocess.run(['/usr/bin/ps', '-u', str(os.getuid()), '-L', '--no-headers'], env=clean, capture_output=True, check=True).stdout.splitlines())
command = ['/usr/bin/prlimit', '--as=1073741824', '--cpu=60', '--nofile=256', f'--nproc={threads + 64}', '--fsize=268435456', '--', '/usr/bin/python3.12', '-I', '-B', '-S', str(BASE / 'probe-activation.py')]
if mode == 'fixture':
    command.append('fixture')
elif mode == 'activate':
    command.append('activate')
elif mode != 'verify':
    raise ValueError('Unknown diagnostic mode')
record = pg.process(command, clean, directory, 'probe', 3)
record['qualifier_sha256'] = hashlib.sha256(SCRIPT.read_bytes()).hexdigest()
record['probe_sha256'] = hashlib.sha256((BASE / 'probe-activation.py').read_bytes()).hexdigest()
record['supervisor_sha256'] = hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
record['diagnostic_mode'] = mode
record['user_threads_observed'] = threads
record['scope'] = 'Diagnostic only; unchanged3-second total child deadline; activation mode stops before sockets/database'
(directory / 'result.json').write_text(json.dumps(record, indent=2) + '\n')
events = [json.loads(line) for line in (directory / 'probe.stderr').read_text().splitlines()]
if mode == 'fixture':
    assert record['timed_out'] and record['exit_code'] == -15 and not record['output_limited'], record
    assert [(event['stage'], event['event']) for event in events] == [('probe', 'start'), ('fixture', 'ready')], events
    assert events[1]['elapsed'] >= events[0]['elapsed']
    record['fixture_checks'] = 'passed'
print(json.dumps(record, indent=2))
