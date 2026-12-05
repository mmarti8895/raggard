"""Collect bounded offline native/notice evidence; never approve dependencies."""
import argparse
import datetime
import hashlib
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
import zipfile

MAX_ARCHIVE = 128 * 1024 * 1024
MAX_MEMBER = 64 * 1024 * 1024
MAX_EXPANDED = 512 * 1024 * 1024
MAX_TEXT = 2 * 1024 * 1024
MAX_MEMBERS = 20000
NATIVE_MANIFEST_SHA = 'e3e5844e35ff62c74e2ad383d61d6eb77195aa2206cfce0602839923be69abc9'
WHEEL_INVENTORY_SHA = '8313756af302a4c40aad8bafe29a5a769f50e95b0c3c0ef087ae63872cfb7cb7'
TOOLS = {'readelf': '/usr/bin/readelf', 'dpkg-deb': '/usr/bin/dpkg-deb',
         'dpkg-query': '/usr/bin/dpkg-query', 'ldconfig': '/sbin/ldconfig'}
ENV = {'PATH': '/usr/bin:/bin:/usr/sbin:/sbin', 'LANG': 'C', 'LC_ALL': 'C'}


def sha(data):
    return hashlib.sha256(data).hexdigest()


def bounded_file(path, limit):
    if path.is_symlink():
        raise ValueError('linked input')
    with os.fdopen(os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK), 'rb') as f:
        info = os.fstat(f.fileno())
        if not stat.S_ISREG(info.st_mode) or info.st_size > limit:
            raise ValueError('nonregular or oversized input')
        data = f.read(limit + 1)
    if len(data) > limit:
        raise ValueError('oversized input')
    return data


def read_verified(path, expected_sha256, limit):
    data = bounded_file(path, limit)
    if sha(data) != expected_sha256:
        raise ValueError('artifact hash mismatch')
    return data


def member_path(name):
    p = PurePosixPath(name)
    if (not isinstance(name, str) or len(name) > 4096 or not name or
            p.is_absolute() or '..' in p.parts or '\\' in name or
            any(ord(c) < 32 for c in name)):
        raise ValueError('unsafe archive member')
    return str(p)


def link_target(member, target, hard=False):
    if not target or target.startswith('/') or '\\' in target:
        raise ValueError('unsafe archive link')
    joined = target if hard else posixpath.join(posixpath.dirname(member), target)
    try:
        return member_path(posixpath.normpath(joined))
    except ValueError as error:
        raise ValueError('unsafe archive link') from error


def tar_members(stream, limit=MAX_MEMBER):
    """Yield inert bytes or link facts, without filesystem extraction."""
    seen, total = set(), 0
    with tarfile.open(fileobj=stream, mode='r:*') as archive:
        for item in archive:
            name = member_path(item.name)
            if name in seen or len(seen) >= MAX_MEMBERS:
                raise ValueError('duplicate or excessive archive members')
            seen.add(name)
            total += item.size
            if item.size < 0 or item.size > limit or total > MAX_EXPANDED:
                raise ValueError('oversized archive member')
            if item.isdir():
                continue
            if item.issym() or item.islnk():
                yield name, {'target': link_target(name, item.linkname, item.islnk()),
                             'status': 'not_followed'}, None
            elif item.isfile():
                data = archive.extractfile(item).read(limit + 1)
                if len(data) != item.size:
                    raise ValueError('archive member size mismatch')
                yield name, None, data
            else:
                raise ValueError('unsupported archive member type')


def parse_dynamic_section(text):
    needed, search = [], []
    for line in text.splitlines():
        if '(NEEDED)' in line:
            match = re.search(r'Shared library: \[([^\]\r\n]+)\]', line)
            if not match:
                raise ValueError('malformed readelf dependency')
            needed.append(match.group(1))
        if '(RPATH)' in line or '(RUNPATH)' in line:
            search.append(line.strip())
    if not needed and 'Dynamic section' not in text and 'There is no dynamic section' not in text:
        raise ValueError('unrecognized readelf output')
    return {'needed': needed, 'search_paths': search,
            'static_and_vendored_closure': 'unresolved'}


def parse_loader_cache(text):
    result = {}
    for line in text.splitlines():
        m = re.fullmatch(r'\s+(\S+) \(([^)]*)\) => (/\S+)\s*', line)
        if m:
            result.setdefault(m[1], []).append({'path': m[3], 'cache_flags': m[2], 'source': 'ldconfig'})
    return result


def resolution(needed, candidates):
    entries = candidates.get(needed, [])
    return {'needed': needed, 'status': 'missing' if not entries else
            'ambiguous' if len(entries) > 1 else 'one_candidate',
            'candidates': entries, 'runtime_linkage': 'not_observed'}


def notice(artifact, member, data):
    return {'artifact': artifact, 'member': member, 'bytes': len(data),
            'sha256': sha(data), 'text': data.decode('utf-8', errors='replace'),
            'text_status': 'present_unreviewed' if data.strip() else 'missing',
            'license_approval': 'unreviewed'}


def package_owners(text, paths):
    packages = set()
    diversions = []
    for line in text.splitlines():
        if line.startswith('diversion by ') or line.startswith('local diversion '):
            diversions.append(line)
            continue
        owner, sep, target = line.rpartition(': ')
        if sep and target in paths:
            packages.update(owner.split(', '))
    return {'packages': sorted(packages), 'diversions': diversions}


def unique_pairs(pairs):
    d = {}
    for k, v in pairs:
        if k in d:
            raise ValueError('duplicate JSON key')
        d[k] = v
    return d


def json_bytes(data):
    return json.loads(data, object_pairs_hook=unique_pairs)


class Collection:
    """Artifact records own members; commands and host candidates remain evidence."""
    def __init__(self, evidence, scratch):
        self.evidence, self.scratch = evidence, scratch
        self.report = {'task': 'RG-P0-DEPS-NATIVE-05', 'schema_version': 1,
                       'requirement_refs': ['CORE-009', 'CORE-011', 'CORE-012', 'HUB-024'],
                       'status': 'incomplete', 'dependency_approval': 'not_granted',
                       'license_approval': 'unreviewed', 'artifacts': [], 'native_members': [],
                       'notices': [], 'links': [], 'vendored_components': [], 'host_libraries': [],
                       'commands': [], 'unresolved': []}
        self.cache = {}
        self.host_seen = set()

    def command(self, tool, args, *, accepted=(0,), tar_output=False):
        index = len(self.report['commands'])
        stem = f'{index:04d}-{tool}'
        stdout = self.scratch / (stem + '.tar') if tar_output else self.evidence / 'logs' / (stem + '.stdout')
        stderr = self.evidence / 'logs' / (stem + '.stderr')
        argv = [TOOLS[tool], *map(str, args)]
        record = {'argv': argv, 'environment': ENV, 'timeout_seconds': 30,
                  'output_limit_bytes': MAX_EXPANDED if tar_output else MAX_TEXT}
        self.report['commands'].append(record)
        def limits():
            resource.setrlimit(resource.RLIMIT_FSIZE, (record['output_limit_bytes'], record['output_limit_bytes']))
            resource.setrlimit(resource.RLIMIT_CORE, (0, 0))
        try:
            with stdout.open('wb') as out, stderr.open('wb') as err:
                result = subprocess.run(argv, stdout=out, stderr=err, env=ENV, cwd=self.scratch,
                                        timeout=30, preexec_fn=limits)
            record['exit_code'] = result.returncode
        except subprocess.TimeoutExpired:
            record['exit_code'], record['failure'] = None, 'timeout'
            raise ValueError('tool timeout')
        finally:
            for key, path in [('stdout', stdout), ('stderr', stderr)]:
                if path.exists():
                    raw = bounded_file(path, record['output_limit_bytes'])
                    record[key] = {'path': str(path.relative_to(self.evidence)) if path.is_relative_to(self.evidence) else str(path),
                                   'sha256': sha(raw), 'bytes': len(raw),
                                   'retained': not (tar_output and key == 'stdout')}
        if result.returncode not in accepted:
            raise ValueError(f'{tool} exited {result.returncode}')
        return stdout if tar_output else bounded_file(stdout, MAX_TEXT).decode('utf-8', errors='replace')

    def native(self, identity, member, data, extracted=None):
        binary = self.scratch / 'verified-member.elf'
        binary.write_bytes(data)
        command_index = len(self.report['commands'])
        dynamic = parse_dynamic_section(self.command('readelf', ['-d', '--', binary]))
        self.report['native_members'].append({'artifact': identity, 'member': member,
            'sha256': sha(data), 'bytes': len(data), 'format': 'ELF',
            'readelf_command_index': command_index,
            'extracted_member_verified': extracted,
            **dynamic, 'resolution_candidates': [resolution(n, self.cache) for n in dynamic['needed']]})

    def debs(self, records, archives, native_root):
        for r in records:
            filename = Path(r['archive']).name
            raw = read_verified(archives / filename, r['sha256'], MAX_ARCHIVE)
            if len(raw) != r['bytes']:
                raise ValueError('native archive size mismatch')
            identity = f"deb:{r['package']}@{r['version']}"
            self.report['artifacts'].append({'identity': identity, 'filename': filename,
                                             'sha256': sha(raw), 'bytes': len(raw)})
            # dpkg-deb receives a private verified copy, never the mutable input path.
            copy = self.scratch / filename
            copy.write_bytes(raw)
            fields = self.command('dpkg-deb', ['--field', copy, 'Package', 'Version', 'Architecture', 'Source', 'Depends'])
            if f"Package: {r['package']}\n" not in fields or f"Version: {r['version']}\n" not in fields:
                raise ValueError('native archive identity mismatch')
            self.report['artifacts'][-1]['control_fields'] = fields
            tar_path = self.command('dpkg-deb', ['--fsys-tarfile', copy], tar_output=True)
            with tar_path.open('rb') as stream:
                for name, link, data in tar_members(stream):
                    if link:
                        self.report['links'].append({'artifact': identity, 'member': name, **link})
                    elif data.startswith(b'\x7fELF') or name.endswith('/copyright'):
                        extracted = native_root / name
                        if not extracted.resolve().is_relative_to(native_root):
                            raise ValueError('extracted member escapes native root')
                        read_verified(extracted, sha(data), MAX_MEMBER)
                        if data.startswith(b'\x7fELF'):
                            self.native(identity, name, data, True)
                        else:
                            self.report['notices'].append(notice(identity, name, data))
            tar_path.unlink()
            copy.unlink()

    def wheels(self, packages, wheels):
        for p in packages:
            a, identity = p['artifacts'][0], p['purl']
            filename = member_path(a['filename'])
            if '/' in filename:
                raise ValueError('unsafe wheel filename')
            raw = read_verified(wheels / filename, a['downloaded_sha256'], MAX_ARCHIVE)
            record = {'identity': identity, 'filename': filename, 'sha256': sha(raw), 'bytes': len(raw),
                      'license_expression': a['wheel_metadata'].get('License-Expression'),
                      'license_declaration': a['wheel_metadata'].get('License'),
                      'missing_declared_license_files': a['missing_declared_license_files']}
            self.report['artifacts'].append(record)
            with zipfile.ZipFile(io.BytesIO(raw)) as z:
                entries = z.infolist()
                names = [member_path(i.filename) for i in entries]
                if len(names) > MAX_MEMBERS or len(names) != len(set(names)):
                    raise ValueError('duplicate or excessive wheel members')
                if sum(i.file_size for i in entries) > MAX_EXPANDED:
                    raise ValueError('oversized expanded wheel')
                if any(i.file_size > MAX_MEMBER or stat.S_ISLNK(i.external_attr >> 16) for i in entries):
                    raise ValueError('oversized or linked wheel member')
                for name, expected in a['license_files'].items():
                    data = z.read(member_path(name))
                    if len(data) > MAX_TEXT or sha(data) != expected['sha256']:
                        raise ValueError('wheel notice hash or size mismatch')
                    self.report['notices'].append(notice(identity, name, data))
                if not a['license_files'] or a['missing_declared_license_files']:
                    self.report['unresolved'].append({'id': 'missing-wheel-notice', 'artifact': identity,
                                                     'declared_missing': a['missing_declared_license_files']})
                for name in a['native_members']:
                    data = z.read(member_path(name))
                    if data.startswith(b'\x7fELF'):
                        self.native(identity, name, data)
                    else:
                        self.report['unresolved'].append({'id': 'uninspected-native-format', 'artifact': identity, 'member': name, 'sha256': sha(data)})
                if p['name'] == 'dspy':
                    for name in ['dspy/_vendor/lm15-provenance.txt', 'dspy/clients/model_metadata/provenance.json']:
                        data = z.read(name)
                        self.report['vendored_components'].append({'artifact': identity, 'member': name,
                            'sha256': sha(data), 'bytes': len(data), 'provenance_text': data.decode(),
                            'correspondence_status': 'wheel_declaration_only', 'license_approval': 'unreviewed'})

    def host_candidates(self):
        roots = [Path(p).resolve() for p in ['/lib', '/lib64', '/usr/lib', '/usr/lib64']]
        wanted = sorted({c['path'] for n in self.report['native_members']
                         for edge in n['resolution_candidates'] for c in edge['candidates']
                         if c.get('source') == 'ldconfig'})
        for original in wanted:
            path = Path(original).resolve(strict=True)
            if not any(path.is_relative_to(root) for root in roots):
                self.report['unresolved'].append({'id': 'host-candidate-outside-roots', 'path': original})
                continue
            raw = bounded_file(path, MAX_ARCHIVE)
            library = {'path': original, 'resolved_path': str(path), 'sha256': sha(raw),
                       'bytes': len(raw), 'ownership': [], 'runtime_linkage': 'not_observed'}
            self.report['host_libraries'].append(library)
            ownership = self.command('dpkg-query', ['--search', original, path], accepted=(0, 1))
            owners = package_owners(ownership, (original, str(path)))
            library['diversions'] = owners['diversions']
            for package in owners['packages']:
                if not re.fullmatch(r'[a-z0-9][a-z0-9+.-]*(?::[a-z0-9]+)?', package):
                    raise ValueError('invalid host package identity')
                fields = self.command('dpkg-query', ['--show', '--showformat=${binary:Package}\t${Version}\t${source:Package}\t${source:Version}\n', package])
                library['ownership'].append({'package': package, 'fields': fields.strip()})
                if package in self.host_seen:
                    continue
                self.host_seen.add(package)
                copyright_path = Path('/usr/share/doc') / package.split(':')[0] / 'copyright'
                resolved = copyright_path.resolve(strict=True)
                if not resolved.is_relative_to(Path('/usr/share/doc')):
                    raise ValueError('host copyright outside permitted root')
                self.report['notices'].append(notice('host:' + package, str(copyright_path), bounded_file(resolved, MAX_TEXT)))
            if not owners['packages']:
                self.report['unresolved'].append({'id': 'host-ownership-unresolved', 'path': original})

    def local_candidates(self, root):
        members = {(n['artifact'], n['member']): n for n in self.report['native_members']
                   if n['extracted_member_verified']}
        for link in self.report['links']:
            target = members.get((link['artifact'], link['target']))
            if not target or '.so' not in PurePosixPath(link['member']).name:
                continue
            source = root / link['member']
            resolved = source.resolve(strict=True)
            if (not source.is_symlink() or not resolved.is_relative_to(root) or
                    link_target(link['member'], os.readlink(source)) != link['target']):
                raise ValueError('extracted library link mismatch')
            read_verified(resolved, target['sha256'], MAX_MEMBER)
            self.cache.setdefault(source.name, []).append({'path': str(source), 'resolved_path': str(resolved),
                'source': 'verified_extracted_archive', 'artifact': link['artifact'],
                'member': link['member'], 'sha256': target['sha256']})
            link['status'] = 'verified_library_link_within_native_root'
        for native in self.report['native_members']:
            native['resolution_candidates'] = [resolution(n, self.cache) for n in native['needed']]
            for edge in native['resolution_candidates']:
                if edge['status'] == 'missing':
                    self.report['unresolved'].append({'id': 'missing-loader-candidate',
                        'artifact': native['artifact'], 'member': native['member'], 'needed': edge['needed']})

    def collect(self, args):
        native_raw = read_verified(args.native_manifest, NATIVE_MANIFEST_SHA, MAX_TEXT)
        wheel_raw = read_verified(args.wheel_inventory, WHEEL_INVENTORY_SHA, 8 * MAX_TEXT)
        self.report['inputs'] = [{'path': str(args.native_manifest), 'sha256': sha(native_raw)},
                                 {'path': str(args.wheel_inventory), 'sha256': sha(wheel_raw)}]
        self.report['tool_identities'] = []
        for name, path in TOOLS.items():
            resolved = Path(path).resolve(strict=True)
            self.report['tool_identities'].append({'name': name, 'path': str(resolved),
                'sha256': sha(bounded_file(resolved, MAX_ARCHIVE)),
                'version_output': self.command(name, ['--version'])})
        self.cache = parse_loader_cache(self.command('ldconfig', ['-p']))
        self.debs(json_bytes(native_raw)['records'], args.archives.resolve(), args.native_root.resolve())
        self.wheels(json_bytes(wheel_raw)['packages'], args.wheels.resolve())
        self.local_candidates(args.native_root.resolve())
        self.host_candidates()
        self.report['unresolved'].extend([
            {'id': 'static-vendored-source-correspondence', 'detail': 'ELF DT_NEEDED does not enumerate static libraries or prove source/build correspondence.'},
            {'id': 'host-transitive-closure', 'detail': 'Only direct loader-cache candidates were inventoried; host transitive linkage and actual runtime linkage are unqualified.'},
            {'id': 'license-distribution-acceptance', 'detail': 'Text and declarations are evidence, not obligation review or product distribution approval.'},
            {'id': 'outside-scope', 'detail': 'No advisory scan, complete SBOM, model, container, Deno/Pyodide/WASM or production qualification.'}])
        self.report['status'] = 'observed_with_unresolved_findings'


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ['archives', 'native-root', 'native-manifest', 'wheel-inventory', 'wheels', 'evidence-dir']:
        parser.add_argument('--' + name, type=Path, required=True)
    args = parser.parse_args()
    args.evidence_dir.mkdir(parents=True, exist_ok=False)
    (args.evidence_dir / 'logs').mkdir()
    with tempfile.TemporaryDirectory(prefix='raggard-native-inspection-') as temp:
        collector = Collection(args.evidence_dir.resolve(), Path(temp))
        collector.report['invocation'] = [sys.executable, *sys.argv]
        collector.report['observed_at_utc'] = datetime.datetime.now(datetime.timezone.utc).isoformat()
        collector.report['interpreter'] = {'version': sys.version, 'path': sys.executable,
                                          'sha256': sha(Path(sys.executable).resolve().read_bytes())}
        collector.report['collector_sha256'] = sha(Path(__file__).read_bytes())
        collector.report['bounds'] = {'archive_bytes': MAX_ARCHIVE, 'member_bytes': MAX_MEMBER,
                                      'expanded_bytes': MAX_EXPANDED, 'members': MAX_MEMBERS}
        try:
            collector.collect(args)
            code = 2
        except (ValueError, OSError, KeyError, TypeError, zipfile.BadZipFile, tarfile.TarError) as error:
            collector.report['status'] = 'invalid_or_incomplete_input'
            collector.report['error'] = f'{type(error).__name__}: {error}'
            code = 1
        collector.report['exit_code'] = code
        (args.evidence_dir / 'inventory.json').write_text(json.dumps(collector.report, indent=2, sort_keys=True) + '\n')
    print(json.dumps({'status': collector.report['status'], 'exit_code': code,
                      'artifacts': len(collector.report['artifacts']),
                      'native_members': len(collector.report['native_members']),
                      'notices': len(collector.report['notices'])}))
    return code


if __name__ == '__main__':
    sys.exit(main())
