"""Inspect wheel bytes without extracting, installing, or importing packages."""
import argparse
import base64
import csv
import email
import hashlib
import io
import itertools
import json
import math
from pathlib import Path, PurePosixPath
import re
import stat
import sys
import zipfile

MAX_WHEEL = 128 * 1024 * 1024
MAX_MEMBER = 64 * 1024 * 1024
MAX_EXPANDED = 512 * 1024 * 1024
MAX_TAGS = 4096
NO_SELECTION = object()


def normalized(name):
    return re.sub(r'[-_.]+', '-', name).lower()


def expanded_tags(tags):
    result = set()
    count = 0
    for tag in tags:
        axes = [part.split('.') for part in tag.split('-')]
        if len(axes) != 3 or any(not component for axis in axes for component in axis):
            raise ValueError('invalid wheel Tag')
        count += math.prod(len(axis) for axis in axes)
        if count > MAX_TAGS:
            raise ValueError('wheel Tag expansion exceeds limit')
        result.update(itertools.product(*axes))
    return result


def inspect_wheel(path, published, info):
    if path.is_symlink() or not path.is_file() or path.stat().st_size > MAX_WHEEL:
        raise ValueError('missing, linked, or oversized wheel')
    raw = path.read_bytes()
    digest = hashlib.sha256(raw).hexdigest()
    if digest != published['digests']['sha256']:
        raise ValueError('wheel hash mismatch')
    result = {key: published.get(key) for key in ('filename', 'url', 'digests', 'yanked', 'upload_time_iso_8601')}
    result.update(downloaded=True, downloaded_sha256=digest, hash_matches=True)
    with zipfile.ZipFile(io.BytesIO(raw)) as wheel:
        members = wheel.infolist()
        names = [member.filename for member in members]
        if len(names) != len(set(names)):
            raise ValueError('duplicate wheel members')
        if sum(member.file_size for member in members) > MAX_EXPANDED:
            raise ValueError('oversized expanded wheel')
        for member in members:
            name = PurePosixPath(member.filename)
            if name.is_absolute() or '..' in name.parts or '\\' in member.filename or stat.S_ISLNK(member.external_attr >> 16):
                raise ValueError('unsafe wheel member')
            if member.file_size > MAX_MEMBER:
                raise ValueError('oversized wheel member')
        metadata_names = [name for name in names if name.endswith('.dist-info/METADATA')]
        if len(metadata_names) != 1:
            raise ValueError('wheel requires exactly one METADATA')
        metadata_path = metadata_names[0]
        metadata = email.message_from_bytes(wheel.read(metadata_path))
        if normalized(metadata.get('Name', '')) != normalized(info['name']) or metadata.get('Version') != info['version']:
            raise ValueError('wheel metadata identity mismatch')
        if len(metadata.get_all('Name', [])) != 1 or len(metadata.get_all('Version', [])) != 1:
            raise ValueError('duplicate wheel metadata identity')
        result['wheel_metadata'] = {key: metadata.get_all(key) for key in ('Name', 'Version', 'Requires-Python', 'License', 'License-Expression', 'License-File', 'Requires-Dist')}
        dist = str(PurePosixPath(metadata_path).parent)
        wheel_path = f'{dist}/WHEEL'
        if [name for name in names if name.endswith('.dist-info/WHEEL')] != [wheel_path]:
            raise ValueError('wheel requires exactly one matching WHEEL metadata file')
        wheel_metadata = email.message_from_bytes(wheel.read(wheel_path))
        if wheel_metadata.get_all('Wheel-Version', []) != ['1.0']:
            raise ValueError('unsupported or missing Wheel-Version')
        if wheel_metadata.get_all('Root-Is-Purelib', []) not in (['true'], ['false']):
            raise ValueError('invalid or missing Root-Is-Purelib')
        wheel_tags = wheel_metadata.get_all('Tag', [])
        if not wheel_tags or any(not re.fullmatch(r'[A-Za-z0-9_.]+-[A-Za-z0-9_.]+-[A-Za-z0-9_.]+', tag) for tag in wheel_tags):
            raise ValueError('invalid or missing wheel Tag')
        declared_tags = expanded_tags(wheel_tags)
        filename_tags = expanded_tags(['-'.join(path.name[:-4].rsplit('-', 3)[1:])])
        if declared_tags != filename_tags:
            raise ValueError('wheel Tag does not match artifact filename')
        result['wheel_format'] = {'version': '1.0', 'root_is_purelib': wheel_metadata['Root-Is-Purelib'] == 'true', 'tags': sorted('-'.join(tag) for tag in declared_tags)}
        declared_names = {candidate for name in metadata.get_all('License-File', []) for candidate in (f'{dist}/{name}', f'{dist}/licenses/{name}') if candidate in names}
        license_names = [name for name in names if not name.endswith('/') and (name in declared_names or any(token in PurePosixPath(name).name.lower() for token in ('license', 'licence', 'copying', 'copyright', 'notice')))]
        result['license_files'] = {name: {'sha256': hashlib.sha256(wheel.read(name)).hexdigest(), 'text': wheel.read(name).decode('utf-8', errors='replace')} for name in license_names}
        missing_declared = [name for name in metadata.get_all('License-File', []) if f'{dist}/{name}' not in names and f'{dist}/licenses/{name}' not in names]
        result['missing_declared_license_files'] = missing_declared
        result['license_evidence_status'] = 'present_unreviewed' if result['license_files'] and not missing_declared and all(x['text'].strip() for x in result['license_files'].values()) else 'missing'
        result['license_approval'] = 'unreviewed'
        result['native_members'] = [name for name in names if name.endswith(('.so', '.dll', '.dylib', '.pyd', '.a', '.wasm')) or '.so.' in name]
        result['vendored_paths'] = sorted({name.split('/')[0] for name in names if any(part in name.lower() for part in ('vendor', '.libs/', '_libs/', 'third_party', 'third-party'))})
        result['native_and_vendored_closure'] = 'unreviewed'
        record_path = f'{dist}/RECORD'
        if record_path not in names:
            raise ValueError('wheel requires RECORD')
        if record_path in names:
            rows = list(csv.reader(io.StringIO(wheel.read(record_path).decode())))
            seen = set()
            for row in rows:
                if len(row) != 3 or row[0] in seen or row[0] not in names:
                    raise ValueError('invalid wheel RECORD membership')
                name, recorded_hash, size = row
                seen.add(name)
                data = wheel.read(name)
                if size and int(size) != len(data):
                    raise ValueError('wheel RECORD size mismatch')
                if recorded_hash:
                    algorithm, encoded = recorded_hash.split('=', 1)
                    if algorithm not in ('sha256', 'sha384', 'sha512'):
                        raise ValueError('unsupported wheel RECORD hash')
                    actual = base64.urlsafe_b64encode(hashlib.new(algorithm, data).digest()).decode().rstrip('=')
                    if actual != encoded:
                        raise ValueError('wheel RECORD hash mismatch')
                elif name not in (record_path, f'{dist}/RECORD.jws', f'{dist}/RECORD.p7s'):
                    raise ValueError('unhashed wheel RECORD member')
            if set(name for name in names if not name.endswith('/')) - seen - {f'{dist}/RECORD.jws', f'{dist}/RECORD.p7s'}:
                raise ValueError('unrecorded wheel member')
            result['record_validation'] = 'verified'
    return result


def collect(metadata_dir, wheel_dir, selection=NO_SELECTION):
    records = []
    selected = None
    if selection is not NO_SELECTION:
        if not isinstance(selection, dict) or not isinstance(selection.get('packages'), list) or not selection['packages']:
            raise ValueError('invalid selection: requires a nonempty packages list')
        for item in selection['packages']:
            if not isinstance(item, dict) or any(not isinstance(item.get(key), str) or not item[key]
                                                for key in ('name', 'version', 'filename', 'sha256', 'metadata_sha256')):
                raise ValueError('invalid selection: incomplete package pin')
        selected = {normalized(item['name']): item for item in selection['packages']}
        if len(selected) != len(selection['packages']):
            raise ValueError('duplicate selected package')
    seen = set()
    for path in sorted(metadata_dir.glob('*.json')):
        raw = path.read_bytes()
        data = json.loads(raw)
        if not isinstance(data, dict) or 'info' not in data or 'urls' not in data:
            continue
        info = data['info']
        name = normalized(info['name'])
        if selected is not None and name not in selected:
            continue
        if name in seen:
            raise ValueError('duplicate metadata package')
        seen.add(name)
        item = selected[name] if selected else None
        if item and (info['version'] != item['version'] or hashlib.sha256(raw).hexdigest() != item['metadata_sha256']):
            raise ValueError('selected metadata mismatch')
        candidates = [entry for entry in data['urls'] if entry['filename'].endswith('.whl') and (entry['filename'] == item['filename'] if item else (wheel_dir / entry['filename']).exists())]
        if len(candidates) != 1:
            raise ValueError('requires exactly one selected wheel per package')
        published = candidates[0]
        if Path(published['filename']).name != published['filename'] or published.get('yanked'):
            raise ValueError('unsafe filename or yanked selected wheel')
        if item and published['digests']['sha256'] != item['sha256']:
            raise ValueError('selected artifact hash mismatch')
        record = {'name': info['name'], 'version': info['version'], 'purl': f'pkg:pypi/{name}@{info["version"]}', 'requires_python': info.get('requires_python'), 'license_expression': info.get('license_expression'), 'license_declared': info.get('license'), 'requires_dist': info.get('requires_dist'), 'metadata_sha256': hashlib.sha256(raw).hexdigest(), 'source': f'https://pypi.org/pypi/{name}/{info["version"]}/json', 'artifacts': [inspect_wheel(wheel_dir / published['filename'], published, info)]}
        records.append(record)
    if not records or selected is not None and seen != set(selected):
        raise ValueError('missing selected package metadata')
    missing = [record['name'] for record in records if record['artifacts'][0]['license_evidence_status'] == 'missing']
    return {'schema_version': 1, 'scope': 'Selected Python wheel artifact inventory and embedded license evidence. No imports or installs. Not an installed or complete product SBOM.', 'status': 'incomplete_license_evidence' if missing else 'collected_unreviewed', 'production_approval': 'not_granted', 'license_approval': 'unreviewed', 'missing_license_evidence': missing, 'excluded': ['model assets', 'container images', 'operating-system packages', 'Deno/Pyodide runtime assets', 'complete native/vendored transitive closure'], 'packages': records}


def main():
    base = Path(__file__).resolve().parent
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--metadata-dir', type=Path, default=base)
    parser.add_argument('--wheel-dir', type=Path, default=base / 'artifacts')
    parser.add_argument('--selection', type=Path)
    parser.add_argument('--output', type=Path, default=base / 'artifact-evidence.json')
    args = parser.parse_args()
    try:
        selection = json.loads(args.selection.read_text()) if args.selection else NO_SELECTION
        report = collect(args.metadata_dir, args.wheel_dir, selection)
        args.output.write_text(json.dumps(report, indent=2, sort_keys=True) + '\n')
    except (ValueError, OSError, KeyError, TypeError, zipfile.BadZipFile) as error:
        print(f'Artifact inspection failed: {type(error).__name__}: {error}', file=sys.stderr)
        return 1
    print(json.dumps({'status': report['status'], 'packages': len(report['packages']), 'missing_license_evidence': report['missing_license_evidence'], 'production_approval': 'not_granted'}))
    return 2 if report['missing_license_evidence'] else 0


if __name__ == '__main__':
    sys.exit(main())
