"""Restore pinned historical PostgreSQL data without running package code."""

import argparse
from dataclasses import dataclass
import hashlib
import io
import json
import os
from pathlib import Path, PurePosixPath
import selectors
import stat
import subprocess
import tarfile
import time

MANIFEST_SHA256 = 'e3e5844e35ff62c74e2ad383d61d6eb77195aa2206cfce0602839923be69abc9'
MAX_ARCHIVE = 32 * 1024 * 1024
MAX_TAR = 128 * 1024 * 1024
MAX_FILE = 64 * 1024 * 1024
MAX_MEMBERS = 10000
ALIAS = 'usr/lib/x86_64-linux-gnu/libpq.so'
ALIAS_TARGET = 'libpq.so.5'


@dataclass(frozen=True)
class Member:
    name: str
    kind: str
    mode: int
    data: bytes = b''
    target: str = ''


@dataclass(frozen=True)
class Archive:
    name: str
    path: Path
    data: bytes
    sha256: str


def real_directory(path: Path, owned: bool = False) -> None:
    if not path.is_absolute() or '..' in path.parts:
        raise ValueError('Directory must be absolute without parent traversal')
    for ancestor in (path, *path.parents):
        metadata = ancestor.lstat()
        if not stat.S_ISDIR(metadata.st_mode):
            raise ValueError(f'Directory or ancestor is not a real directory: {ancestor}')
    if path.stat().st_mode & 0o6000:
        raise ValueError('Unsafe set-id directory')
    if owned and path.stat().st_uid != os.getuid():
        raise ValueError('Directory is not owned by this user')


def absent_path(path: Path) -> None:
    real_directory(path.parent)
    if os.path.lexists(path):
        raise ValueError(f'Destination already exists: {path}')


def bounded_file(path: Path, limit: int) -> bytes:
    real_directory(path.parent)
    metadata = path.lstat()
    if not stat.S_ISREG(metadata.st_mode) or metadata.st_mode & 0o6000 or metadata.st_size > limit:
        raise ValueError(f'Not a bounded regular artifact: {path}')
    with path.open('rb') as stream:
        raw = stream.read(limit + 1)
    if len(raw) > limit:
        raise ValueError('Artifact exceeds bound')
    return raw


def verified_archives(records: list[dict], directory: Path) -> tuple[Archive, ...]:
    result = []
    names = set()
    for record in records:
        name = Path(record['archive']).name
        if not name or name in names:
            raise ValueError('Duplicate archive name')
        names.add(name)
        path = directory / name
        raw = bounded_file(path, MAX_ARCHIVE)
        digest = hashlib.sha256(raw).hexdigest()
        if len(raw) != record['bytes'] or digest != record['sha256']:
            raise ValueError(f'Archive size/hash mismatch: {name}')
        result.append(Archive(name, path, raw, digest))
    return tuple(result)


def decode_archive(archive: Archive) -> bytes:
    with subprocess.Popen(['/usr/bin/dpkg-deb', '--fsys-tarfile', str(archive.path)],
                          env={'PATH': '/usr/bin:/bin', 'LANG': 'C'},
                          stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                          stderr=subprocess.PIPE) as process:
        streams = selectors.DefaultSelector()
        streams.register(process.stdout, selectors.EVENT_READ, 'stdout')
        streams.register(process.stderr, selectors.EVENT_READ, 'stderr')
        output = {'stdout': bytearray(), 'stderr': bytearray()}
        deadline = time.monotonic() + 15
        try:
            while streams.get_map():
                remaining = deadline - time.monotonic()
                if remaining <= 0:
                    raise ValueError('Archive decoder timed out')
                for key, _ in streams.select(remaining):
                    chunk = os.read(key.fileobj.fileno(), 65536)
                    if not chunk:
                        streams.unregister(key.fileobj)
                        continue
                    output[key.data].extend(chunk)
                    limit = MAX_TAR if key.data == 'stdout' else 65536
                    if len(output[key.data]) > limit:
                        raise ValueError('Archive decoder output exceeds bound')
            if process.wait(timeout=max(0.01, deadline - time.monotonic())) != 0:
                raise ValueError('Archive decoder failed')
        except BaseException:
            process.kill()
            process.wait()
            raise
        finally:
            streams.close()
    return bytes(output['stdout'])


def member_name(name: str) -> str:
    relative = PurePosixPath(name)
    if not name or relative.is_absolute() or '..' in relative.parts or '\x00' in name:
        raise ValueError('Unsafe archive member path')
    return relative.as_posix()


def inventory_from_tars(archives: list[bytes]) -> dict[str, Member]:
    if not archives or sum(map(len, archives)) > 3 * MAX_TAR:
        raise ValueError('Archive collection exceeds bound')
    members = {}
    count = 0
    total = 0
    for raw in archives:
        if len(raw) > MAX_TAR:
            raise ValueError('Decoded archive exceeds bound')
        with tarfile.open(fileobj=io.BytesIO(raw), mode='r:') as archive:
            for item in archive:
                count += 1
                if count > MAX_MEMBERS:
                    raise ValueError('Too many archive members')
                name = member_name(item.name)
                if item.mode & 0o6000:
                    raise ValueError('Set-id archive member')
                if item.isdir():
                    member = Member(name, 'directory', item.mode)
                elif item.isfile():
                    if name == '.' or not 0 <= item.size <= MAX_FILE:
                        raise ValueError('Invalid regular archive member')
                    total += item.size
                    if total > 3 * MAX_TAR:
                        raise ValueError('Expanded member bytes exceed bound')
                    body = archive.extractfile(item).read(MAX_FILE + 1)
                    if len(body) != item.size:
                        raise ValueError('Truncated archive member')
                    member = Member(name, 'file', item.mode, body)
                elif item.issym():
                    if name == '.' or not item.linkname or '\x00' in item.linkname or PurePosixPath(item.linkname).is_absolute():
                        raise ValueError('Invalid symlink target')
                    member = Member(name, 'symlink', item.mode, target=item.linkname)
                else:
                    raise ValueError('Unsupported archive member type')
                if name in members and members[name] != member:
                    raise ValueError('Conflicting duplicate archive member')
                members[name] = member
    validate_links(members)
    return members


def validate_links(members: dict[str, Member]) -> None:
    for name, member in members.items():
        for ancestor in PurePosixPath(name).parents:
            prior = members.get(ancestor.as_posix())
            if prior and prior.kind != 'directory':
                raise ValueError('Member writes through a non-directory ancestor')
        if member.kind == 'symlink':
            resolve_link(PurePosixPath(name).parent.parts, member.target, members, {name})


def resolve_link(parent: tuple[str, ...], target: str, members: dict[str, Member], active: set[str]) -> tuple[str, ...]:
    current = list(parent)
    for part in PurePosixPath(target).parts:
        if part == '..':
            if not current:
                raise ValueError('Symlink escapes extraction root')
            current.pop()
            continue
        current.append(part)
        name = '/'.join(current)
        member = members.get(name)
        if member and member.kind == 'symlink':
            if name in active:
                raise ValueError('Symlink cycle')
            current = list(resolve_link(tuple(current[:-1]), member.target, members, active | {name}))
    return tuple(current)


def verify_tree(root: Path, members: dict[str, Member]) -> dict:
    real_directory(root, owned=True)
    expected = {name: member for name, member in members.items() if member.kind != 'directory'}
    observed = {}
    for parent, directories, files in os.walk(root, followlinks=False):
        for name in [*directories, *files]:
            path = Path(parent) / name
            metadata = path.lstat()
            if metadata.st_mode & 0o6000:
                raise ValueError('Unsafe set-id extracted member')
            if stat.S_ISDIR(metadata.st_mode):
                continue
            relative = path.relative_to(root).as_posix()
            member = expected.get(relative)
            if member is None:
                raise ValueError('Unbound extracted member')
            if member.kind == 'symlink':
                if not stat.S_ISLNK(metadata.st_mode) or os.readlink(path) != member.target:
                    raise ValueError('Extracted symlink binding differs')
                observed[relative] = {'member': relative, 'target': member.target}
            else:
                if not stat.S_ISREG(metadata.st_mode) or bounded_file(path, MAX_FILE) != member.data:
                    raise ValueError('Extracted file content/type differs')
                observed[relative] = {'member': relative, 'sha256': hashlib.sha256(member.data).hexdigest()}
    if set(observed) != set(expected):
        raise ValueError('Extracted member inventory differs')
    bindings = sorted(observed.values(), key=lambda item: item['member'])
    return {'member_count': len(bindings), 'binding_sha256': hashlib.sha256(json.dumps(bindings, sort_keys=True).encode()).hexdigest()}


def extract_tars(archives: list[bytes], root: Path) -> dict[str, Member]:
    members = inventory_from_tars(archives)
    absent_path(root)
    root.mkdir(mode=0o700)
    for raw in archives:
        with tarfile.open(fileobj=io.BytesIO(raw), mode='r:') as archive:
            archive.extractall(root, filter='data')
    root.chmod(0o700)
    verify_tree(root, members)
    return members


def add_alias(root: Path, members: dict[str, Member]) -> dict[str, Member]:
    if ALIAS in members:
        raise ValueError('Alias collides with archive inventory')
    updated = members | {ALIAS: Member(ALIAS, 'symlink', 0o777, target=ALIAS_TARGET)}
    validate_links(updated)
    target = root / ALIAS
    real_directory(target.parent)
    target.symlink_to(ALIAS_TARGET)
    verify_tree(root, updated)
    return updated


def promote(staging: Path, destination: Path, preserved: Path) -> dict:
    """Preserve before renaming; concurrent same-user mutation is excluded."""
    if len({staging, destination, preserved}) != 3 or not (staging.parent == destination.parent == preserved.parent):
        raise ValueError('Promotion paths must be distinct siblings')
    real_directory(staging, owned=True)
    absent_path(preserved)
    prior = os.path.lexists(destination)
    if prior:
        real_directory(destination, owned=True)
        destination.rename(preserved)
    absent_path(destination)
    staging.rename(destination)
    return {'destination': str(destination), 'preserved_partial': str(preserved) if prior else None}


def restore_fixture(manifest: Path, downloads: Path, staging: Path, destination: Path, preserved: Path) -> dict:
    raw = bounded_file(manifest, 2 * 1024 * 1024)
    if hashlib.sha256(raw).hexdigest() != MANIFEST_SHA256:
        raise ValueError('Historical manifest hash mismatch')
    records = json.loads(raw)['records']
    archives = verified_archives(records, downloads)
    decoded = [decode_archive(archive) for archive in archives]
    members = inventory_from_tars(decoded)
    if len([member for member in members.values() if member.kind != 'directory']) != 1579:
        raise ValueError('Historical archive inventory count differs')
    if len({staging, destination, preserved}) != 3 or not (staging.parent == destination.parent == preserved.parent):
        raise ValueError('Restoration paths must be distinct siblings')
    absent_path(staging)
    absent_path(preserved)
    if os.path.lexists(destination):
        real_directory(destination, owned=True)
    staging.mkdir(mode=0o700)
    archive_root = staging / 'native-archives'
    archive_root.mkdir(mode=0o700)
    for archive in archives:
        with (archive_root / archive.name).open('xb') as stream:
            os.fchmod(stream.fileno(), 0o600)
            stream.write(archive.data)
    root = staging / 'native-root'
    extract_tars(decoded, root)
    base_receipt = verify_tree(root, members)
    members = add_alias(root, members)
    alias_receipt = verify_tree(root, members)
    for archive in archives:
        if bounded_file(archive_root / archive.name, MAX_ARCHIVE) != archive.data:
            raise ValueError('Staged archive differs')
    transition = promote(staging, destination, preserved)
    return {'manifest_sha256': MANIFEST_SHA256, 'archives': [
        {'name': archive.name, 'bytes': len(archive.data), 'sha256': archive.sha256} for archive in archives],
        'base_inventory': base_receipt, 'with_alias': alias_receipt, **transition,
        'scope': 'Data-only restoration. No dependency imports, library/server loading or maintainer scripts.'}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('manifest', 'downloads', 'staging', 'destination', 'preserved'):
        parser.add_argument('--' + name, type=Path, required=True)
    arguments = parser.parse_args()
    result = restore_fixture(arguments.manifest, arguments.downloads, arguments.staging,
                             arguments.destination, arguments.preserved)
    print(json.dumps(result, indent=2, sort_keys=True))


if __name__ == '__main__':
    main()
