"""Credential-free behavioral tests; irreversible controls stay in children."""

import json
from pathlib import Path
import subprocess
import sys
import textwrap
import unittest


MODULE_DIR = str(Path(__file__).resolve().parent)
DENIAL = "Credential memory protection unavailable."
PRELUDE = f"""
import ctypes
import json
import mmap
from pathlib import Path
import resource
import sys
from unittest.mock import patch
sys.path.insert(0, {MODULE_DIR!r})
from memory_guard import protect_process

def locked_kib():
    for line in Path('/proc/self/status').read_text().splitlines():
        if line.startswith('VmLck:'):
            return int(line.split()[1])
    raise AssertionError('Kernel lock accounting unavailable')

def mapping_locked_kib(allocation):
    address = ctypes.addressof(ctypes.c_char.from_buffer(allocation))
    selected = False
    for line in Path('/proc/self/smaps').read_text().splitlines():
        if '-' in line.split()[0]:
            start, end = line.split()[0].split('-')
            selected = int(start, 16) <= address < int(end, 16)
        elif selected and line.startswith('Locked:'):
            return int(line.split()[1])
    raise AssertionError('Allocation lock accounting unavailable')

def attempt():
    try:
        protect_process()
    except RuntimeError as error:
        return {{'error': str(error), 'credential_step_reached': False}}
    return {{'error': None, 'credential_step_reached': True}}
"""


class MemoryGuardTests(unittest.TestCase):
    def run_child(self, code):
        result = subprocess.run(
            [sys.executable, "-I", "-B", "-c", PRELUDE + textwrap.dedent(code)],
            text=True,
            capture_output=True,
            timeout=15,
            check=False,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stderr, "")
        return json.loads(result.stdout)

    def assert_denied(self, result):
        self.assertEqual(
            result,
            {"error": DENIAL, "credential_step_reached": False},
        )

    def test_real_kernel_protects_current_and_future_memory(self):
        result = self.run_child("""
            existing = mmap.mmap(-1, 1024 * 1024,
                flags=mmap.MAP_PRIVATE | mmap.MAP_ANONYMOUS)
            existing[0] = 23
            evidence = protect_process()
            current_mapping_locked = mapping_locked_kib(existing)
            before = locked_kib()
            allocation = mmap.mmap(-1, 1024 * 1024,
                flags=mmap.MAP_PRIVATE | mmap.MAP_ANONYMOUS)
            allocation[0] = 23
            allocation[-1] = 42
            after = locked_kib()
            print(json.dumps({
                'evidence': evidence,
                'core_limits': resource.getrlimit(resource.RLIMIT_CORE),
                'dumpable': ctypes.CDLL(None).prctl(3, 0, 0, 0, 0),
                'before_kib': before,
                'current_mapping_locked_kib': current_mapping_locked,
                'future_locked_kib': after - before,
                'future_mapping_locked_kib': mapping_locked_kib(allocation),
                'allocation_values': [allocation[0], allocation[-1]],
            }))
        """)
        self.assertEqual(result["core_limits"], [0, 0])
        self.assertEqual(result["dumpable"], 0)
        self.assertGreater(result["before_kib"], 0)
        self.assertGreaterEqual(result["current_mapping_locked_kib"], 1024)
        self.assertGreaterEqual(result["future_locked_kib"], 1024)
        self.assertGreaterEqual(result["future_mapping_locked_kib"], 1024)
        self.assertEqual(result["allocation_values"], [23, 42])
        evidence = result["evidence"]
        self.assertEqual(evidence["core_soft_limit"], 0)
        self.assertEqual(evidence["core_hard_limit"], 0)
        self.assertEqual(evidence["dumpable"], 0)
        self.assertEqual(evidence["resume_device_configured"], False)
        self.assertGreater(evidence["locked_kib"], 0)
        self.assertTrue(all(type(value) in (int, bool) for value in evidence.values()))

    def test_zero_memory_lock_limit_denies_before_credential_step(self):
        self.assert_denied(self.run_child("""
            resource.setrlimit(resource.RLIMIT_MEMLOCK, (0, 0))
            print(json.dumps(attempt()))
        """))

    def test_active_or_invalid_resume_device_denies(self):
        for content in ("8:2\n", "", "unknown\n", "0:0\n8:2\n"):
            with self.subTest(content=content):
                self.assert_denied(self.run_child(f"""
                    read_text = Path.read_text
                    def read(path, *args, **kwargs):
                        if str(path) == '/sys/power/resume':
                            return {content!r}
                        return read_text(path, *args, **kwargs)
                    with patch.object(Path, 'read_text', read):
                        result = attempt()
                    print(json.dumps(result))
                """))

    def test_unavailable_resume_check_denies_without_error_details(self):
        self.assert_denied(self.run_child("""
            read_text = Path.read_text
            def read(path, *args, **kwargs):
                if str(path) == '/sys/power/resume':
                    raise OSError('SYNTHETIC_PRIVATE_HOST_DETAIL')
                return read_text(path, *args, **kwargs)
            with patch.object(Path, 'read_text', read):
                result = attempt()
            print(json.dumps(result))
        """))

    def test_unsupported_platform_denies(self):
        self.assert_denied(self.run_child("""
            with patch.object(sys, 'platform', 'unsupported'):
                result = attempt()
            print(json.dumps(result))
        """))

    def test_failed_dumpability_control_denies(self):
        for failed_operation in (3, 4):
            with self.subTest(failed_operation=failed_operation):
                self.assert_denied(self.run_child(f"""
                    libc = ctypes.CDLL(None)
                    class FailingCall:
                        def __call__(self, operation, *args):
                            if operation == {failed_operation}:
                                return -1
                            return libc.prctl(operation, *args)
                    class LibcBoundary:
                        prctl = FailingCall()
                        mlockall = libc.mlockall
                    with patch.object(ctypes, 'CDLL', return_value=LibcBoundary()):
                        result = attempt()
                    print(json.dumps(result))
                """))

    def test_unproven_memory_lock_accounting_denies(self):
        for status in ('Name:\tpython\n', 'VmLck:\t0 kB\n',
                       'VmLck:\t10 bytes\n', 'VmLck:\tinvalid kB\n'):
            with self.subTest(status=status):
                self.assert_denied(self.run_child(f"""
                    read_text = Path.read_text
                    def read(path, *args, **kwargs):
                        if str(path) == '/proc/self/status':
                            return {status!r}
                        return read_text(path, *args, **kwargs)
                    with patch.object(Path, 'read_text', read):
                        result = attempt()
                    print(json.dumps(result))
                """))


if __name__ == "__main__":
    unittest.main(verbosity=2)
