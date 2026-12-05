import hashlib
import json
from pathlib import Path
import shutil

root = Path('/tmp/raggard-resume-05/oauth-review')
candidate = Path('/tmp/raggard-resume-05/oauth/evaluation/oauth')
base = Path('/home/mars/Desktop/projects/raggard/evaluation/oauth')
paths = ['oauth_eval.py', 'memory_guard.py', 'test_memory_guard.py', 'README.md', 'tests/test_oauth_eval.py']
hashes = {}
for name, origin in [('candidate-initial', candidate), ('base-original', base)]:
    target = root / name
    for relative in paths:
        source = origin / relative
        dest = target / relative
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(source, dest)
        hashes[f'{name}/{relative}'] = hashlib.sha256(source.read_bytes()).hexdigest()

feature_red = root / 'feature-red-base'
shutil.copytree(root / 'candidate-initial', feature_red, dirs_exist_ok=True)
shutil.copyfile(base / 'oauth_eval.py', feature_red / 'oauth_eval.py')

source = (root / 'candidate-initial/oauth_eval.py').read_text()
mutations = {
    'uncapped': ('min(100, self.rejections[key] + 1)', 'self.rejections[key] + 1'),
    'wrong-category': ('category = _CallbackCategory.UNKNOWN_PARAMETER', 'category = _CallbackCategory.DUPLICATE_PARAMETER'),
    'false-not-started': ('else {"status": "not_started"}', 'else {"status": "available", "rejections": {}}'),
    'false-unavailable': ('"callback_diagnostics": {"status": "unavailable"}', '"callback_diagnostics": {"status": "not_started"}'),
    'raw-diagnostic': ('self.rejections[key] = min(100, self.rejections[key] + 1)', 'self.rejections[key] = min(100, self.rejections[key] + 1)\n                        self.rejections["synthetic-secret-field"] = "synthetic-secret-value"'),
}
for name, (old, new) in mutations.items():
    target = root / ('mutant-' + name)
    shutil.copytree(root / 'candidate-initial', target, dirs_exist_ok=True)
    assert old in source, name
    # Inject into the typed-rejection branch only; other mutations are global.
    mutated = source.replace(old, new, 1 if name == 'raw-diagnostic' else -1)
    compile(mutated, str(target / 'oauth_eval.py'), 'exec')
    (target / 'oauth_eval.py').write_text(mutated)
(root / 'initial-hashes.json').write_text(json.dumps(hashes, indent=2) + '\n')
print(json.dumps({'snapshots': 3, 'mutants': len(mutations), 'sha256': hashes['candidate-initial/oauth_eval.py']}, sort_keys=True))
