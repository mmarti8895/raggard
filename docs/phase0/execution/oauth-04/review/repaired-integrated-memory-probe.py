import ctypes
import importlib.util
import json
import resource
from pathlib import Path
spec = importlib.util.spec_from_file_location('review_oauth', '/tmp/raggard-oauth-04/review/repaired/oauth_eval.py')
app = importlib.util.module_from_spec(spec)
spec.loader.exec_module(app)
app._protect_process()
locked = next(int(line.split()[1]) for line in Path('/proc/self/status').read_text().splitlines() if line.startswith('VmLck:'))
print(json.dumps({'integrated_guard_passed': True, 'core_limits': resource.getrlimit(resource.RLIMIT_CORE), 'dumpable': ctypes.CDLL(None).prctl(3, 0, 0, 0, 0), 'locked_kib': locked}))
