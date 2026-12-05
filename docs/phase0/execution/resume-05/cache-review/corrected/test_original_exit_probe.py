import importlib.util
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

SOURCE = Path('/tmp/raggard-resume-05/cache/evaluation/dependencies/cache_containment/qualify.py')
ROOT = Path('/tmp/raggard-resume-05/cache-review/corrected')
LAB = ROOT
spec = importlib.util.spec_from_file_location('review_qualify', SOURCE)
q = importlib.util.module_from_spec(spec)
spec.loader.exec_module(q)


class SyntheticSocket:
    def __enter__(self): return self
    def __exit__(self, *args): pass
    def bind(self, *args): pass
    def listen(self, *args): pass
    def settimeout(self, *args): pass
    def getsockname(self): return ('127.0.0.1', 54321)
    def accept(self): return SyntheticSocket(), None
    def sendall(self, *args): pass
    def recv(self, *args): return b'RAGGARD_SYNTHETIC_LISTENER'


class ExitContractTests(unittest.TestCase):
    def test_boundary_setup_failure_exits_two(self):
        raw = json.loads(Path('/tmp/raggard-resume-05/cache-lab/review-02-approved/boundary.stdout.log').read_text())
        raw['case']['observed_effect']['network_error'] = {'type': 'PermissionError', 'errno': 1}
        dest = Path(tempfile.mkdtemp(prefix='exit-contract-', dir=ROOT)) / 'evidence'
        owned_scratch = Path(tempfile.mkdtemp(prefix='review-exit-contract-scratch-', dir=LAB))
        child = {'argv': ['synthetic-child-record'], 'exit_code': 0, 'capture_failure': None,
                 'elapsed_seconds': 0, 'stdout': json.dumps(raw), 'stderr': ''}
        with patch.object(sys, 'argv', ['qualify.py', '--python', '/tmp/raggard-resume-02/candidate-venv/bin/python', '--evidence-dir', str(dest)]), \
             patch.object(q, 'source_inventory', return_value={'review_note': 'source inventory replaced to isolate CLI exit contract'}), \
             patch.object(q.socket, 'socket', return_value=SyntheticSocket()), \
             patch.object(q.socket, 'create_connection', return_value=SyntheticSocket()), \
             patch.object(q.tempfile, 'mkdtemp', return_value=str(owned_scratch)), \
             patch.object(q, 'capture_child', return_value=child):
            result = q.main()
        evidence = json.loads((dest / 'evidence.json').read_text())
        receipt = {'source': str(SOURCE), 'source_sha256': q.sha256(SOURCE),
                   'exit_code': result, 'report_status': evidence['status'],
                   'boundary_outcome': evidence['cases'][0]['outcome'],
                   'evidence_path': str(dest / 'evidence.json'),
                   'scope': 'CLI orchestration test with injected child result and fake synthetic sockets; no namespace claim'}
        (ROOT / 'exit-contract-result.json').write_text(json.dumps(receipt, indent=2) + '\n')
        self.assertEqual(evidence['status'], 'setup_failure')
        self.assertEqual(result, 2, 'setup_failure must use the documented CLI exit code 2')


if __name__ == '__main__':
    unittest.main()
