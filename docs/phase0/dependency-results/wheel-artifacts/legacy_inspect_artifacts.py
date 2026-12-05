"""Non-executing inspection of retained public artifacts; no third-party imports."""
import datetime
import email
import hashlib
import json
import pathlib
import tarfile
import zipfile

BASE = pathlib.Path(__file__).parent
records = []
for path in sorted(BASE.glob('*.json')):
    data = json.loads(path.read_text())
    if not isinstance(data, dict) or 'info' not in data or 'urls' not in data:
        continue
    info = data['info']
    record = {
        'name': info['name'], 'version': info['version'],
        'requires_python': info['requires_python'],
        'license_expression': info.get('license_expression'),
        'license': info.get('license'), 'requires_dist': info['requires_dist'],
        'source': f'https://pypi.org/pypi/{info["name"]}/{info["version"]}/json',
        'metadata_sha256': hashlib.sha256(path.read_bytes()).hexdigest(),
        'artifacts': [],
    }
    for artifact in data['urls']:
        local = BASE / 'artifacts' / artifact['filename']
        details = {key: artifact[key] for key in (
            'filename', 'url', 'digests', 'yanked', 'upload_time_iso_8601')}
        details['downloaded'] = local.exists()
        if local.exists():
            details['downloaded_sha256'] = hashlib.sha256(local.read_bytes()).hexdigest()
            details['hash_matches'] = details['downloaded_sha256'] == artifact['digests']['sha256']
            assert details['hash_matches'], local
            if local.suffix == '.whl':
                with zipfile.ZipFile(local) as wheel:
                    metadata = email.message_from_bytes(wheel.read(next(
                        name for name in wheel.namelist() if name.endswith('/METADATA'))))
                    details['wheel_metadata'] = {key: metadata.get_all(key) for key in (
                        'Name', 'Version', 'Requires-Python', 'License',
                        'License-Expression', 'License-File', 'Requires-Dist')}
                    assert metadata['Name'].replace('_', '-').lower() == info['name'].replace('_', '-').lower()
                    assert metadata['Version'] == info['version']
                    details['license_files'] = {name: {
                        'sha256': hashlib.sha256(wheel.read(name)).hexdigest(),
                        'text': wheel.read(name).decode(),
                    } for name in wheel.namelist()
                        if 'license' in name.lower() and '.dist-info/' in name}
            elif info['name'] == 'dspy':
                with tarfile.open(local) as archive:
                    details['sdist_pyproject'] = archive.extractfile('dspy-3.5.0/pyproject.toml').read().decode()
        record['artifacts'].append(details)
    records.append(record)
(BASE / 'artifact-evidence.json').write_text(json.dumps(records, indent=2) + '\n')
print(json.dumps({
    'checked_at': datetime.datetime.now(datetime.timezone.utc).isoformat(),
    'package_versions': len(records),
    'downloaded_artifacts': sum(a['downloaded'] for r in records for a in r['artifacts']),
    'hash_failures': 0,
    'wheel_metadata_identity_failures': 0,
    'licenses': {r['name'] + '==' + r['version']: {
        name: value['text'].splitlines()[:4]
        for artifact in r['artifacts'] for name, value in artifact.get('license_files', {}).items()
    } for r in records},
}, indent=2))
