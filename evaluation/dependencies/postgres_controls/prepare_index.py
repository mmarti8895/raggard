"""Trusted data-only builder: authenticate downstream profile before import."""
import argparse
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import stat
import sys

HOST = Path('/usr/bin/python3.12')
HOST_SHA = '6aadb2fdb67d93edade833a074619e6be6b060d25ef47b0cebb6f0aa952bd410'
PROFILE = Path(__file__).with_name('index_profile.py')
PROFILE_SHA = '9f472d8aae3a4997bb51c0ff2cc72b1a182e1ed2b8eae673acd76dc6c5192163'
CLEAN_ENV = {'PATH': '/usr/bin:/bin', 'LANG': 'C.UTF-8'}


def checked(path, expected, limit):
    if not path.is_absolute() or '..' in path.parts:
        raise ValueError('Builder requires absolute lexical source paths')
    for parent in path.parents:
        if not stat.S_ISDIR(parent.lstat().st_mode):
            raise ValueError('Builder input has symlink or non-directory ancestor')
    info = path.lstat()
    if not stat.S_ISREG(info.st_mode) or info.st_mode & 0o6000 or info.st_size > limit:
        raise ValueError('Builder input is not a bounded regular file')
    raw = path.read_bytes()
    if hashlib.sha256(raw).hexdigest() != expected:
        raise ValueError('Builder input digest mismatch')


def main():
    if (sys.executable != str(HOST) or sys.version_info[:2] != (3, 12) or not sys.flags.isolated
            or not sys.flags.no_site or not sys.flags.dont_write_bytecode or dict(os.environ) != CLEAN_ENV):
        raise ValueError('Use pinned host -I -B -S with exact clean environment')
    checked(HOST, HOST_SHA, 64 * 1024 * 1024)
    checked(PROFILE, PROFILE_SHA, 1024 * 1024)
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--run', type=Path, required=True)
    args = parser.parse_args()
    spec = importlib.util.spec_from_file_location('index_preparation_profile', PROFILE)
    profile = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = profile
    spec.loader.exec_module(profile)
    proof, _ = profile.prepare_index(args.run)
    print(json.dumps({'status': 'prepared_and_verified_data_only', 'combined_root': str(proof.combined_root),
                      'combined_tree_sha256': proof.combined_tree_digest,
                      'extension_archive_sha256': proof.extension_archive_digest,
                      'extension_inventory_sha256': proof.extension_inventory_digest,
                      'run': str(proof.base.run.root), 'candidate_activation': False}, sort_keys=True))


if __name__ == '__main__':
    main()
