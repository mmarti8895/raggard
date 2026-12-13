import importlib.util
import json
import os
from pathlib import Path
import signal
import sys
import tempfile
import time
from unittest.mock import patch

source = Path('/tmp/raggard-pg-namespace-12/implementation/namespace.py')
spec = importlib.util.spec_from_file_location('review_namespace_cleanup', source)
n = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = n
spec.loader.exec_module(n)
owned_pid = None
with tempfile.TemporaryDirectory(prefix='rg-namespace-cleanup-interrupt-') as directory:
    root = Path(directory)
    ready = root / 'ready'
    code = 'import signal,time;from pathlib import Path;signal.signal(signal.SIGTERM,signal.SIG_IGN);Path(' + repr(str(ready)) + ').write_text("ready");time.sleep(30)'
    def on_started(pid):
        global owned_pid
        owned_pid = pid
        deadline = time.monotonic() + 3
        while not ready.exists() and time.monotonic() < deadline:
            time.sleep(0.005)
        assert ready.exists()
    def signal_during_cleanup(pid):
        raise n.RunInterrupted(signal.SIGINT)
    try:
        with patch.object(n, 'group_exists', side_effect=signal_during_cleanup):
            try:
                n.supervise([sys.executable, '-I', '-B', '-S', '-c', code], n.CLEAN_ENV, root, 'probe', 0.1, on_started)
            except n.RunInterrupted as error:
                raised = error.signum
        alive = Path('/proc', str(owned_pid)).exists()
        receipt_missing = not (root / 'probe.process.json').exists()
        assert raised == signal.SIGINT and alive and receipt_missing
        result = {'finding': 'Signal during supervisor cleanup escapes before process receipt and escalation',
                  'scope': 'Synthetic signal-handler exception at first cleanup group check; inert child ignores SIGTERM. No selected/native/server code.',
                  'propagated_signal': raised, 'owned_child_alive_after_supervisor_exit': alive,
                  'process_receipt_missing': receipt_missing, 'owned_pid': owned_pid}
    finally:
        if owned_pid is not None:
            try:
                os.kill(owned_pid, signal.SIGKILL)
            except ProcessLookupError:
                pass
            os.waitpid(owned_pid, 0)
    result['reviewer_reaped_owned_inert_child'] = not Path('/proc', str(owned_pid)).exists()
Path('/tmp/raggard-pg-namespace-12/reviewer/cleanup-interrupt.json').write_text(json.dumps(result, indent=2) + '\n')
print(json.dumps(result, indent=2))
