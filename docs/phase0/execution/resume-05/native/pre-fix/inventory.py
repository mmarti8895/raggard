"""Offline native and notice evidence. No dependency or distribution approval."""
import hashlib
from pathlib import PurePosixPath


def read_verified(path, expected_sha256, limit):
    data = path.read_bytes()
    if hashlib.sha256(data).hexdigest() != expected_sha256:
        raise ValueError('artifact hash mismatch')
    return data


def member_path(name):
    return str(PurePosixPath(name))
