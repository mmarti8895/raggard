"""Bounded synthetic checks for the separately installed PostgreSQL candidate."""
import json
import os
from pathlib import Path
import pwd
import signal
import subprocess
import sys

root = Path(__file__).resolve().parents[4]
prefix = root / '.local/postgresql-16.16'
binary = prefix / 'root/usr/lib/postgresql/16/bin'
library = prefix / 'root/usr/lib/x86_64-linux-gnu'
output = Path(sys.argv[1]).resolve()
assert not output.exists(), 'Use a fresh evidence directory'
assert (binary / 'postgres').is_file(), 'PostgreSQL candidate must be installed first'
output.mkdir(mode=0o700, parents=True)
data = output / 'data'
sockets = output / 'socket'
sockets.mkdir(mode=0o700)
user = pwd.getpwuid(os.getuid()).pw_name
env = {'PATH': f'{binary}:/usr/bin:/bin', 'LANG': 'C.UTF-8',
       'LD_LIBRARY_PATH': str(library), 'PGCONNECT_TIMEOUT': '3'}
limits = ['prlimit', '--as=2147483648', '--nofile=256',
          '--fsize=268435456', '--cpu=60', '--']
ctl = [str(binary / 'pg_ctl'), '-D', str(data)]
psql = [str(binary / 'psql'), '-X', '--no-password', '-v', 'ON_ERROR_STOP=1',
        '-h', str(sockets), '-p', '55436', '-U', user, '-d', 'postgres', '-Atc']
options = (f"-c listen_addresses='' -c unix_socket_directories={sockets} "
           '-c unix_socket_permissions=0700 -c shared_buffers=32MB '
           '-c max_connections=8 -c jit=off -c work_mem=4MB '
           '-c max_parallel_workers=0 -c statement_timeout=5000 '
           '-c lock_timeout=2000 -c idle_in_transaction_session_timeout=5000 '
           '-c timezone=UTC -p 55436')
commands = [
    ('version', [str(binary / 'postgres'), '--version'], 0,
     'postgres (PostgreSQL) 16.16 (Ubuntu 16.16-1.pgdg24.04+1)'),
    ('init', limits + [str(binary / 'initdb'), '-D', str(data), '-L',
                      str(prefix / 'root/usr/share/postgresql/16'),
                      '--locale=C.UTF-8', '--encoding=UTF8',
                      '--auth-local=peer', '--auth-host=reject', '--no-instructions'], 0, None),
    ('start', limits + ctl + ['-l', str(output / 'postgres.log'), '-o', options,
                            '-w', '-t', '10', 'start'], 0, None),
    ('roundtrip', psql + ['SELECT 40 + 2;'], 0, '42'),
    ('configuration', psql + ["SELECT current_setting('server_version_num') || '|' || "
                            "current_setting('listen_addresses') || '|' || "
                            "current_setting('jit') || '|' || current_user;"], 0,
     f'160016||off|{user}'),
    ('synthetic_role', psql + ['CREATE ROLE raggard_probe_denied LOGIN;'], 0, None),
    ('peer_denial', [str(binary / 'psql'), '-X', '--no-password', '-h', str(sockets),
                    '-p', '55436', '-U', 'raggard_probe_denied', '-d', 'postgres',
                    '-Atc', 'SELECT 1;'], 2, 'Peer authentication failed'),
    ('write', psql + ['CREATE TABLE raggard_probe (value integer NOT NULL); '
                     'INSERT INTO raggard_probe VALUES (42);'], 0, None),
    ('stop_for_restart', ctl + ['-m', 'fast', '-w', '-t', '10', 'stop'], 0, None),
    ('restart', limits + ctl + ['-l', str(output / 'postgres.log'), '-o', options,
                              '-w', '-t', '10', 'start'], 0, None),
    ('persistence', psql + ['SELECT value FROM raggard_probe;'], 0, '42'),
]
receipts = []
status = 'FAIL'
signal.signal(signal.SIGTERM, signal.default_int_handler)
try:
    for name, argv, expected_code, expected_text in commands:
        result = subprocess.run(argv, env=env, capture_output=True, text=True,
                                timeout=45 if name == 'init' else 15)
        receipts.append({'name': name, 'argv': argv, 'exit_code': result.returncode,
                         'stdout': result.stdout, 'stderr': result.stderr})
        assert result.returncode == expected_code, name
        if name == 'peer_denial':
            assert expected_text in result.stderr, name
        elif expected_text is not None:
            assert result.stdout.strip() == expected_text, name
        if name in ('start', 'restart'):
            pid = int((data / 'postmaster.pid').read_text().splitlines()[0])
            receipts[-1]['owned_pid'] = pid
            assert Path(f'/proc/{pid}').exists(), 'Owned postmaster must be live'
            assert (sockets / '.s.PGSQL.55436').is_socket(), 'Private socket must exist'
            assert sockets.stat().st_mode & 0o777 == 0o700
            assert data.stat().st_mode & 0o777 == 0o700
    status = 'PASS'
finally:
    if (data / 'postmaster.pid').exists():
        pid = int((data / 'postmaster.pid').read_text().splitlines()[0])
        result = subprocess.run(ctl + ['-m', 'fast', '-w', '-t', '10', 'stop'],
                                env=env, capture_output=True, text=True, timeout=15)
        receipts.append({'name': 'final_stop', 'exit_code': result.returncode,
                         'stdout': result.stdout, 'stderr': result.stderr, 'owned_pid': pid})
        if result.returncode != 0 or Path(f'/proc/{pid}').exists():
            status = 'FAIL'
    clean = not (data / 'postmaster.pid').exists() and not (sockets / '.s.PGSQL.55436').exists()
    if not clean:
        status = 'FAIL'
    (output / 'result.json').write_text(json.dumps(
        {'status': status, 'cleanup': clean, 'steps': receipts,
         'scope': 'Local installation smoke only; no production or prior-version qualification'},
        indent=2) + '\n')
    print(json.dumps({'status': status, 'cleanup': clean, 'steps': len(receipts)}))
assert status == 'PASS'
