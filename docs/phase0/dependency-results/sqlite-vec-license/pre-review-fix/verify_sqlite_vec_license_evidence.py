"""Verify retained sqlite-vec release/source evidence without executing upstream code."""
import hashlib
import json
from pathlib import Path
import tarfile
import zipfile

base = Path(__file__).resolve().parent
wheel = base.parent / 'artifacts/wheels/sqlite_vec-0.1.9-py3-none-manylinux_2_17_x86_64.manylinux2014_x86_64.manylinux1_x86_64.whl'
expected_commit = 'e9f598abfa0c06b328d8fe5da9c3760cce74be10'
expected_wheel_sha256 = '1515727990b49e79bcaf75fdee2ffc7d461f8b66905013231251f1c8938e7786'


def require(condition, message):
    if not condition:
        raise ValueError(message)


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    tag = json.loads((base / 'tag-ref.json').read_text())
    commit = json.loads((base / 'commit.json').read_text())
    tree = json.loads((base / 'resolved-source-tree.json').read_text())
    release = json.loads((base / 'release.json').read_text())
    require(tag['object']['sha'] == commit['sha'] == expected_commit, 'source commit mismatch')
    require(commit['tree']['sha'] == tree['sha'] and not tree['truncated'], 'source tree mismatch')
    require(release['tag_name'] == 'v0.1.9', 'release version mismatch')
    require(digest(wheel) == expected_wheel_sha256, 'selected wheel mismatch')
    source_index = {entry['path']: entry for entry in tree['tree']}
    source_evidence = json.loads((base / 'source-evidence.json').read_text())
    for item in source_evidence['files']:
        raw = (base / item['local_path']).read_bytes()
        blob = hashlib.sha1(f'blob {len(raw)}\0'.encode() + raw).hexdigest()
        require(blob == item['git_blob_sha1'] == source_index[item['source_path']]['sha'], 'source blob mismatch')
        require(hashlib.sha256(raw).hexdigest() == item['sha256'], 'retained source hash mismatch')
    release_index = {entry['name']: entry for entry in release['assets']}
    for name in ('checksums.txt', 'sqlite-dist-manifest.json', 'sqlite-vec-0.1.9-loadable-linux-x86_64.tar.gz'):
        require('sha256:' + digest(base / name) == release_index[name]['digest'], 'release artifact mismatch')
        require((base / name).stat().st_size == release_index[name]['size'], 'release artifact size mismatch')
    manifest = json.loads((base / 'sqlite-dist-manifest.json').read_text())
    published_wheel = [entry for entry in manifest['artifacts'] if entry['name'] == wheel.name]
    require(len(published_wheel) == 1, 'release manifest wheel identity missing or duplicated')
    require(published_wheel[0]['checksum_sha256'] == expected_wheel_sha256 and published_wheel[0]['size'] == wheel.stat().st_size, 'wheel not bound to upstream release manifest')
    with zipfile.ZipFile(wheel) as archive:
        native = archive.read('sqlite_vec/vec0.so')
        initializer = archive.read('sqlite_vec/__init__.py')
        license_members = [name for name in archive.namelist() if any(token in name.lower() for token in ('license', 'licence', 'copying', 'notice'))]
    with tarfile.open(base / 'sqlite-vec-0.1.9-loadable-linux-x86_64.tar.gz') as archive:
        members = [member for member in archive.getmembers() if member.isfile()]
        require(len(members) == 1 and members[0].name == 'vec0.so' and members[0].size < 1024 * 1024, 'unexpected release binary archive')
        released_native = archive.extractfile(members[0]).read()
    require(native == released_native, 'wheel and release native binaries differ')
    extra = (base / 'source/extra_init.py').read_bytes()
    require(initializer.endswith(extra), 'wheel initializer does not include exact tagged Python helper')
    require(not license_members, 'wheel license state changed')
    report = {
        'task_id': 'RG-P0-DEPS-LICENSES-03',
        'status': 'source_license_evidence_recovered_distribution_unreviewed',
        'selected_wheel': {'filename': wheel.name, 'sha256': expected_wheel_sha256, 'source_release_manifest_match': True, 'embedded_license_files': []},
        'source_commit': expected_commit,
        'source_tree': tree['sha'],
        'source_licenses': [item for item in source_evidence['files'] if item['source_path'].startswith('LICENSE-')],
        'native_binary': {'bytes': len(native), 'sha256': hashlib.sha256(native).hexdigest(), 'matches_exact_release_payload': True},
        'python_helper': {'sha256': hashlib.sha256(extra).hexdigest(), 'exact_tagged_helper_is_wheel_initializer_suffix': True, 'generated_prefix_source_not_independently_reproduced': True},
        'commit_signature_verified': commit['verification']['verified'],
        'publisher_attestation': 'not_verified',
        'reproducible_build': 'not_performed',
        'native_transitive_license_closure': 'unreviewed',
        'distribution_approval': 'not_granted',
        'wheel_notice_deficiency': 'unchanged',
        'upstream_code_executed': False,
    }
    (base / 'sqlite-vec-license-evidence.json').write_text(json.dumps(report, indent=2) + '\n')
    print(json.dumps({'status': report['status'], 'source_licenses': len(report['source_licenses']), 'wheel_manifest_match': True, 'native_payload_match': True, 'wheel_notice_deficiency': 'unchanged', 'distribution_approval': 'not_granted'}))


if __name__ == '__main__':
    main()
