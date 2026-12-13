import time
START = time.monotonic()
import json
import sys

def emit(stage, event, **details):
    print(json.dumps({"stage": stage, "event": event, "elapsed": round(time.monotonic() - START, 6), **details}, sort_keys=True), file=sys.stderr, flush=True)

emit("probe", "start")
if len(sys.argv) > 1 and sys.argv[1] == "fixture":
    emit("fixture", "ready")
    while True:
        time.sleep(1)

emit("module", "start")
import importlib.util
from pathlib import Path
ROOT = Path('/home/mars/Desktop/projects/raggard')
SCRIPT = ROOT / 'evaluation/dependencies/postgres_controls/qualify.py'
spec = importlib.util.spec_from_file_location('pg_startup_diagnostic', SCRIPT)
pg = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = pg
spec.loader.exec_module(pg)
emit("module", "complete")

counts = {}
def observe(name):
    original = getattr(pg, name)
    def wrapped(*args, **kwargs):
        emit(name, "start")
        result = original(*args, **kwargs)
        emit(name, "complete", counts=counts)
        return result
    setattr(pg, name, wrapped)

for name in ('candidate_manifest', 'candidate_snapshot', 'verify_candidate_artifacts', 'tree_members'):
    observe(name)

for name in ('strict_bytes', 'checked_member'):
    def counted(name=name, original=getattr(pg, name)):
        def wrapped(*args, **kwargs):
            started = time.monotonic()
            try:
                return original(*args, **kwargs)
            finally:
                record = counts.setdefault(name, {"calls": 0, "inclusive_seconds": 0.0})
                record['calls'] += 1
                record['inclusive_seconds'] += time.monotonic() - started
                if name == 'strict_bytes' and record['calls'] % 128 == 0:
                    emit(name, "progress", counts=counts)
        return wrapped
    setattr(pg, name, counted())

original_run = pg.subprocess.run
def subprocess_run(*args, **kwargs):
    command = args[0] if args else kwargs['args']
    emit('subprocess', 'start', argv=command, counts=counts)
    result = original_run(*args, **kwargs)
    emit('subprocess', 'complete', returncode=result.returncode, counts=counts)
    return result
pg.subprocess.run = subprocess_run
inputs = pg.ProfileInputs('pgdg16-alias', ROOT / '.local/postgresql-16.16/root', ROOT / 'eval/manifests/postgresql-pgdg16-alias.json', Path('/tmp/raggard-pg-profile-03/wheels'), Path('/tmp/raggard-pg-profile-03/venv'))
emit('verify_profile', 'start')
verified = pg.verify_profile(inputs)
emit('verify_profile', 'complete', counts=counts, native_members=verified.provenance['native_member_count'])
print(json.dumps({'profile': verified.inputs.profile, 'candidate_packages_loaded': any(name in sys.modules for name in ('psycopg', 'psycopg_pool', 'typing_extensions')), 'verification_only': True}), flush=True)
