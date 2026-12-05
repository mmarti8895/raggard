"""Behavior checks for inert artifact inspection; no candidate imports."""
import hashlib
import os
from pathlib import Path
import runpy
import tempfile
import unittest

MODULE = Path(os.environ.get('NATIVE_COLLECTOR', Path(__file__).with_name('inventory.py')))
API = runpy.run_path(str(MODULE))


class InputControls(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.file = self.root / 'artifact'
        self.file.write_bytes(b'abc')
        self.digest = 'ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad'

    def test_verified_bytes_positive_control(self):
        self.assertEqual(API['read_verified'](self.file, self.digest, 3), b'abc')

    def test_altered_bytes_rejected(self):
        self.file.write_bytes(b'abd')
        with self.assertRaisesRegex(ValueError, 'hash mismatch'):
            API['read_verified'](self.file, self.digest, 3)

    def test_symlink_input_rejected(self):
        link = self.root / 'link'
        link.symlink_to(self.file)
        with self.assertRaisesRegex(ValueError, 'linked'):
            API['read_verified'](link, self.digest, 3)

    def test_oversized_input_rejected(self):
        with self.assertRaisesRegex(ValueError, 'oversized'):
            API['read_verified'](self.file, self.digest, 2)

    def test_safe_member_positive_control(self):
        self.assertEqual(API['member_path']('./usr/lib/libexample.so'), 'usr/lib/libexample.so')

    def test_traversal_member_rejected(self):
        with self.assertRaisesRegex(ValueError, 'unsafe'):
            API['member_path']('../outside')


if __name__ == '__main__':
    unittest.main()
