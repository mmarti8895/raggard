from pathlib import Path
import hashlib
import json
import re
import zipfile

root = Path(__file__).resolve().parent
repo = Path('/home/mars/Desktop/projects/raggard')
sha256 = lambda data: hashlib.sha256(data).hexdigest()
git_blob = lambda data: hashlib.sha1(b'blob ' + str(len(data)).encode() + b'\0' + data).hexdigest()
setup_tree = json.loads((root / 'setupTree.response').read_text())
generator_tree = json.loads((root / 'generator_tree.response').read_text())
vec_tree = json.loads((repo / 'docs/phase0/dependency-results/sqlite-vec-license/resolved-source-tree.json').read_text())
if not (not setup_tree['truncated'] and not generator_tree['truncated'] and not vec_tree['truncated']):
    raise ValueError("Evidence check failed: not setup_tree['truncated'] and not generator_tree['truncated'] and not vec_tree['truncated']")
setup_commit = json.loads((root / 'setup_commit.response').read_text())
generator_commit = json.loads((root / 'generator_commit.response').read_text())
generator_tag = json.loads((root / 'generator_tag.response').read_text())
release = json.loads((root / 'generator_release.response').read_text())
expected_setup = 'fadb0183a6ec70c3f1942de7d232b087ff2bacd1'
expected_generator = '1eed44c38fadf03dd16d9c6e30ec3fafb149a5fc'
if setup_commit['sha'] != expected_setup or generator_commit['sha'] != expected_generator:
    raise ValueError('Unexpected immutable commit identity')
if generator_tag['ref'] != 'refs/tags/0.0.1-alpha.22' or generator_tag['object'] != dict(sha=expected_generator, type='commit', url='https://api.github.com/repos/asg017/sqlite-dist/git/commits/' + expected_generator):
    raise ValueError('Generator tag does not point to expected commit')
if release['tag_name'] != '0.0.1-alpha.22' or release['target_commitish'] != expected_generator:
    raise ValueError('Observed release does not match generator commit')
tree_checks = []
for label, tree, commit in [('setup', setup_tree, setup_commit), ('generator', generator_tree, generator_commit)]:
    directories = [('', commit['tree']['sha'])] + [(entry['path'], entry['sha']) for entry in tree['tree'] if entry['type'] == 'tree']
    for directory, expected in directories:
        entries = [entry for entry in tree['tree'] if entry['path'].rpartition('/')[0] == directory]
        entries.sort(key=lambda entry: (entry['path'].rpartition('/')[2] + ('/' if entry['type'] == 'tree' else '')).encode())
        payload = b''.join(entry['mode'].lstrip('0').encode() + b' ' + entry['path'].rpartition('/')[2].encode() + b'\0' + bytes.fromhex(entry['sha']) for entry in entries)
        actual = hashlib.sha1(b'tree ' + str(len(payload)).encode() + b'\0' + payload).hexdigest()
        if actual != expected:
            raise ValueError('Git tree identity mismatch: ' + label + '/' + directory)
        tree_checks.append(dict(repository=label, directory=directory or '/', sha1=actual, status='PASS'))
bindings = [
    ('setup_action.yml.response', setup_tree, 'action.yml'),
    ('setup_src_main.ts.response', setup_tree, 'src/main.ts'),
    ('setup_version.json.response', setup_tree, 'version.json'),
    ('setup_bundle.response', setup_tree, 'dist/index.js'),
    ('setup_license.response', setup_tree, 'LICENSE'),
    ('gen_src_targets_pip.rs.response', generator_tree, 'src/targets/pip.rs'),
    ('gen_Cargo.toml.response', generator_tree, 'Cargo.toml'),
    ('gen_README.md.response', generator_tree, 'README.md'),
    ('vec_config.response', vec_tree, 'sqlite-dist.toml'),
]
checks = []
for local, tree, upstream in bindings:
    data = (root / local).read_bytes()
    member = next(item for item in tree['tree'] if item['path'] == upstream)
    if not (len(data) == member['size'] and git_blob(data) == member['sha']):
        raise ValueError("Evidence check failed: len(data) == member['size'] and git_blob(data) == member['sha']")
    checks.append(dict(file=local, upstream_path=upstream, bytes=len(data), sha256=sha256(data), git_blob_sha1=git_blob(data), status='PASS'))
selected = json.loads((repo / 'docs/phase0/execution/sqlite-notice-04/selected-wheel.json').read_text())
wheel = Path('/tmp/raggard-sqlite-notice-04/verification/artifacts/wheels') / selected['filename']
data = wheel.read_bytes()
if not (len(data) == selected['size'] and sha256(data) == selected['digests']['sha256']):
    raise ValueError("Evidence check failed: len(data) == selected['size'] and sha256(data) == selected['digests']['sha256']")
manifest = json.loads((repo / 'docs/phase0/dependency-results/sqlite-vec-license/sqlite-dist-manifest.json').read_text())
artifact = next(item for item in manifest['artifacts'] if item['name'] == selected['filename'])
if not (artifact['checksum_sha256'] == sha256(data) and artifact['size'] == len(data)):
    raise ValueError("Evidence check failed: artifact['checksum_sha256'] == sha256(data) and artifact['size'] == len(data)")
with zipfile.ZipFile(wheel) as archive:
    initializer = archive.read('sqlite_vec/__init__.py')
    wheel_metadata = archive.read('sqlite_vec-0.1.9.dist-info/WHEEL').decode()
    package_metadata = archive.read('sqlite_vec-0.1.9.dist-info/METADATA').decode()
helper = (repo / 'docs/phase0/dependency-results/sqlite-vec-license/source/extra_init.py').read_bytes()
if not (initializer.endswith(helper)):
    raise ValueError('Evidence check failed: initializer.endswith(helper)')
prefix = initializer[:-len(helper)]
if not (len(prefix) == 501 and sha256(prefix) == '122a300eab14fae3606dd3376bd269d67e554ab06d7e89cf215067216f8a3d0c'):
    raise ValueError("Evidence check failed: len(prefix) == 501 and sha256(prefix) == '122a300eab14fae3606dd3376bd269d67e554ab06d7e89cf215067216f8a3d0c'")
source = (root / 'gen_src_targets_pip.rs.response').read_bytes()
section = source.split(b'pub(crate) fn base_init_py(', 1)[1].split(b'pub(crate) fn sqlite_utils_init_py(', 1)[0]
template = section.split(b'r#"', 1)[1].split(b'"#', 1)[0]
substitutions = {'version': '0.1.9', 'package_name': 'sqlite-vec', 'entrypoint': 'vec0'}
rendered = template
for key, value in substitutions.items():
    rendered = rendered.replace(('{' + key + '}').encode(), value.encode())
if not (rendered == prefix and rendered + helper == initializer):
    raise ValueError('Evidence check failed: rendered == prefix and rendered + helper == initializer')
(root / 'template-rendered-prefix.py.txt').write_bytes(rendered)
versions = json.loads((root / 'setup_version.json.response').read_text())
if not (sorted(versions, key=lambda entry: entry['createdAt'], reverse=True)[0]['tagName'] == '0.0.1-alpha.22'):
    raise ValueError("Evidence check failed: sorted(versions, key=lambda entry: entry['createdAt'], reverse=True)[0]['tagName'] == '0.0.1-alpha.22'")
output = dict(
    task_id='RG-P0-DEPS-SQLITE-PROVENANCE-05',
    checks=checks,
    tree_checks=tree_checks,
    commit_tree_binding_verified=True,
    observed_tag_commit_binding_verified=True,
    exact_wheel_sha256=sha256(data),
    exact_wheel_size=len(data),
    wheel_metadata=wheel_metadata,
    package_metadata=package_metadata,
    release_manifest_build_info=manifest['build_info'],
    source_commit='1eed44c38fadf03dd16d9c6e30ec3fafb149a5fc',
    source_tree='8d5f808c3c30bf84def6aaf13428db302ae99fd3',
    substitutions=substitutions,
    rendered_prefix_sha256=sha256(rendered),
    rendered_prefix_bytes=len(rendered),
    prefix_exact_match=True,
    complete_initializer_exact_match=True,
    historical_generator_executable_identity_verified=False,
    generator_source_license_paths=[item['path'] for item in generator_tree['tree'] if re.search(r'(?i)(license|notice|copying)', item['path'])],
    generator_cargo_license_field_present=bool(re.search(r'(?m)^license(?:-file)?\s*=', (root / 'gen_Cargo.toml.response').read_text())),
    candidate_code_executed=False,
    upstream_code_executed=False,
    method='Read source as bytes, extract one Rust raw string, substitute three literal data values, compare exact wheel member bytes. No Rust or Python candidate code imported or executed.',
)
(root / 'comparison.json').write_text(json.dumps(output, indent=2) + '\n')
for receipt in root.glob('*.receipt.json'):
    record = json.loads(receipt.read_text())
    path = receipt.with_name(receipt.name.replace('.receipt.json', '.response'))
    content = path.read_bytes()
    if record['response_path'] != path.name or record['bytes'] != len(content) or record['sha256'] != sha256(content):
        raise ValueError('Source receipt mismatch: ' + path.name)
print(json.dumps(output, indent=2))
