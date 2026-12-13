"""Authenticate an independent PostgreSQL/pgvector prefix without activating it."""
from dataclasses import dataclass
import hashlib
import importlib.util
import io
import json
import os
from pathlib import Path, PurePosixPath
import posixpath
import re
import resource
import stat
import subprocess
import sys
import tarfile
import tempfile

REPOSITORY = Path('/home/mars/Desktop/projects/raggard')
HOST = Path('/usr/bin/python3.12')
HOST_SHA = '6aadb2fdb67d93edade833a074619e6be6b060d25ef47b0cebb6f0aa952bd410'
NAMESPACE = REPOSITORY / 'evaluation/dependencies/postgres_controls/namespace.py'
NAMESPACE_SHA = '5a7169da7f5a0a90a7dd9ba58e54f7d8f66951b3881a7d431497cf0ebad5c034'
MANIFEST = REPOSITORY / 'eval/manifests/postgresql-index-candidate.json'
MANIFEST_SHA = '3bcf437a9d9f19c8a16c1e8aa47a05184e9b7d7620814be3c121f3f7377a3eb7'
COMBINED_ROOT = Path('/tmp/raggard-pg-index-13/runtime-prefix')
RUN_PARENT = Path('/tmp/raggard-resume-02')
PARSER = Path('/usr/bin/dpkg-deb')
PARSER_SHA = 'fc9dde782ca8309b65ab92e61d13318bf463cd1aa71daa8967b87b81b48b63d2'
CLEAN_ENV = {'PATH': '/usr/bin:/bin', 'LANG': 'C.UTF-8'}
LIMIT = 128 * 1024 * 1024
RETAINED_DANGLING = {'usr/share/doc/postgresql-16/README.Debian.gz': '../postgresql-common/README.Debian.gz'}


@dataclass(frozen=True)
class VerifiedIndex:
    base: object
    combined_root: Path
    combined_tree_digest: str
    extension_archive_digest: str
    extension_inventory_digest: str
    extension_library: Path
    extension_library_sha256: str


def _safe(path):
    if not path.is_absolute() or '..' in path.parts:
        raise ValueError('Expected an absolute lexical artifact path')
    for parent in path.parents:
        if not stat.S_ISDIR(parent.lstat().st_mode):
            raise ValueError('Symlink or non-directory artifact ancestor')
    return path


def _read(path, expected=None, limit=LIMIT):
    _safe(path)
    info = path.lstat()
    if not stat.S_ISREG(info.st_mode) or info.st_mode & 0o6000 or info.st_size > limit:
        raise ValueError('Unsafe or oversized artifact: ' + str(path))
    raw = path.read_bytes()
    if len(raw) > limit or expected is not None and hashlib.sha256(raw).hexdigest() != expected:
        raise ValueError('Artifact digest mismatch: ' + str(path))
    return raw


def _name(value, root=False):
    if value in ('.', './') and root:
        return '.'
    if value.startswith('./'):
        value = value[2:]
    relative = PurePosixPath(value)
    if (not relative.parts or relative.is_absolute() or '..' in relative.parts
            or str(relative) != value or '\x00' in value):
        raise ValueError('Unsafe or malformed member path')
    return value


def _link_destination(name, target):
    if not target or target.startswith('/') or '\x00' in target:
        raise ValueError('Absolute or empty link target')
    destination = posixpath.normpath(posixpath.join(posixpath.dirname(name), target))
    if destination == '..' or destination.startswith('../') or destination == '.':
        raise ValueError('Escaping or root link target')
    return destination


def _parse_tar(raw):
    if len(raw) > LIMIT:
        raise ValueError('Archive stream exceeds bound')
    records, bodies, total = {}, {}, 0
    with tarfile.open(fileobj=io.BytesIO(raw), mode='r:') as archive:
        for member in archive:
            if len(records) >= 10000 or member.size < 0 or member.size > 64 * 1024 * 1024:
                raise ValueError('Archive member bound exceeded')
            total += member.size
            if total > LIMIT or member.mode & 0o6000 or member.uid != 0 or member.gid != 0:
                raise ValueError('Archive size, set-id or ownership mismatch')
            name = _name(member.name, root=member.isdir())
            if name in records:
                raise ValueError('Duplicate archive member')
            record = {'path': name, 'mode': oct(member.mode)}
            if member.isdir():
                record['type'] = 'directory'
            elif member.isfile():
                body = archive.extractfile(member).read(member.size + 1)
                if len(body) != member.size:
                    raise ValueError('Truncated archive payload')
                record.update(type='regular', bytes=len(body), sha256=hashlib.sha256(body).hexdigest())
                bodies[name] = body
            elif member.issym():
                _link_destination(name, member.linkname)
                record.update(type='symlink', target=member.linkname)
            else:
                raise ValueError('Special or hardlink archive member')
            records[name] = record
    return records, bodies


def _validate_records(records):
    for name, record in records.items():
        if name == '.':
            if record['type'] != 'directory':
                raise ValueError('Archive root is not a directory')
            continue
        _name(name)
        for parent in PurePosixPath(name).parents:
            if str(parent) == '.':
                continue
            if records.get(str(parent), {}).get('type') != 'directory':
                raise ValueError('Missing or non-directory member ancestor')
        if record['type'] == 'symlink':
            destination = _link_destination(name, record['target'])
            visited = {name}
            while True:
                if destination in visited:
                    raise ValueError('Cyclic link destination')
                if destination not in records:
                    if RETAINED_DANGLING.get(name) != record['target']:
                        raise ValueError('Unapproved dangling link destination')
                    break
                visited.add(destination)
                target = records[destination]
                if target['type'] != 'symlink':
                    break
                destination = _link_destination(destination, target['target'])


def _merge(base, extension):
    combined = dict(base)
    for name, record in extension.items():
        if name in combined and (record['type'] != 'directory' or record != combined[name]):
            raise ValueError('Payload collision or incompatible shared directory')
        combined[name] = record
    _validate_records(combined)
    return combined


def _verify_tree(root, records, root_mode, uid, gid):
    _safe(root)
    info = root.lstat()
    if (not stat.S_ISDIR(info.st_mode) or stat.S_IMODE(info.st_mode) != root_mode
            or info.st_uid != uid or info.st_gid != gid):
        raise ValueError('Tree root mode or ownership mismatch')
    _validate_records(records)
    expected = set(records) - {'.'}
    actual = set()
    for directory, dirs, files in os.walk(root, followlinks=False):
        for leaf in dirs + files:
            actual.add((Path(directory) / leaf).relative_to(root).as_posix())
    if actual != expected:
        raise ValueError('Missing or unbound tree members')
    for name in sorted(expected):
        record = records[name]
        path = _safe(root / name)
        info = path.lstat()
        if (stat.S_IMODE(info.st_mode) != int(record['mode'], 8) or info.st_mode & 0o6000
                or info.st_uid != uid or info.st_gid != gid):
            raise ValueError('Tree member mode or ownership mismatch: ' + name)
        if record['type'] == 'directory':
            valid = stat.S_ISDIR(info.st_mode)
        elif record['type'] == 'symlink':
            valid = stat.S_ISLNK(info.st_mode) and os.readlink(path) == record['target']
            if valid:
                valid = path.resolve(strict=False).is_relative_to(root)
        elif record['type'] == 'regular':
            valid = (stat.S_ISREG(info.st_mode) and info.st_size == record['bytes']
                     and hashlib.sha256(_read(path)).hexdigest() == record['sha256'])
        else:
            valid = False
        if not valid:
            raise ValueError('Tree member content or type mismatch: ' + name)


def _copy_tree(destination, source, base, extension, payload):
    combined = _merge(base, extension)
    info = source.lstat()
    _verify_tree(source, base, stat.S_IMODE(info.st_mode), os.getuid(), os.getgid())
    for name, record in extension.items():
        if record['type'] == 'regular' and (len(payload[name]) != record['bytes']
                or hashlib.sha256(payload[name]).hexdigest() != record['sha256']):
            raise ValueError('Extension payload changed before preparation')
    _safe(destination)
    destination.mkdir(mode=0o700)
    for name, record in sorted(combined.items(), key=lambda pair: (len(PurePosixPath(pair[0]).parts), pair[0])):
        if name == '.':
            continue
        path = _safe(destination / name)
        mode = int(record['mode'], 8)
        if record['type'] == 'directory':
            path.mkdir(mode=mode)
            path.chmod(mode)
        elif record['type'] == 'symlink':
            path.symlink_to(record['target'])
        else:
            raw = payload[name] if name in extension else _read(source / name, record['sha256'])
            with path.open('xb') as output:
                output.write(raw)
            path.chmod(mode)
    _verify_tree(destination, combined, 0o700, os.getuid(), os.getgid())


def _parser_limits():
    resource.setrlimit(resource.RLIMIT_FSIZE, (LIMIT, LIMIT))
    resource.setrlimit(resource.RLIMIT_CPU, (10, 10))
    resource.setrlimit(resource.RLIMIT_NOFILE, (32, 32))


def _decode(path, section):
    _read(PARSER, PARSER_SHA, 1024 * 1024)
    with tempfile.TemporaryFile() as output, tempfile.TemporaryFile() as errors:
        subprocess.run([str(PARSER), section, str(path)], env=CLEAN_ENV, stdin=subprocess.DEVNULL,
                       stdout=output, stderr=errors, check=True, timeout=10, preexec_fn=_parser_limits)
        if output.tell() > LIMIT or errors.tell() > 65536:
            raise ValueError('Host parser output exceeded bound')
        output.seek(0)
        return output.read(LIMIT + 1)


def _reference(reference):
    path = Path(reference['path'])
    if not path.is_absolute():
        path = REPOSITORY / path
    raw = _read(path, reference['sha256'])
    if 'bytes' in reference and len(raw) != reference['bytes']:
        raise ValueError('Artifact size mismatch')
    return path, raw


def _tree_digest(records, root):
    value = {'root': root, 'members': [records[key] for key in sorted(records) if key != '.']}
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(',', ':')).encode()).hexdigest()


def _base_records(manifest):
    _, raw = _reference(manifest['base_manifest'])
    native = json.loads(raw)
    records = {}
    for package in native['packages']:
        reference = {'path': package['archive_path'], 'sha256': package['sha256'], 'bytes': package['bytes']}
        path, _ = _reference(reference)
        members, _ = _parse_tar(_decode(path, '--fsys-tarfile'))
        for name, record in members.items():
            if name in records and records[name] != record:
                raise ValueError('Conflicting authenticated base package members')
            records[name] = record
    alias = {'path': 'usr/lib/x86_64-linux-gnu/libpq.so', 'mode': '0o777',
             'type': 'symlink', 'target': 'libpq.so.5'}
    if alias['path'] in records:
        raise ValueError('Base alias collides with package member')
    records[alias['path']] = alias
    _validate_records(records)
    return records


def _check_inventory(records, retained):
    expected = {}
    for item in retained:
        name = _name(item['name'], root=item['type'] == 'directory')
        if name in expected:
            raise ValueError('Duplicate retained inventory member')
        record = {'path': name, 'mode': item['mode'], 'type': 'regular' if item['type'] == 'file' else item['type']}
        if record['type'] == 'regular':
            record.update(bytes=item['size'], sha256=item['sha256'])
        expected[name] = record
    if records != expected:
        raise ValueError('Archive differs from retained inventory')


def _check_host():
    if (sys.executable != str(HOST) or sys.version_info[:2] != (3, 12) or not sys.flags.isolated
            or not sys.flags.no_site or not sys.flags.dont_write_bytecode or dict(os.environ) != CLEAN_ENV):
        raise ValueError('Use pinned host -I -B -S with exact clean environment')
    _read(HOST, HOST_SHA)
    forbidden = ('_virtualenv', 'sitecustomize', 'usercustomize', 'psycopg', 'psycopg_pool', 'langgraph', 'langchain_core')
    if any(name == prefix or name.startswith(prefix + '.') for name in sys.modules for prefix in forbidden):
        raise ValueError('Selected code or bootstrap imported before verification')


def _run(run_root):
    if (not isinstance(run_root, Path) or not run_root.is_absolute() or run_root.parent != RUN_PARENT
            or not re.fullmatch(r'pgdg16-namespace-index13-[a-z0-9][a-z0-9-]*', run_root.name)):
        raise ValueError('Run must be a fresh index13 child of the historical evaluation root')
    _safe(run_root)
    parent = run_root.parent.lstat()
    if stat.S_IMODE(parent.st_mode) != 0o700 or parent.st_uid != os.getuid():
        raise ValueError('Run parent must be private and owned')
    if run_root.exists() or run_root.is_symlink():
        info = run_root.lstat()
        if not stat.S_ISDIR(info.st_mode) or stat.S_IMODE(info.st_mode) != 0o700 or info.st_uid != os.getuid():
            raise ValueError('Existing run binding is not private and owned')


def _inputs(run_root):
    _check_host()
    manifest = json.loads(_read(MANIFEST, MANIFEST_SHA))
    if (manifest['combined_root'] != str(COMBINED_ROOT) or manifest['profile'] != 'pgdg16-index'
            or manifest['owner'] != {'uid': os.getuid(), 'gid': os.getgid()}
            or manifest['combined_root_mode'] != '0o700'):
        raise ValueError('Unsupported combined-prefix authority')
    _read(NAMESPACE, NAMESPACE_SHA)
    spec = importlib.util.spec_from_file_location('index_checked_namespace', NAMESPACE)
    namespace = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = namespace
    spec.loader.exec_module(namespace)
    base, _ = namespace.verify_namespace(namespace.RunPaths.from_path(run_root))
    if str(base.native.inputs.native_root) != manifest['base_root']:
        raise ValueError('Authentic base proof root mismatch')
    base_records = _base_records(manifest)
    _verify_tree(base.native.inputs.native_root, base_records, int(manifest['base_root_mode'], 8),
                 manifest['owner']['uid'], manifest['owner']['gid'])
    archive, _ = _reference(manifest['extension_archive'])
    _, raw = _reference(manifest['extension_inventory'])
    inventory = json.loads(raw)
    payload_tar = _decode(archive, '--fsys-tarfile')
    control_tar = _decode(archive, '--ctrl-tarfile')
    extension, payload = _parse_tar(payload_tar)
    control, _ = _parse_tar(control_tar)
    for section, records, stream in [('payload', extension, payload_tar), ('control', control, control_tar)]:
        if len(stream) != inventory['sections'][section]['tar_bytes']:
            raise ValueError('Retained archive stream size mismatch')
        _check_inventory(records, inventory['sections'][section]['members'])
    if inventory['archive'] != str(archive):
        raise ValueError('Retained inventory archive path mismatch')
    combined = _merge(base_records, extension)
    for field in ('extension_library', 'extension_control', 'extension_sql'):
        reference = manifest[field]
        if extension.get(reference['path']) != reference or reference['type'] != 'regular':
            raise ValueError('Extension entry point differs from authenticated payload')
    if any(record['type'] not in ('directory', 'regular') for record in extension.values()):
        raise ValueError('Extension payload must contain only files and directories')
    base_count = sum(item['type'] != 'directory' for item in base_records.values())
    extension_count = sum(item['type'] != 'directory' for item in extension.values())
    if (base_count != 1945 or extension_count != 70 or base_count + extension_count != 2015
            or sum(item['type'] != 'directory' for item in combined.values()) != 2015):
        raise ValueError('Disjoint payload union count mismatch')
    root = {'mode': manifest['combined_root_mode'], **manifest['owner']}
    if _tree_digest(combined, root) != manifest['combined_tree_sha256']:
        raise ValueError('Combined tree differs from frozen artifact manifest')
    return base, namespace, manifest, base_records, extension, payload, combined


def _proof(base, manifest):
    library = manifest['extension_library']
    return VerifiedIndex(base, COMBINED_ROOT, manifest['combined_tree_sha256'],
                         manifest['extension_archive']['sha256'], manifest['extension_inventory']['sha256'],
                         COMBINED_ROOT / library['path'], library['sha256'])


def verify_index(run_root):
    _run(run_root)
    base, namespace, manifest, _, _, _, combined = _inputs(run_root)
    _verify_tree(COMBINED_ROOT, combined, int(manifest['combined_root_mode'], 8),
                 manifest['owner']['uid'], manifest['owner']['gid'])
    return _proof(base, manifest), namespace


def prepare_index(run_root):
    _run(run_root)
    base, _, manifest, base_records, extension, payload, _ = _inputs(run_root)
    _copy_tree(COMBINED_ROOT, base.native.inputs.native_root, base_records, extension, payload)
    return verify_index(run_root)


def index_native_environment(verified):
    if not isinstance(verified, VerifiedIndex) or verified.combined_root != COMBINED_ROOT:
        raise TypeError('Native environment requires the combined-prefix proof')
    return {'PATH': str(verified.combined_root / 'usr/lib/postgresql/16/bin') + ':/usr/bin:/bin',
            'LANG': 'C.UTF-8', 'LD_LIBRARY_PATH': str(verified.combined_root / 'usr/lib/x86_64-linux-gnu')}
