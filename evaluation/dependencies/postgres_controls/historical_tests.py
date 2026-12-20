"""Run unchanged historical provenance tests through a verified clean entry."""

import argparse
import ctypes
import ctypes.util
from datetime import datetime, timezone
import hashlib
import importlib.util
import io
import json
import os
from pathlib import Path
import stat
import subprocess
import sys
import tempfile
import unittest
from unittest import mock


REPOSITORY = Path('/home/mars/Desktop/projects/raggard')
HOST = '/usr/bin/python3.12'
HOST_SHA = '6aadb2fdb67d93edade833a074619e6be6b060d25ef47b0cebb6f0aa952bd410'
SOURCE_HASHES = {
    'qualify.py': 'ca2b9a948dd2ab2a58d6bd8e2ecb3b7ef98fdfdd74f5fa81f040b8accaa0646f',
    'test_qualify.py': '410bcc34d551ba9f48aaea331ee226de49ff9e2bbe385302cc51c795da2b44db',
}
CLEAN_ENV = {'PATH': '/usr/bin:/bin', 'LANG': 'C.UTF-8'}
ARCHIVE_ENV = {'PATH': '/usr/bin:/bin', 'LANG': 'C'}
HISTORY = Path('/tmp/raggard-resume-02')
NATIVE = HISTORY / 'native-root'
LAB = Path('/tmp/raggard-resume-05/pg-lab')
ENVIRONMENT = Path('/tmp/raggard-pg-profile-03/venv')
SITE = ENVIRONMENT / 'lib/python3.12/site-packages'
WHEELS = Path('/tmp/raggard-pg-profile-03/wheels')
LIBRARY_DIR = str(NATIVE / 'usr/lib/x86_64-linux-gnu')
LIBRARY = LIBRARY_DIR + '/libpq.so.5.16'
LIBRARY_ALIAS = LIBRARY_DIR + '/libpq.so'
ARCHIVES = tuple(str(HISTORY / 'native-archives' / (name + '_16.15-0ubuntu0.24.04.1_amd64.deb'))
                 for name in ('libpq5', 'postgresql-16', 'postgresql-client-16')) + tuple(
    '/tmp/raggard-pg-local-01/packages/' + name + '.deb'
    for name in ('postgresql-16', 'postgresql-client-16', 'libpq5'))
NEGATIVE_CASES = (
    'test_extra_native_fifo_is_rejected_and_directories_are_permitted',
    'test_extra_python_fifo_is_rejected',
    'test_changed_native_members_fail_before_candidate_execution',
    'test_unpinned_wheel_and_extra_loader_file_are_rejected',
    'test_self_consistent_forged_manifest_cannot_reach_native_execution',
)
POSITIVE_CASE = 'test_retained_profile_reaches_initdb_sentinel'
DEPENDENCIES = ('psycopg', 'psycopg_pool', 'typing_extensions')


def runtime_environment():
    return {**CLEAN_ENV, 'PSYCOPG_IMPL': 'python'}


def discovery_environment(gcc=False):
    environment = {**runtime_environment(), 'LD_LIBRARY_PATH': LIBRARY_DIR}
    if gcc:
        environment.update(LC_ALL='C', LANG='C')
    return environment


class GuardViolation(RuntimeError):
    pass


class ExecutionGuard:
    def __init__(self, phase):
        if phase not in ('negative', 'positive'):
            raise ValueError('Unknown test phase')
        self.phase = phase
        self.active = False
        self.allowed = []
        self.violations = []
        self.temporary_outputs = set()

    def activate(self):
        if self.phase != 'positive' or self.violations:
            raise GuardViolation('Native activation is not permitted')
        self.active = True

    def deny(self, event):
        self.violations.append(event)
        raise GuardViolation('Denied audit event: ' + event)

    def finish(self):
        if self.violations:
            raise GuardViolation('Prohibited attempts remain fatal: ' + ', '.join(self.violations))

    def __call__(self, event, args):
        if event == 'subprocess.Popen':
            if not self.permitted_process(args):
                self.deny(event)
            self.allowed.append({'event': event, 'executable': args[0], 'argv': list(args[1]),
                                 'cwd': args[2], 'environment': args[3] if args[3] is not None else dict(os.environ)})
        elif event in ('os.system', 'os.exec', 'os.posix_spawn', 'os.spawn', 'os.fork', 'os.forkpty'):
            self.deny(event)
        elif event == 'import':
            if not isinstance(args, tuple) or not args or not isinstance(args[0], str):
                self.deny(event)
            if args[0].split('.')[0] in DEPENDENCIES and not self.active:
                self.deny(event)
        elif event == 'ctypes.dlopen':
            if not isinstance(args, tuple) or len(args) != 1:
                self.deny(event)
            name = args[0]
            if name is not None and (not self.active or name not in (LIBRARY, 'libpq.so.5', 'libc.so.6')):
                self.deny(event)
            self.allowed.append({'event': event, 'library': name})
        elif event == 'tempfile.mkstemp':
            if (not isinstance(args, tuple) or len(args) != 1 or not isinstance(args[0], str)
                    or not Path(args[0]).is_absolute()):
                self.deny(event)
            self.temporary_outputs.add(args[0])

    def permitted_process(self, args):
        if not isinstance(args, tuple) or len(args) != 4:
            return False
        executable, argv, cwd, environment = args
        if (not isinstance(executable, str) or not isinstance(argv, (tuple, list)) or not argv
                or any(not isinstance(item, str) for item in argv) or executable != argv[0] or cwd is not None):
            return False
        argv = list(argv)
        if environment is not None and (not isinstance(environment, dict)
                or any(not isinstance(k, str) or not isinstance(v, str) for k, v in environment.items())):
            return False
        if (argv[:2] == ['/usr/bin/dpkg-deb', '--fsys-tarfile'] and len(argv) == 3
                and argv[2] in ARCHIVES and environment == ARCHIVE_ENV):
            return True
        if not self.active:
            return False
        effective = dict(os.environ) if environment is None else environment
        if argv == ['/sbin/ldconfig', '-p']:
            return environment == {'LC_ALL': 'C', 'LANG': 'C'}
        if argv == ['ps', '-u', str(os.getuid()), '-L', '--no-headers']:
            return environment is None and effective == runtime_environment()
        if argv == ['ld', '-t', '-L', LIBRARY_DIR, '-o', '/dev/null', '-lpq']:
            return environment is None and effective == discovery_environment()
        if (argv[:4] == ['/usr/bin/objdump', '-p', '-j', '.dynamic'] and len(argv) == 5
                and argv[4] in (LIBRARY, LIBRARY_ALIAS, LIBRARY_DIR + '/libpq.so.5')):
            return environment is None and effective == discovery_environment()
        if (len(argv) == 5 and argv[:3] == ['/usr/bin/gcc', '-Wl,-t', '-o'] and argv[-1] == '-lpq'
                and argv[3] in self.temporary_outputs and environment == discovery_environment(True)):
            try:
                output = Path(argv[3])
                safe_ancestors(output)
                observed = output.lstat()
                return stat.S_ISREG(observed.st_mode) and observed.st_uid == os.getuid() and observed.st_size == 0
            except (OSError, ValueError):
                return False
        return False


def safe_ancestors(path):
    if not path.is_absolute() or '..' in path.parts:
        raise ValueError('Expected absolute lexical path')
    for parent in path.parents:
        observed = parent.lstat()
        if not stat.S_ISDIR(observed.st_mode):
            raise ValueError('Non-directory or symlink ancestor: ' + str(parent))


def frozen_file(path, expected):
    safe_ancestors(path)
    observed = path.lstat()
    if not stat.S_ISREG(observed.st_mode) or observed.st_mode & 0o6000 or observed.st_size > 32 * 1024 * 1024:
        raise ValueError('Unsafe frozen file: ' + str(path))
    raw = path.read_bytes()
    if hashlib.sha256(raw).hexdigest() != expected:
        raise ValueError('Frozen source identity mismatch: ' + str(path))
    return raw


def bootstrap(repository):
    if repository != REPOSITORY or repository.resolve(strict=True) != repository or Path.cwd() != repository:
        raise ValueError('Unsupported repository path')
    if (sys.executable != HOST or tuple(sys.version_info[:2]) != (3, 12)
            or not sys.flags.isolated or not sys.flags.no_site or not sys.flags.dont_write_bytecode):
        raise ValueError('Use pinned host interpreter with -I -B -S')
    if dict(os.environ) != CLEAN_ENV:
        raise ValueError('Startup environment must be exactly PATH and LANG')
    frozen_file(Path(HOST), HOST_SHA)
    source = repository / 'evaluation/dependencies/postgres_controls'
    for name, expected in SOURCE_HASHES.items():
        frozen_file(source / name, expected)
    return source


def loaded_dependencies():
    return sorted(name for name in sys.modules if name.split('.')[0] in DEPENDENCIES)


def library_mappings():
    return sorted({line.split()[-1] for line in Path('/proc/self/maps').read_text().splitlines()
                   if 'libpq.so' in line})


def assert_unloaded():
    if loaded_dependencies() or library_mappings():
        raise GuardViolation('Dependencies or libpq loaded before activation')


def input_inventory(repository):
    roots = [NATIVE, HISTORY / 'native-archives', HISTORY / 'artifacts/wheels', SITE,
             WHEELS, repository / '.local/postgresql-16.16/root']
    inventory = {}
    for root in roots:
        safe_ancestors(root)
        if not stat.S_ISDIR(root.lstat().st_mode):
            raise ValueError('Input root is not a directory: ' + str(root))
        for path in sorted(root.rglob('*')):
            mode = path.lstat().st_mode
            name = str(path)
            if stat.S_ISLNK(mode):
                inventory[name] = {'kind': 'symlink', 'target': os.readlink(path)}
            elif stat.S_ISREG(mode):
                inventory[name] = {'kind': 'file', 'bytes': path.stat().st_size,
                                   'sha256': hashlib.sha256(path.read_bytes()).hexdigest()}
            elif stat.S_ISDIR(mode):
                inventory[name] = {'kind': 'directory'}
            else:
                raise ValueError('Unexpected retained input type: ' + name)
    return inventory


def process_socket_inventory():
    processes = []
    for process in Path('/proc').iterdir():
        if not process.name.isdecimal():
            continue
        try:
            executable = os.readlink(process / 'exe')
        except (OSError, PermissionError):
            continue
        if executable.startswith(str(NATIVE) + '/'):
            processes.append({'pid': int(process.name), 'executable': executable})
    sockets = [line for line in Path('/proc/net/unix').read_text().splitlines()
               if str(HISTORY) + '/' in line or str(LAB) + '/' in line]
    return {'historical_processes': sorted(processes, key=lambda item: item['pid']), 'lab_kernel_sockets': sorted(sockets)}


def load_test_module(source):
    spec = importlib.util.spec_from_file_location('historical_provenance_cases', source / 'test_qualify.py')
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


def verify_fixtures(module, repository):
    pg = module.pg
    inputs = pg.ProfileInputs('pgdg16-alias', repository / '.local/postgresql-16.16/root',
                              repository / 'eval/manifests/postgresql-pgdg16-alias.json', WHEELS, ENVIRONMENT)
    candidate = pg.verify_profile(inputs)
    sys.path.append(str(SITE))
    safe_ancestors(NATIVE)
    if not stat.S_ISDIR(NATIVE.lstat().st_mode) or NATIVE.lstat().st_uid != os.getuid():
        raise ValueError('Historical root must be owned and non-symlink')
    for path in NATIVE.rglob('*'):
        safe_ancestors(path)
    for path in [*(Path(name) for name in ARCHIVES[:3]),
                 *(HISTORY / 'artifacts/wheels' / name for name in
                   ('psycopg-3.3.9-py3-none-any.whl', 'psycopg_pool-3.3.3-py3-none-any.whl'))]:
        safe_ancestors(path)
        if not stat.S_ISREG(path.lstat().st_mode):
            raise ValueError('Historical archive/wheel must be a regular file: ' + str(path))
    history = pg.verify_inputs(NATIVE, repository / 'docs/phase0/execution/resume-02/native-artifacts.json')
    return {'python_binding': candidate.provenance, 'historical_binding': history}


def activate_history(guard):
    guard.activate()
    os.environ['PSYCOPG_IMPL'] = 'python'
    retained = ctypes.CDLL(LIBRARY)
    try:
        os.environ['LD_LIBRARY_PATH'] = LIBRARY_DIR
        import psycopg
    finally:
        os.environ.pop('LD_LIBRARY_PATH', None)
    reused = ctypes.CDLL('libpq.so.5')
    if reused._handle != retained._handle:
        raise ValueError('SONAME load did not reuse verified historical handle')
    if psycopg.pq.version() != 160015 or psycopg.pq.__impl__ != 'python' or library_mappings() != [LIBRARY]:
        raise ValueError('Historical client identity mismatch')
    return retained, reused


def write_receipt(path, data):
    safe_ancestors(path)
    with path.open('x') as output:
        json.dump(data, output, indent=2)
        output.write('\n')


def run_child(repository, case, receipt):
    source = bootstrap(repository)
    phase = 'positive' if case == POSITIVE_CASE else 'negative'
    if case not in NEGATIVE_CASES + (POSITIVE_CASE,):
        raise ValueError('Unknown immutable test case')
    assert_unloaded()
    guard = ExecutionGuard(phase)
    sys.addaudithook(guard)
    report = {'case': case, 'phase': phase, 'started_utc': datetime.now(timezone.utc).isoformat(),
              'source_hashes': SOURCE_HASHES, 'host_sha256': HOST_SHA, 'status': 'failed'}
    before = None
    baseline_processes = process_socket_inventory()
    try:
        module = load_test_module(source)
        report['provenance'] = verify_fixtures(module, repository)
        assert_unloaded()
        before = input_inventory(repository)
        report['input_inventory_before'] = before
        report['process_socket_before'] = baseline_processes
        if baseline_processes['historical_processes']:
            raise ValueError('A historical PostgreSQL executable is already running')
        handles = activate_history(guard) if phase == 'positive' else None
        LAB.mkdir(mode=0o700, parents=True, exist_ok=True)
        safe_ancestors(LAB / 'child')
        output = io.StringIO()
        result = unittest.TextTestRunner(stream=output, verbosity=2).run(
            unittest.TestSuite([module.ProvenanceBoundary(case)]))
        report['test_output'] = output.getvalue()
        report['tests_run'] = result.testsRun
        if not result.wasSuccessful() or result.testsRun != 1:
            raise ValueError('Original provenance case failed')
        if phase == 'negative':
            assert_unloaded()
        else:
            if library_mappings() != [LIBRARY]:
                raise ValueError('Historical library mapping changed')
            report['libpq'] = {'version': 160015, 'mapping': library_mappings(),
                               'soname_handle_reused': handles[0]._handle == handles[1]._handle}
        report['status'] = 'passed'
    except Exception as error:
        report['error'] = {'type': type(error).__name__, 'message': str(error)}
    finally:
        try:
            if before is not None:
                after = input_inventory(repository)
                report['input_inventory_after'] = after
                if after != before:
                    raise ValueError('Retained inputs changed during test')
            report['process_socket_after'] = process_socket_inventory()
            if report['process_socket_after'] != baseline_processes:
                raise ValueError('Historical process or lab socket inventory changed')
            guard.finish()
        except Exception as error:
            report['status'] = 'failed'
            report['finalization_error'] = {'type': type(error).__name__, 'message': str(error)}
        report['audit_allowed'] = guard.allowed
        report['audit_violations'] = guard.violations
        report['dependency_modules'] = loaded_dependencies()
        write_receipt(receipt, report)
    return 0 if report['status'] == 'passed' else 1


def run_all(repository, output):
    bootstrap(repository)
    safe_ancestors(output)
    output.mkdir(mode=0o700)
    report = {'status': 'failed', 'cases': [], 'source_hashes': SOURCE_HASHES,
              'scope': 'Historical provenance tests only; no PostgreSQL server execution or dependency acceptance'}
    for case in NEGATIVE_CASES + (POSITIVE_CASE,):
        receipt = output / (case + '.json')
        command = [HOST, '-I', '-B', '-S', str(Path(__file__).resolve()), '--repository', str(repository),
                   '--case', case, '--receipt', str(receipt)]
        with (output / (case + '.stdout')).open('xb') as stdout, (output / (case + '.stderr')).open('xb') as stderr:
            try:
                result = subprocess.run(command, env=CLEAN_ENV, cwd=repository, stdout=stdout, stderr=stderr, timeout=120)
                code = result.returncode
            except subprocess.TimeoutExpired:
                code = 'timeout'
        item = {'case': case, 'command': command, 'exit_code': code, 'receipt': str(receipt)}
        report['cases'].append(item)
        if code != 0 or not receipt.is_file() or json.loads(receipt.read_text()).get('status') != 'passed':
            break
    else:
        report['status'] = 'passed'
    write_receipt(output / 'summary.json', report)
    print(json.dumps({'status': report['status'], 'cases_completed': len(report['cases']), 'output': str(output)}))
    return 0 if report['status'] == 'passed' else 1


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--repository', type=Path, default=REPOSITORY)
    parser.add_argument('--output', type=Path)
    parser.add_argument('--case', choices=NEGATIVE_CASES + (POSITIVE_CASE,))
    parser.add_argument('--receipt', type=Path)
    args = parser.parse_args()
    if args.case:
        if args.receipt is None or args.output is not None:
            parser.error('A child case requires only --receipt')
        return run_child(args.repository, args.case, args.receipt)
    if args.output is None or args.receipt is not None:
        parser.error('A full run requires only --output')
    return run_all(args.repository, args.output)


if __name__ == '__main__':
    raise SystemExit(main())
