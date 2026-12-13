import ast
import hashlib
import json
from pathlib import Path

repo = Path('/home/mars/Desktop/projects/raggard')
root = repo / 'evaluation/dependencies/postgres_controls'
baseline_dir = repo / 'docs/phase0/execution/postgres-credentials-18/baseline-source'
baseline = json.loads((baseline_dir.parent / 'baseline.json').read_text())
def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()
def constant(path, name):
    tree = ast.parse(path.read_text())
    for node in tree.body:
        if isinstance(node, ast.Assign) and any(isinstance(t, ast.Name) and t.id == name for t in node.targets):
            return ast.literal_eval(node.value)
    raise AssertionError((path, name))

def only_replacements(path, replacements):
    old = (baseline_dir / (path.name + '.txt')).read_text()
    expected = old
    for before, after in replacements:
        assert expected.count(before) == 1, (path, before)
        expected = expected.replace(before, after)
    assert path.read_text() == expected, str(path)

qualifier = root / 'qualify.py'
assert digest(qualifier) == '83c5a97829943d7b5538280f64c729d4157598708ebca4bb792b1936ca715740'
assert digest(root / 'test_qualify_credentials.py') == 'fbbb1a6c9aee933334434d6c1a462267958eaa18f9f4fa5dcae76af8c70d35ef'
namespace_manifest = repo / 'eval/manifests/postgresql-namespace-candidate.json'
links = [
    (root/'historical_tests.py', 'SOURCE_HASHES', qualifier),
    (namespace_manifest, 'qualifier_sha256', qualifier),
    (root/'namespace.py', 'MANIFEST_SHA', namespace_manifest),
    (root/'test_namespace_interruption.py', 'ENTRY_SHA256', root/'namespace.py'),
    (root/'index_profile.py', 'NAMESPACE_SHA', root/'namespace.py'),
    (root/'index.py', 'PROFILE_SHA', root/'index_profile.py'),
    (root/'prepare_index.py', 'PROFILE_SHA', root/'index_profile.py'),
    (root/'test_index_interruption.py', 'ENTRY_SHA256', root/'index.py'),
]
records=[]
for consumer, field, source in links:
    value = json.loads(consumer.read_text())[field] if consumer.suffix == '.json' else constant(consumer, field)
    if field == 'SOURCE_HASHES': value = value['qualify.py']
    assert value == digest(source), (consumer, field, value, digest(source))
    only_replacements(consumer, [(baseline[str(source.relative_to(repo))], value)])
    records.append({'consumer':str(consumer.relative_to(repo)),'field':field,'source':str(source.relative_to(repo)),'source_sha256':value,'consumer_sha256':digest(consumer)})
unchanged=['test_qualify.py','test_candidate.py','test_historical_tests.py','test_namespace.py','test_index.py']
for name in unchanged:
    assert (root/name).read_bytes() == (baseline_dir/(name+'.txt')).read_bytes(), name
assert digest(repo/'eval/manifests/postgresql-index-candidate.json') == baseline['eval/manifests/postgresql-index-candidate.json']
result={'task':'RG-P0-PG-CREDENTIALS-18','status':'passed','source_sha256':digest(qualifier),'links':records,'preserved_original_test_files':unchanged,'index_artifact_manifest_unchanged':True,'historical_launcher_changes':'Only qualifier source hash; original historical methods untouched.'}
Path('/tmp/raggard-pg-credentials-18/security/pin-review.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps(result,indent=2))
