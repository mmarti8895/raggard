"""Exact PostgreSQL namespace evaluation with verified inputs and owned cleanup."""

import argparse
import ctypes
from dataclasses import dataclass
from datetime import datetime, timezone
import hashlib
import importlib.metadata
import importlib.util
import io
import json
import os
from pathlib import Path, PurePosixPath
import re
import runpy
import selectors
import signal
import stat
import subprocess
import sys
import time
import zipfile


REPOSITORY = Path('/home/mars/Desktop/projects/raggard')
HOST = '/usr/bin/python3.12'
HOST_SHA = '6aadb2fdb67d93edade833a074619e6be6b060d25ef47b0cebb6f0aa952bd410'
MANIFEST = REPOSITORY / 'eval/manifests/postgresql-namespace-candidate.json'
MANIFEST_SHA = '2551d91c3008930aedee702ec4216fe52dcab0fb89002839536a36c8fe9ffd0f'
CLEAN_ENV = {'PATH': '/usr/bin:/bin', 'LANG': 'C.UTF-8'}
SYNTHETIC_PASSWORD = 'raggard-synthetic-only'
ROOT_VERSIONS = {'langgraph-checkpoint-postgres': '3.1.3', 'langgraph-checkpoint': '4.3.2',
                 'psycopg': '3.3.9', 'psycopg-pool': '3.3.3'}
FORBIDDEN_IMPORTS = ('_virtualenv', 'sitecustomize', 'usercustomize')
OUTPUT_LIMIT = 65536


@dataclass(frozen=True)
class RunPaths:
    root: Path
    data: Path
    socket: Path
    port: int = 55436
    role: str = 'raggard_eval'
    database: str = 'postgres'

    @classmethod
    def from_path(cls, path):
        if (not path.is_absolute() or path.parent != Path('/tmp/raggard-resume-02')
                or not re.fullmatch(r'pgdg16-namespace-[a-z0-9-]+', path.name)):
            raise ValueError('Run must be a direct pgdg16-namespace-* child of the historical evaluation root')
        return cls(path, path / 'data', path / 'socket')


@dataclass(frozen=True)
class VerifiedNamespace:
    native: object
    environment: Path
    site: Path
    run: RunPaths
    manifest: dict
    namespace_proof: dict


class RunInterrupted(Exception):
    def __init__(self, signum):
        self.signum = signum
        super().__init__('Interrupted by signal ' + str(signum))


class BootstrapGuard:
    def __init__(self):
        self.attempts = []

    def __call__(self, event, args):
        if event == 'import' and args and isinstance(args[0], str) and args[0].split('.')[0] in FORBIDDEN_IMPORTS:
            self.attempts.append(args[0])
            raise ValueError('Environment bootstrap import forbidden')

    def check(self):
        if self.attempts or any(name in sys.modules for name in FORBIDDEN_IMPORTS):
            raise ValueError('Environment bootstrap import attempted')


def safe_path(path):
    if not path.is_absolute() or '..' in path.parts:
        raise ValueError('Expected absolute lexical path')
    for parent in path.parents:
        if not stat.S_ISDIR(parent.lstat().st_mode):
            raise ValueError('Artifact has symlink or non-directory ancestor')
    return path


def file_bytes(path, expected=None, limit=64 * 1024 * 1024):
    safe_path(path)
    info = path.lstat()
    if not stat.S_ISREG(info.st_mode) or info.st_mode & 0o6000 or info.st_size > limit:
        raise ValueError('Unsafe regular artifact: ' + str(path))
    raw = path.read_bytes()
    if len(raw) > limit or expected is not None and hashlib.sha256(raw).hexdigest() != expected:
        raise ValueError('Artifact digest or size bound mismatch: ' + str(path))
    return raw


def member_path(root, name):
    relative = PurePosixPath(name)
    if relative.is_absolute() or '..' in relative.parts or not relative.parts or str(relative) != name:
        raise ValueError('Unsafe artifact member')
    return safe_path(root / relative)


def verify_snapshot(environment, snapshot):
    safe_path(environment)
    info = environment.lstat()
    root = snapshot['environment_root']
    if (not stat.S_ISDIR(info.st_mode) or stat.S_IMODE(info.st_mode) != int(root['mode'], 8)
            or info.st_uid != root['uid'] or info.st_gid != root['gid']):
        raise ValueError('Namespace environment root identity mismatch')
    expected = set()
    for item in snapshot['members']:
        if item['path'] in expected:
            raise ValueError('Duplicate snapshot member')
        expected.add(item['path'])
        path = member_path(environment, item['path'])
        try:
            actual = path.lstat()
        except FileNotFoundError as exc:
            raise ValueError('Missing snapshot member') from exc
        if (stat.S_IMODE(actual.st_mode) != int(item['mode'], 8) or actual.st_uid != item['uid']
                or actual.st_gid != item['gid'] or actual.st_mode & 0o6000):
            raise ValueError('Snapshot member mode or ownership mismatch')
        if item['type'] == 'directory':
            valid = stat.S_ISDIR(actual.st_mode)
        elif item['type'] == 'symlink':
            valid = stat.S_ISLNK(actual.st_mode) and os.readlink(path) == item['target']
        elif item['type'] == 'regular':
            valid = (stat.S_ISREG(actual.st_mode) and actual.st_size == item['bytes']
                     and hashlib.sha256(file_bytes(path)).hexdigest() == item['sha256'])
        else:
            valid = False
        if not valid:
            raise ValueError('Snapshot member content, type or binding mismatch')
    actual = {path.relative_to(environment).as_posix() for path in environment.rglob('*')}
    if actual != expected:
        raise ValueError('Unbound namespace environment members')
    return len(expected)


def verify_wheels(environment, site, wheels, selection):
    safe_path(wheels)
    if not stat.S_ISDIR(wheels.lstat().st_mode):
        raise ValueError('Wheel root must be a directory')
    if {p.name for p in wheels.iterdir()} != {p['filename'] for p in selection}:
        raise ValueError('Unbound namespace wheel directory members')
    matched = set()
    for package in selection:
        raw = file_bytes(member_path(wheels, package['filename']), package['sha256'])
        if len(raw) != package['size']:
            raise ValueError('Wheel size mismatch')
        with zipfile.ZipFile(io.BytesIO(raw)) as archive:
            members = archive.infolist()
            if (len(members) > 10000 or len({m.filename for m in members}) != len(members)
                    or sum(m.file_size for m in members) > 256 * 1024 * 1024):
                raise ValueError('Wheel inventory exceeds bounds or has duplicate members')
            for member in members:
                relative = PurePosixPath(member.filename)
                if relative.is_absolute() or '..' in relative.parts or not relative.parts or member.file_size > 64 * 1024 * 1024:
                    raise ValueError('Unsafe wheel member')
                if member.is_dir() or member.filename.endswith('.dist-info/RECORD'):
                    continue
                body = archive.read(member)
                if relative.parts[0].endswith('.data'):
                    if (package['name'] != 'jsonpointer' or relative.parts[1:] != ('scripts', 'jsonpointer')
                            or not body.startswith(b'#!python\n')):
                        raise ValueError('Unreviewed wheel data mapping')
                    destination = environment / 'bin/jsonpointer'
                    body = b'#!' + str(environment / 'bin/python').encode() + b'\n' + body.split(b'\n', 1)[1]
                else:
                    destination = site / relative
                if file_bytes(destination) != body:
                    raise ValueError('Installed member differs from original wheel bytes or approved script transformation')
                key = str(destination)
                if key in matched:
                    raise ValueError('Overlapping installed wheel destinations')
                matched.add(key)
    return len(matched)


def entry_manifest():
    if (sys.executable != HOST or tuple(sys.version_info[:2]) != (3, 12) or not sys.flags.isolated
            or not sys.flags.no_site or not sys.flags.dont_write_bytecode or dict(os.environ) != CLEAN_ENV):
        raise ValueError('Use the pinned host interpreter with -I -B -S and a clean environment')
    file_bytes(Path(HOST), HOST_SHA)
    manifest = json.loads(file_bytes(MANIFEST, MANIFEST_SHA))
    for name in FORBIDDEN_IMPORTS + ('psycopg', 'psycopg_pool', 'langgraph', 'langchain_core'):
        if any(key == name or key.startswith(name + '.') for key in sys.modules):
            raise ValueError('Selected code or bootstrap loaded before verification')
    file_bytes(REPOSITORY / 'evaluation/dependencies/postgres_controls/qualify.py', manifest['qualifier_sha256'])
    file_bytes(REPOSITORY / 'evaluation/dependencies/test_postgres_namespace.py', manifest['namespace_test_sha256'])
    return manifest


def verify_namespace(run):
    manifest = entry_manifest()
    source = REPOSITORY / 'evaluation/dependencies/postgres_controls/qualify.py'
    spec = importlib.util.spec_from_file_location('namespace_native_qualification', source)
    pg = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = pg
    spec.loader.exec_module(pg)
    native_manifest = REPOSITORY / manifest['native_manifest']
    file_bytes(native_manifest, manifest['native_manifest_sha256'])
    native_config = json.loads(native_manifest.read_bytes())
    inputs = pg.ProfileInputs('pgdg16-alias', REPOSITORY / native_config['native_root'], native_manifest,
                              Path(native_config['python']['wheel_directory']),
                              Path(native_config['python']['executable']).parent.parent)
    native = pg.verify_profile(inputs)
    selection = json.loads(file_bytes(REPOSITORY / manifest['selection']['path'], manifest['selection']['sha256']))
    snapshot = json.loads(file_bytes(REPOSITORY / manifest['snapshot']['path'], manifest['snapshot']['sha256']))
    environment = Path(manifest['namespace_environment'])
    site = environment / 'lib/python3.12/site-packages'
    if (snapshot['environment'] != str(environment) or snapshot['site'] != str(site)
            or len(selection) != 38 or len(snapshot['members']) != 1992):
        raise ValueError('Namespace fixture identity mismatch')
    count = verify_snapshot(environment, snapshot)
    matched = verify_wheels(environment, site, Path(manifest['wheel_directory']), selection)
    if matched != 1567:
        raise ValueError('Namespace wheel payload coverage mismatch')
    proof = {'selection_sha256': manifest['selection']['sha256'], 'snapshot_sha256': manifest['snapshot']['sha256'],
             'wheel_count': 38, 'snapshot_members': count, 'wheel_payload_members': matched,
             'generated_bootstrap_execution': False}
    return VerifiedNamespace(native, environment, site, run, manifest, proof), pg


def activate(verified):
    if not isinstance(verified, VerifiedNamespace):
        raise TypeError('Activation requires VerifiedNamespace')
    guard = BootstrapGuard()
    sys.addaudithook(guard)
    guard.check()
    library = verified.native.inputs.native_root / 'usr/lib/x86_64-linux-gnu/libpq.so.5.16'
    handle = ctypes.CDLL(str(library))
    sys.path.append(str(verified.site))
    os.environ['PSYCOPG_IMPL'] = 'python'
    try:
        os.environ['LD_LIBRARY_PATH'] = str(library.parent)
        import psycopg
    finally:
        os.environ.pop('LD_LIBRARY_PATH', None)
    versions = {name: importlib.metadata.version(name) for name in ROOT_VERSIONS}
    mappings = sorted({line.split()[-1] for line in Path('/proc/self/maps').read_text().splitlines() if 'libpq.so' in line})
    if versions != ROOT_VERSIONS or psycopg.pq.version() != 160016 or psycopg.pq.__impl__ != 'python' or mappings != [str(library)]:
        raise ValueError('Namespace client identity mismatch')
    guard.check()
    return handle, guard, {'packages': versions, 'libpq': 160016, 'implementation': 'python', 'loaded_libpq': mappings}


def write_json(path, value):
    safe_path(path)
    temporary = path.with_name(path.name + '.tmp')
    with temporary.open('x') as output:
        json.dump(value, output, indent=2)
        output.write('\n')
    temporary.chmod(0o600)
    os.replace(temporary, path)


def group_exists(pid):
    try:
        os.killpg(pid, 0)
        return True
    except ProcessLookupError:
        return False


def supervise(command, env, directory, name, timeout, on_started=None):
    receipt = {'command': command, 'environment': env, 'timeout_seconds': timeout, 'pid': None,
               'exit_code': None, 'timed_out': False, 'output_limited': False,
               'termination_sent': False, 'forced_kill': False, 'interruption_signal': None,
               'stdout': name + '.stdout', 'stderr': name + '.stderr'}
    child = None
    selector = selectors.DefaultSelector()
    started = time.monotonic()
    with (directory / receipt['stdout']).open('xb') as out, (directory / receipt['stderr']).open('xb') as err:
        try:
            child = subprocess.Popen(command, env=env, stdout=subprocess.PIPE, stderr=subprocess.PIPE, start_new_session=True)
            receipt['pid'] = child.pid
            selector.register(child.stdout, selectors.EVENT_READ, out)
            selector.register(child.stderr, selectors.EVENT_READ, err)
            sizes = {out: 0, err: 0}
            if on_started:
                on_started(child.pid)
            while selector.get_map():
                if time.monotonic() - started > timeout:
                    receipt['timed_out'] = True
                    break
                for key, _ in selector.select(0.05):
                    data = os.read(key.fileobj.fileno(), 65536)
                    if not data:
                        selector.unregister(key.fileobj)
                        continue
                    remaining = OUTPUT_LIMIT - sizes[key.data]
                    key.data.write(data[:remaining])
                    sizes[key.data] += min(remaining, len(data))
                    if len(data) > remaining:
                        receipt['output_limited'] = True
                        break
                if receipt['output_limited']:
                    break
            if not receipt['timed_out'] and not receipt['output_limited']:
                child.wait(timeout=max(0.01, timeout - (time.monotonic() - started)))
        except RunInterrupted as exc:
            receipt['interruption_signal'] = exc.signum
        except subprocess.TimeoutExpired:
            receipt['timed_out'] = True
        except Exception as exc:
            receipt['error'] = {'type': type(exc).__name__, 'message': str(exc)}
        finally:
            cleanup_handlers = {s: signal.signal(s, signal.SIG_IGN) for s in (signal.SIGINT, signal.SIGTERM)}
            try:
                if child is not None:
                    abnormal = receipt['timed_out'] or receipt['output_limited'] or receipt['interruption_signal'] or 'error' in receipt
                    if abnormal or child.poll() is None:
                        try:
                            os.killpg(child.pid, signal.SIGTERM)
                            receipt['termination_sent'] = True
                        except ProcessLookupError:
                            pass
                        deadline = time.monotonic() + 2
                        while group_exists(child.pid) and time.monotonic() < deadline:
                            child.poll()
                            time.sleep(0.01)
                        if group_exists(child.pid):
                            try:
                                os.killpg(child.pid, signal.SIGKILL)
                                receipt['forced_kill'] = True
                            except ProcessLookupError:
                                pass
                        child.wait(timeout=2)
                    receipt['exit_code'] = child.returncode
                    receipt['process_group_alive'] = group_exists(child.pid)
                    for stream in (child.stdout, child.stderr):
                        stream.close()
            except Exception as exc:
                receipt['cleanup_error'] = {'type': type(exc).__name__, 'message': str(exc)}
                receipt['process_group_alive'] = child is not None and group_exists(child.pid)
            finally:
                selector.close()
                receipt['elapsed_seconds'] = time.monotonic() - started
                try:
                    write_json(directory / (name + '.process.json'), receipt)
                finally:
                    for signum, handler in cleanup_handlers.items():
                        signal.signal(signum, handler)
    return receipt


def successful_command(receipt):
    if receipt['forced_kill'] or 'cleanup_error' in receipt:
        raise RuntimeError('Bounded command cleanup failed: ' + receipt['stdout'])
    if receipt['interruption_signal']:
        raise RunInterrupted(receipt['interruption_signal'])
    if (receipt['exit_code'] != 0 or receipt['timed_out'] or receipt['output_limited']
            or receipt['forced_kill'] or 'error' in receipt or 'cleanup_error' in receipt):
        raise RuntimeError('Bounded command failed: ' + receipt['stdout'])


def process_start(pid):
    return Path('/proc', str(pid), 'stat').read_text().rsplit(')', 1)[1].split()[19]


def owned_processes(run, executable):
    observed = []
    for process in Path('/proc').iterdir():
        if not process.name.isdecimal():
            continue
        try:
            if process.stat().st_uid != os.getuid() or os.readlink(process / 'exe') != str(executable):
                continue
            argv = (process / 'cmdline').read_bytes().split(b'\0')
            if argv.count(b'-D') != 1 or argv[argv.index(b'-D') + 1] != str(run.data).encode():
                continue
            observed.append({'pid': int(process.name), 'start_ticks': process_start(int(process.name)),
                             'executable': str(executable), 'data': str(run.data)})
        except (OSError, ValueError, IndexError):
            continue
    return sorted(observed, key=lambda item: item['pid'])


def reconcile_startup(run, executable, settle_seconds=2):
    receipt = {'signals': [], 'remaining': [], 'settle_seconds': settle_seconds}
    deadline = time.monotonic() + 10
    quiet_since = None
    signaled = set()
    while time.monotonic() < deadline:
        observed = owned_processes(run, executable)
        if not observed:
            quiet_since = time.monotonic() if quiet_since is None else quiet_since
            if time.monotonic() - quiet_since >= settle_seconds:
                break
        else:
            quiet_since = None
            for identity in observed:
                key = (identity['pid'], identity['start_ticks'])
                if key in signaled:
                    continue
                if identity not in owned_processes(run, executable):
                    continue
                try:
                    os.kill(identity['pid'], signal.SIGINT)
                except ProcessLookupError:
                    continue
                receipt['signals'].append({**identity, 'signal': signal.SIGINT})
                signaled.add(key)
        time.sleep(0.01)
    receipt['remaining'] = owned_processes(run, executable)
    receipt['quiescent'] = quiet_since is not None and time.monotonic() - quiet_since >= settle_seconds
    return receipt


def inspect_postmaster(run, native_root, expected=None):
    safe_path(run.data / 'postmaster.pid')
    lines = file_bytes(run.data / 'postmaster.pid', limit=4096).decode().splitlines()
    if len(lines) < 6 or lines[1] != str(run.data) or lines[3] != str(run.port) or lines[4] != str(run.socket):
        raise ValueError('Postmaster paths or port do not belong to this run')
    pid = int(lines[0])
    executable = str(native_root / 'usr/lib/postgresql/16/bin/postgres')
    actual_executable = os.readlink(Path('/proc', str(pid), 'exe'))
    argv = Path('/proc', str(pid), 'cmdline').read_bytes().split(b'\0')
    if actual_executable != executable or b'-D' not in argv or argv[argv.index(b'-D') + 1] != str(run.data).encode():
        raise ValueError('Postmaster process identity mismatch')
    identity = {'pid': pid, 'start_ticks': process_start(pid), 'executable': executable,
                'data': str(run.data), 'socket': str(run.socket), 'port': run.port}
    if expected is not None and identity != expected:
        raise ValueError('Postmaster binding changed')
    return identity


def bound_run(run):
    safe_path(run.root)
    info = run.root.lstat()
    if not stat.S_ISDIR(info.st_mode) or info.st_uid != os.getuid() or stat.S_IMODE(info.st_mode) != 0o700:
        raise ValueError('Run directory must be private and owned')
    for directory in (run.data, run.socket):
        safe_path(directory)
        info = directory.lstat()
        if not stat.S_ISDIR(info.st_mode) or info.st_uid != os.getuid() or stat.S_IMODE(info.st_mode) != 0o700:
            raise ValueError('Data and socket directory must be private and owned')


def server_identity(verified, binding):
    import psycopg
    from psycopg.conninfo import make_conninfo
    run = verified.run
    bound_run(run)
    inspect_postmaster(run, verified.native.inputs.native_root, binding)
    socket = run.socket / ('.s.PGSQL.' + str(run.port))
    if not stat.S_ISSOCK(socket.lstat().st_mode):
        raise ValueError('Owned Unix socket missing')
    dsn = make_conninfo(host=str(run.socket), port=run.port, dbname=run.database, user=run.role,
                        connect_timeout=3, password=SYNTHETIC_PASSWORD)
    with psycopg.connect(dsn, autocommit=True) as conn:
        identity = conn.execute("SELECT current_setting('server_version_num'), inet_server_addr(), current_user, "
                                "current_database(), current_setting('data_directory'), current_setting('port'), "
                                "current_setting('listen_addresses'), current_setting('jit')").fetchone()
    expected = ('160016', None, run.role, run.database, str(run.data), str(run.port), '', 'off')
    if identity != expected:
        raise ValueError('Owned server identity mismatch')
    return identity


def accept_result(result):
    if (result.get('tests_run') != 128 or result.get('failures') != [] or result.get('errors') != []
            or result.get('skipped') != [] or result.get('retained_schema_count') != 128
            or result.get('schemas_match_cases') is not True or result.get('successful') is not True
            or not re.fullmatch(r'rgpg_[0-9a-f]{12}_', result.get('retained_schema_prefix', ''))):
        raise ValueError('Namespace acceptance requires all 128 cases and schemas')


def run_matrix(run):
    verified, pg = verify_namespace(run)
    handle, guard, client = activate(verified)
    binding = json.loads(file_bytes(run.root / 'postmaster-binding.json', limit=4096))
    identity = server_identity(verified, binding)
    print('NAMESPACE_ENTRY_JSON ' + json.dumps({'namespace': verified.namespace_proof, 'client': client, 'server': identity}), flush=True)
    script = REPOSITORY / 'evaluation/dependencies/test_postgres_namespace.py'
    sys.argv = [str(script), '--socket-directory', str(run.socket), '--port', str(run.port),
                '--database', run.database, '--user', run.role, '--expected-store-version', '3.1.3']
    previous_password = os.environ.get('PGPASSWORD')
    os.environ['PGPASSWORD'] = SYNTHETIC_PASSWORD
    try:
        runpy.run_path(str(script), run_name='__main__')
    except SystemExit as exc:
        return exc.code if isinstance(exc.code, int) else 1
    finally:
        if previous_password is None:
            os.environ.pop('PGPASSWORD', None)
        else:
            os.environ['PGPASSWORD'] = previous_password
        guard.check()
    return 1


def resource_limits():
    count = 0
    for process in Path('/proc').iterdir():
        if not process.name.isdecimal():
            continue
        try:
            if process.stat().st_uid == os.getuid():
                count += len(list((process / 'task').iterdir()))
        except (FileNotFoundError, PermissionError):
            continue
    nproc = count + 64
    return ['/usr/bin/prlimit', '--as=1073741824', '--cpu=60', '--nofile=256',
            '--nproc=' + str(nproc), '--fsize=268435456', '--'], nproc


def interrupt(signum, frame):
    raise RunInterrupted(signum)


def qualify(run):
    verified, pg = verify_namespace(run)
    safe_path(run.root)
    run.root.mkdir(mode=0o700)
    run.socket.mkdir(mode=0o700)
    handle, guard, client = activate(verified)
    native = verified.native.inputs.native_root
    binary = native / 'usr/lib/postgresql/16/bin'
    env = pg.native_environment(verified.native)
    limits, nproc = resource_limits()
    report = {'task_id': 'RG-P0-PG-NAMESPACE-12', 'status': 'setup_failure', 'started_utc': datetime.now(timezone.utc).isoformat(),
              'namespace': verified.namespace_proof, 'client': client, 'commands': [], 'owned_postmaster': None,
              'bounds': {'address_space_bytes': 1073741824, 'cpu_seconds': 60, 'open_files': 256, 'nproc': nproc,
                         'file_bytes': 268435456, 'output_bytes_per_stream': OUTPUT_LIMIT, 'matrix_wall_seconds': 45},
              'dependency_acceptance': 'withheld'}
    previous = {s: signal.signal(s, interrupt) for s in (signal.SIGINT, signal.SIGTERM)}
    start_attempted = False
    try:
        init = supervise(limits + [str(binary / 'initdb'), '-D', str(run.data), '-L', str(native / 'usr/share/postgresql/16'),
                                   '--no-locale', '--encoding=UTF8', '--auth-local=trust', '--auth-host=reject',
                                   '--username=raggard_eval', '--data-checksums', '--no-clean'], env, run.root, 'init', 15)
        report['commands'].append(init)
        successful_command(init)
        options = (f"-c listen_addresses='' -c unix_socket_directories={run.socket} -c unix_socket_permissions=0700 "
                   '-c shared_buffers=32MB -c max_connections=8 -c jit=off -c work_mem=4MB -c max_parallel_workers=0 '
                   '-c statement_timeout=5000 -c lock_timeout=2000 -c idle_in_transaction_session_timeout=5000 '
                   f'-c timezone=UTC -p {run.port}')
        start_attempted = True
        start = supervise(limits + [str(binary / 'pg_ctl'), '-D', str(run.data), '-l', str(run.root / 'postgres.log'),
                                    '-o', options, '-w', '-t', '10', 'start'], env, run.root, 'start', 15)
        report['commands'].append(start)
        successful_command(start)
        binding = inspect_postmaster(run, native)
        report['owned_postmaster'] = binding
        write_json(run.root / 'postmaster-binding.json', binding)
        report['server'] = server_identity(verified, binding)
        write_json(run.root / 'server-ready.json', {'owned_postmaster': binding, 'server': report['server']})
        command = limits + [HOST, '-I', '-B', '-S', str(Path(__file__).resolve()), '--run', str(run.root), '--matrix-child']
        def child_started(pid):
            write_json(run.root / 'matrix-child.json', {'pid': pid, 'start_ticks': process_start(pid)})
        matrix = supervise(command, CLEAN_ENV, run.root, 'matrix', 45, child_started)
        report['commands'].append(matrix)
        successful_command(matrix)
        if matrix['process_group_alive']:
            raise ValueError('Namespace child process group survived')
        lines = (run.root / 'matrix.stdout').read_text().splitlines()
        results = [json.loads(line.removeprefix('RESULT_JSON ')) for line in lines if line.startswith('RESULT_JSON ')]
        if len(results) != 1:
            raise ValueError('Missing or duplicate namespace result')
        accept_result(results[0])
        report['matrix_result'] = results[0]
        guard.check()
        report['status'] = 'passed'
    except RunInterrupted as exc:
        report['status'] = 'interrupted'
        report['interruption_signal'] = exc.signum
    except Exception as exc:
        report['error'] = {'type': type(exc).__name__, 'message': str(exc)}
    finally:
        for signum in previous:
            signal.signal(signum, signal.SIG_IGN)
        try:
            for saved in sorted(run.root.glob('*.process.json')):
                command = json.loads(file_bytes(saved, limit=1024 * 1024))
                if not any(item['stdout'] == command['stdout'] for item in report['commands']):
                    report['commands'].append(command)
            pidfile = run.data / 'postmaster.pid'
            if pidfile.exists():
                binding = inspect_postmaster(run, native, report['owned_postmaster'])
                report['owned_postmaster'] = binding
                stop = supervise([str(binary / 'pg_ctl'), '-D', str(run.data), '-m', 'fast', '-w', '-t', '10', 'stop'],
                                 env, run.root, 'stop', 15)
                report['commands'].append(stop)
                successful_command(stop)
            if start_attempted and report['owned_postmaster'] is None:
                reconciliation = reconcile_startup(run, binary / 'postgres')
                report['startup_reconciliation'] = reconciliation
                if reconciliation['remaining'] or not reconciliation['quiescent']:
                    raise ValueError('Early startup ownership could not be reconciled')
            binding = report['owned_postmaster']
            matrices = [command for command in report['commands'] if command['stdout'] == 'matrix.stdout']
            matrix_groups_absent = not matrices and not (run.root / 'matrix-child.json').exists()
            if len(matrices) == 1:
                matrix = matrices[0]
                matrix_groups_absent = (matrix.get('process_group_alive') is False
                                        and isinstance(matrix.get('pid'), int)
                                        and not group_exists(matrix['pid']))
            shutdown = {'pidfile_absent': not pidfile.exists(),
                        'postgres_socket_absent': not (run.socket / ('.s.PGSQL.' + str(run.port))).exists(),
                        'owned_process_absent': not owned_processes(run, binary / 'postgres')
                        and (binding is None or not Path('/proc', str(binding['pid'])).exists()),
                        'forced_kill_absent': not any(c['forced_kill'] for c in report['commands']),
                        'command_cleanup_errors_absent': not any('cleanup_error' in c for c in report['commands']),
                        'matrix_process_groups_absent': matrix_groups_absent}
            report['shutdown'] = shutdown
            if not all(shutdown.values()):
                raise ValueError('Owned cleanup did not pass')
            guard.check()
        except Exception as exc:
            report['cleanup_error'] = {'type': type(exc).__name__, 'message': str(exc)}
            report['status'] = 'setup_failure'
        finally:
            write_json(run.root / 'evidence.json', report)
            for signum, handler in previous.items():
                signal.signal(signum, handler)
    print(json.dumps({'status': report['status'], 'evidence': str(run.root / 'evidence.json')}))
    if report['status'] == 'interrupted':
        return 128 + report['interruption_signal']
    return 0 if report['status'] == 'passed' else 2


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--run', type=Path, required=True)
    parser.add_argument('--matrix-child', action='store_true')
    parser.add_argument('--preflight-only', action='store_true')
    args = parser.parse_args()
    if args.matrix_child and args.preflight_only:
        parser.error('Choose one executable mode')
    run = RunPaths.from_path(args.run)
    if args.preflight_only:
        verified, pg = verify_namespace(run)
        print(json.dumps({'status': 'verified_inputs_only', 'namespace': verified.namespace_proof}))
        return 0
    return run_matrix(run) if args.matrix_child else qualify(run)


if __name__ == '__main__':
    raise SystemExit(main())
