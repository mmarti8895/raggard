import importlib.util
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

MODULE = Path(__file__).with_name('historical_tests.py')
spec = importlib.util.spec_from_file_location('historical_tests', MODULE)
h = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = h
spec.loader.exec_module(h)


class GuardBehavior(unittest.TestCase):
    def guard(self, phase='negative'):
        return h.ExecutionGuard(phase)

    def event(self, guard, argv, env=None, executable=None, cwd=None):
        guard('subprocess.Popen', (executable or argv[0], argv, cwd, env))

    def test_all_exact_archive_reads_permitted(self):
        g = self.guard()
        for archive in h.ARCHIVES:
            self.event(g, ['/usr/bin/dpkg-deb', '--fsys-tarfile', archive], h.ARCHIVE_ENV)
        g.finish()
        self.assertEqual(len(g.allowed), 6)

    def test_discovery_and_sentinel_templates_permitted_only_after_verification(self):
        g = self.guard('positive')
        for argv, env in [(['/sbin/ldconfig', '-p'], {'LC_ALL': 'C', 'LANG': 'C'}),
                          (['ld', '-t', '-L', h.LIBRARY_DIR, '-o', '/dev/null', '-lpq'], None),
                          (['/usr/bin/objdump', '-p', '-j', '.dynamic', h.LIBRARY_ALIAS], None),
                          (['ps', '-u', str(os.getuid()), '-L', '--no-headers'], None)]:
            with self.subTest(argv=argv):
                denied = self.guard('positive')
                with self.assertRaises(h.GuardViolation):
                    self.event(denied, argv, env)
        g.activate()
        with unittest.mock.patch.dict(os.environ, h.discovery_environment(), clear=True):
            self.event(g, ['/sbin/ldconfig', '-p'], {'LC_ALL': 'C', 'LANG': 'C'})
            self.event(g, ['ld', '-t', '-L', h.LIBRARY_DIR, '-o', '/dev/null', '-lpq'])
            self.event(g, ['/usr/bin/objdump', '-p', '-j', '.dynamic', h.LIBRARY_ALIAS])
        with unittest.mock.patch.dict(os.environ, h.runtime_environment(), clear=True):
            self.event(g, ['ps', '-u', str(os.getuid()), '-L', '--no-headers'])
        g.finish()
        self.assertEqual(len(g.allowed), 4)

    def test_gcc_output_must_be_observed_exclusive_tempfile(self):
        g = self.guard('positive')
        g.activate()
        with tempfile.TemporaryDirectory(prefix='rg-history-guard-') as root:
            output = str(Path(root) / 'probe')
            with self.assertRaises(h.GuardViolation):
                self.event(g, ['/usr/bin/gcc', '-Wl,-t', '-o', output, '-lpq'], h.discovery_environment(True))
            g = self.guard('positive')
            g.activate()
            g('tempfile.mkstemp', (output,))
            Path(output).write_bytes(b'')
            self.event(g, ['/usr/bin/gcc', '-Wl,-t', '-o', output, '-lpq'], h.discovery_environment(True))
            g.finish()

    def test_altered_templates_aliases_wrappers_and_environment_denied(self):
        cases = [(['/bin/sh', '-c', 'true'], None, None),
                 (['prlimit', '--', '/tmp/postgres'], None, None),
                 (['./ps', '-u', str(os.getuid()), '-L', '--no-headers'], None, None),
                 (['/tmp/ps-alias', '-u', str(os.getuid()), '-L', '--no-headers'], None, None),
                 (['/usr/bin/dpkg-deb', '--extract', h.ARCHIVES[0]], h.ARCHIVE_ENV, None),
                 (['/usr/bin/dpkg-deb', '--fsys-tarfile', '/tmp/other.deb'], h.ARCHIVE_ENV, None),
                 (['/usr/bin/dpkg-deb', '--fsys-tarfile', h.ARCHIVES[0]], {'PATH': '/tmp', 'LANG': 'C'}, None),
                 (['/usr/bin/dpkg-deb', '--fsys-tarfile', h.ARCHIVES[0]], h.ARCHIVE_ENV, '/tmp/dpkg-alias')]
        for argv, env, executable in cases:
            with self.subTest(argv=argv, env=env, executable=executable):
                g = self.guard('positive')
                g.activate()
                with self.assertRaises(h.GuardViolation):
                    self.event(g, argv, env, executable)
                with self.assertRaises(h.GuardViolation):
                    g.finish()

    def test_malformed_audit_arguments_fail_closed(self):
        for event, args in [('subprocess.Popen', ()), ('subprocess.Popen', ('ps', 'ps', None, None)),
                            ('subprocess.Popen', ('ps', [object()], None, None)),
                            ('ctypes.dlopen', ()), ('import', ()), ('tempfile.mkstemp', ())]:
            with self.subTest(event=event, args=args):
                g = self.guard()
                with self.assertRaises(h.GuardViolation):
                    g(event, args)
                with self.assertRaises(h.GuardViolation):
                    g.finish()

    def test_negative_dependencies_and_libraries_denied(self):
        for event, args in [('import', ('psycopg', None, [], [], [])),
                            ('import', ('psycopg.pq', None, [], [], [])),
                            ('import', ('psycopg_pool', None, [], [], [])),
                            ('import', ('typing_extensions', None, [], [], [])),
                            ('ctypes.dlopen', (h.LIBRARY,))]:
            with self.subTest(event=event):
                g = self.guard()
                with self.assertRaises(h.GuardViolation):
                    g(event, args)
                with self.assertRaises(h.GuardViolation):
                    g.finish()

    def test_positive_exact_library_and_host_libc_only_after_activation(self):
        g = self.guard('positive')
        with self.assertRaises(h.GuardViolation):
            g('ctypes.dlopen', (h.LIBRARY,))
        g = self.guard('positive')
        g.activate()
        for name in (h.LIBRARY, 'libpq.so.5', 'libc.so.6'):
            g('ctypes.dlopen', (name,))
        g.finish()
        with self.assertRaises(h.GuardViolation):
            g('ctypes.dlopen', ('/tmp/other.so',))

    def test_direct_process_routes_denied(self):
        for event in ('os.system', 'os.exec', 'os.posix_spawn', 'os.spawn', 'os.fork', 'os.forkpty'):
            g = self.guard('positive')
            g.activate()
            with self.assertRaises(h.GuardViolation):
                g(event, ('synthetic',))
            with self.assertRaises(h.GuardViolation):
                g.finish()

    def test_frozen_source_rejects_altered_bytes_symlink_and_parent_alias(self):
        import hashlib
        with tempfile.TemporaryDirectory(prefix='rg-history-source-') as root:
            root = Path(root)
            source = root / 'source.py'
            raw = b'synthetic inert source\n'
            source.write_bytes(raw)
            expected = hashlib.sha256(raw).hexdigest()
            self.assertEqual(h.frozen_file(source, expected), raw)
            source.write_bytes(raw + b'altered')
            with self.assertRaisesRegex(ValueError, 'identity mismatch'):
                h.frozen_file(source, expected)
            source.write_bytes(raw)
            alias = root / 'alias.py'
            alias.symlink_to(source)
            with self.assertRaisesRegex(ValueError, 'Unsafe frozen file'):
                h.frozen_file(alias, expected)
            directory_alias = root / 'directory-alias'
            directory_alias.symlink_to(root, target_is_directory=True)
            with self.assertRaisesRegex(ValueError, 'symlink ancestor'):
                h.frozen_file(directory_alias / 'source.py', expected)

    def test_negative_cannot_activate(self):
        with self.assertRaises(h.GuardViolation):
            self.guard().activate()

    def test_actual_audit_hook_keeps_caught_violation_fatal_without_execution(self):
        with tempfile.TemporaryDirectory(prefix='rg-history-audit-') as root:
            marker = Path(root) / 'should-not-exist'
            code = '''import importlib.util,sys,os,json
s=importlib.util.spec_from_file_location('launcher',sys.argv[1]);m=importlib.util.module_from_spec(s);sys.modules[s.name]=m;s.loader.exec_module(m)
g=m.ExecutionGuard('negative');sys.addaudithook(g)
try: os.system('touch '+sys.argv[2])
except m.GuardViolation: pass
try: g.finish()
except m.GuardViolation: print(json.dumps({'fatal':True,'violations':len(g.violations)}));sys.exit(0)
sys.exit(7)
'''
            result = subprocess.run([sys.executable, '-I', '-B', '-S', '-c', code, str(MODULE), str(marker)],
                                    capture_output=True, text=True, env=h.CLEAN_ENV, timeout=5)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(json.loads(result.stdout), {'fatal': True, 'violations': 1})
            self.assertFalse(marker.exists())


if __name__ == '__main__':
    from unittest import mock
    unittest.main(verbosity=2)
