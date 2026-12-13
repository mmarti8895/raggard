"""Freeze data references using authenticated original proof; no prefix preparation."""
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import stat
import sys

ROOT = Path('/home/mars/Desktop/projects/raggard')
OUT = Path('/tmp/raggard-pg-index-14/profile')
path = OUT / 'index_profile.py'
spec = importlib.util.spec_from_file_location('index_profile_manifest_generation', path)
p = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = p
spec.loader.exec_module(p)
p._check_host()
p._read(p.NAMESPACE, p.NAMESPACE_SHA)
spec = importlib.util.spec_from_file_location('index_namespace_manifest_generation', p.NAMESPACE)
n = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = n
spec.loader.exec_module(n)
base, _ = n.verify_namespace(n.RunPaths.from_path(p.RUN_PARENT / 'pgdg16-namespace-index13-manifest'))
assert not p.COMBINED_ROOT.exists()


def ref(path):
    raw = p._read(path)
    return {'path': str(path.relative_to(ROOT)) if path.is_relative_to(ROOT) else str(path),
            'bytes': len(raw), 'sha256': hashlib.sha256(raw).hexdigest()}


manifest = {'schema_version': 1, 'profile': 'pgdg16-index', 'status': 'evaluation_only_unqualified',
            'combined_root': str(p.COMBINED_ROOT), 'combined_root_mode': '0o700',
            'owner': {'uid': os.getuid(), 'gid': os.getgid()},
            'base_root': str(base.native.inputs.native_root),
            'base_root_mode': oct(stat.S_IMODE(base.native.inputs.native_root.lstat().st_mode)),
            'base_manifest': ref(ROOT / 'eval/manifests/postgresql-pgdg16-alias.json'),
            'extension_archive': ref(Path('/tmp/raggard-pg-index-13/postgresql-16-pgvector_0.8.7-2.pgdg24.04+1_amd64.deb')),
            'extension_inventory': ref(ROOT / 'docs/phase0/execution/postgres-index-13/archive-inventory.json'),
            'extension_package': {'name': 'postgresql-16-pgvector', 'version': '0.8.7-2.pgdg24.04+1', 'architecture': 'amd64'},
            'directory_policy': 'Archive root0755 is payload metadata; fresh owned combined container0700. Shared archive directories require identical mode/type; all output members owned by declared uid/gid. Every non-directory collision fails.'}
assert manifest['extension_archive']['sha256'] == '8db618ce0d3505fbe81edcbcb6518be0e113bb9ce4f569f934b0101bcba4bfc2'
base_records = p._base_records(manifest)
p._verify_tree(base.native.inputs.native_root, base_records, int(manifest['base_root_mode'], 8), os.getuid(), os.getgid())
archive = Path(manifest['extension_archive']['path'])
inventory = json.loads(p._read(ROOT / manifest['extension_inventory']['path'], manifest['extension_inventory']['sha256']))
extension, _ = p._parse_tar(p._decode(archive, '--fsys-tarfile'))
control, _ = p._parse_tar(p._decode(archive, '--ctrl-tarfile'))
p._check_inventory(extension, inventory['sections']['payload']['members'])
p._check_inventory(control, inventory['sections']['control']['members'])
combined = p._merge(base_records, extension)
manifest['combined_tree_sha256'] = p._tree_digest(combined, {'mode': '0o700', **manifest['owner']})
manifest['counts'] = {'base_non_directory': sum(x['type'] != 'directory' for x in base_records.values()),
                      'extension_non_directory': sum(x['type'] != 'directory' for x in extension.values()),
                      'combined_non_directory': sum(x['type'] != 'directory' for x in combined.values()),
                      'combined_directories_excluding_root': sum(x['type'] == 'directory' and k != '.' for k, x in combined.items()),
                      'shared_directories_including_archive_root': sum(k in base_records for k, x in extension.items() if x['type'] == 'directory')}
manifest['extension_library'] = extension['usr/lib/postgresql/16/lib/vector.so']
manifest['extension_control'] = extension['usr/share/postgresql/16/extension/vector.control']
manifest['extension_sql'] = extension['usr/share/postgresql/16/extension/vector--0.8.7.sql']
assert manifest['counts']['combined_non_directory'] == 2015
(OUT / 'postgresql-index-candidate.json').write_text(json.dumps(manifest, indent=2) + '\n')
report = {'action': 'data-only original proof plus authenticated archive parsing; no candidate imports/loads/processes or prefix creation',
          'combined_prefix_absent': not p.COMBINED_ROOT.exists(), 'base_provenance': base.native.provenance,
          'namespace_proof': base.namespace_proof, 'manifest': ref(OUT / 'postgresql-index-candidate.json'), 'counts': manifest['counts']}
(OUT / 'manifest-generation.json').write_text(json.dumps(report, indent=2) + '\n')
print(json.dumps({'manifest': report['manifest'], 'counts': report['counts'], 'combined_prefix_absent': report['combined_prefix_absent']}, indent=2))
