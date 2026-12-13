import argparse
import ast
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import re
import stat
import subprocess
import sys
import time

ROOT = Path('/home/mars/Desktop/projects/raggard')
SOURCE = ROOT / 'evaluation/dependencies/postgres_controls/qualify.py'
SOURCE_SHA = '83c5a97829943d7b5538280f64c729d4157598708ebca4bb792b1936ca715740'
HOST = Path('/usr/bin/python3.12')
HOST_SHA = '6aadb2fdb67d93edade833a074619e6be6b060d25ef47b0cebb6f0aa952bd410'
LAB = Path('/tmp/raggard-resume-05/pg-lab')
CLEAN = {'PATH': '/usr/bin:/bin', 'LANG': 'C.UTF-8'}
FUNCTION_STAGES = ('verify_begin', 'verify_end', 'activate_begin', 'activate_end',
                   'imports_begin', 'imports_end', 'identity_begin', 'identity_end',
                   'loop_begin', 'main_error', 'close_begin', 'close_end',
                   'loop_exception', 'loop_exit', 'cleanup_end')
STAGES = ('child_start', 'module_begin', 'module_end', *FUNCTION_STAGES,
          'loop_return', 'child_result')


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def check_bootstrap(expected_script):
    if digest(HOST) != HOST_SHA:
        raise ValueError('Host hash mismatch')
    if not re.fullmatch('[0-9a-f]{64}', expected_script) or digest(Path(__file__).resolve()) != expected_script:
        raise ValueError('Diagnostic script hash mismatch')
    if Path(sys.executable).resolve() != HOST or not (sys.flags.isolated and sys.flags.dont_write_bytecode and sys.flags.no_site):
        raise ValueError('Pinned isolated host required')
    if dict(os.environ) != CLEAN:
        raise ValueError('Clean launcher environment required')


def source_bytes():
    raw = SOURCE.read_bytes()
    if hashlib.sha256(raw).hexdigest() != SOURCE_SHA:
        raise ValueError('Qualifier source hash mismatch')
    return raw


def load_qualifier():
    raw = source_bytes()
    spec = importlib.util.spec_from_file_location('timing19_qualifier', SOURCE)
    pg = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = pg
    exec(compile(raw, str(SOURCE), 'exec'), pg.__dict__)
    return pg


def strip_markers(text):
    return ''.join(line for line in text.splitlines(keepends=True)
                   if not re.fullmatch(r"\s*_timing19\('[a-z_]+'\)\n", line))


def insert_markers(original):
    insertions = [
        ('    verified = verify_profile(inputs)\n', 'verify_begin', 'verify_end'),
        ('    libpq_handle = activate_profile(verified)\n', 'activate_begin', 'activate_end'),
        ('    import psycopg\n', 'imports_begin', None),
        ('    from psycopg_pool import AsyncConnectionPool\n', None, 'imports_end'),
        ('    loaded = sorted({line.split()[-1] for line in Path("/proc/self/maps").read_text().splitlines() if "libpq.so" in line})\n', 'identity_begin', None),
        ('                          inputs.native_root / "usr/lib/x86_64-linux-gnu/libpq.so.5.16")\n', None, 'identity_end'),
        ('        emit("main_error")\n', 'main_error', None),
        ('                await pool.close(timeout=0.5)\n', 'close_begin', 'close_end'),
        ('    try:\n        asyncio.run(main())\n', 'loop_begin', 'loop_return'),
        ('    except RuntimeError as exc:\n', None, 'loop_exception'),
        ('        stopped.set()\n', 'loop_exit', None),
        ('        thread.join(timeout=1)\n', None, 'cleanup_end'),
    ]
    derived = original
    for anchor, before, after in insertions:
        if derived.count(anchor) != 1:
            raise ValueError('Missing or duplicate instrumentation anchor')
        indent = len(anchor) - len(anchor.lstrip())
        before_line = (' ' * indent + f"_timing19('{before}')\n") if before else ''
        after_indent = 8 if after in ('loop_return', 'loop_exception') else (4 if after == 'identity_end' else indent)
        after_line = (' ' * after_indent + f"_timing19('{after}')\n") if after else ''
        derived = derived.replace(anchor, before_line + anchor + after_line, 1)
    if strip_markers(derived) != original:
        raise ValueError('Instrumentation changed original source')
    if ast.dump(ast.parse(strip_markers(derived))) != ast.dump(ast.parse(original)):
        raise ValueError('Instrumentation changed original AST')
    return derived


def instrument(raw):
    if hashlib.sha256(raw).hexdigest() != SOURCE_SHA:
        raise ValueError('Qualifier source hash mismatch')
    tree = ast.parse(raw)
    functions = [node for node in tree.body if isinstance(node, ast.FunctionDef) and node.name == 'stalled_child']
    if len(functions) != 1:
        raise ValueError('Expected one stalled_child function')
    fn = functions[0]
    original = ''.join(raw.decode().splitlines(keepends=True)[fn.lineno - 1:fn.end_lineno])
    return original, insert_markers(original)


def emit(stage):
    if stage not in STAGES:
        raise ValueError('Unknown diagnostic stage')
    print(json.dumps({'stage': stage, 'monotonic_ns': time.monotonic_ns()}), file=sys.stderr, flush=True)


def install(pg, raw, recorder=emit):
    original, derived = instrument(raw)
    errors = []
    def observe(stage):
        try:
            recorder(stage)
        except Exception as exc:
            if stage not in FUNCTION_STAGES[8:] and stage != 'loop_return':
                raise
            errors.append({'stage': stage, 'error_type': type(exc).__name__})
    pg._timing19 = observe
    exec(compile(derived, str(Path(__file__).resolve()) + ':derived-stalled-child', 'exec'), pg.__dict__)
    return {'original_function_sha256': hashlib.sha256(original.encode()).hexdigest(),
            'derived_function_sha256': hashlib.sha256(derived.encode()).hexdigest(),
            'exact_strip_parity': strip_markers(derived) == original, 'observer_errors': errors}


def check_run(run, child):
    if run != run.resolve() or run.parent != LAB or not re.fullmatch(r'timing19-[a-zA-Z0-9-]+', run.name):
        raise ValueError('Fresh direct timing19 lab child required')
    if run.exists() != child or (child and not stat.S_ISDIR(run.lstat().st_mode)):
        raise ValueError('Invalid existing diagnostic directory')
    return run


def assess(events):
    last = -1
    stages = []
    for event in events:
        if set(event) != {'stage', 'monotonic_ns'} or event['stage'] not in STAGES or type(event['monotonic_ns']) is not int or event['monotonic_ns'] < last:
            raise ValueError('Invalid diagnostic event')
        last = event['monotonic_ns']
        stages.append(event['stage'])
    relevant = [stage for stage in stages if stage in FUNCTION_STAGES]
    return {'function_complete': bool(relevant) and relevant[-1] == 'cleanup_end',
            'last_stage': stages[-1] if stages else None,
            'diagnostic_only': True, 'qualification_acceptance': 'not_evaluated'}


def collect_receipt(run, record, binding):
    events = []
    for line in (run / 'probe.stderr').read_text().splitlines():
        try:
            event = json.loads(line)
        except json.JSONDecodeError:
            continue
        if isinstance(event, dict) and 'stage' in event:
            events.append(event)
    peer = run / 'peer/.s.PGSQL.55434'
    kernel_lines = Path('/proc/net/unix').read_text().splitlines()
    socket_present = peer.exists()
    return {**record, **assess(events), 'events': events, 'binding': binding,
            'socket_path_present': socket_present,
            'socket_path_is_socket': stat.S_ISSOCK(peer.lstat().st_mode) if socket_present else False,
            'kernel_socket_present': any(line.split()[-1:] == [str(peer)] for line in kernel_lines),
            'cleanup_scope': 'Original supervisor waited for child; exact socket state only. No independent whole-process-group census.'}


def supervise(pg, run, expected_script):
    check_run(run, False)
    run.mkdir(mode=0o700)
    threads = len(subprocess.run(['/usr/bin/ps', '-u', str(os.getuid()), '-L', '--no-headers'],
                                 env=CLEAN, capture_output=True, check=True).stdout.splitlines())
    command = ['/usr/bin/prlimit', '--as=1073741824', '--cpu=60', '--nofile=256',
               f'--nproc={threads + 64}', '--fsize=268435456', '--', str(HOST), '-I', '-B', '-S',
               str(Path(__file__).resolve()), '--child', '--run', str(run), '--sha256', expected_script]
    original, derived = instrument(source_bytes())
    binding = {'qualifier_sha256': SOURCE_SHA, 'host_sha256': HOST_SHA, 'observer_sha256': expected_script,
               'original_function_sha256': hashlib.sha256(original.encode()).hexdigest(),
               'derived_function_sha256': hashlib.sha256(derived.encode()).hexdigest(), 'exact_strip_parity': True}
    record = pg.process(command, CLEAN, run, 'probe', 3)
    receipt = collect_receipt(run, record, binding)
    (run / 'result.json').write_text(json.dumps(receipt, indent=2) + '\n')
    print(json.dumps(receipt, indent=2))
    return 0


def child(pg, run):
    check_run(run, True)
    binding = install(pg, source_bytes())
    result = pg.main(['--profile', 'pgdg16-alias', '--native-root', str(ROOT / '.local/postgresql-16.16/root'),
                      '--native-manifest', str(ROOT / 'eval/manifests/postgresql-pgdg16-alias.json'),
                      '--wheel-directory', '/tmp/raggard-pg-profile-03/wheels',
                      '--python-environment', '/tmp/raggard-pg-profile-03/venv',
                      '--stalled-child', str(run / 'peer'), '--managed'])
    if binding['observer_errors']:
        raise RuntimeError('Diagnostic recording failed after owned cleanup')
    emit('child_result')
    return result


def main():
    parser = argparse.ArgumentParser(description='Diagnostic only: unchanged three-second managed-stall observation')
    parser.add_argument('--run', type=Path, required=True)
    parser.add_argument('--sha256', required=True)
    parser.add_argument('--child', action='store_true')
    args = parser.parse_args()
    check_bootstrap(args.sha256)
    if args.child:
        emit('child_start');emit('module_begin')
    pg = load_qualifier()
    if args.child:
        emit('module_end')
        return child(pg, args.run)
    return supervise(pg, args.run, args.sha256)


if __name__ == '__main__':
    raise SystemExit(main())
