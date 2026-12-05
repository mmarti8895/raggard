import hashlib
import importlib.util
import json
from pathlib import Path
import sys
from types import SimpleNamespace
from unittest.mock import patch

out = Path('/tmp/raggard-resume-05/deps-review/adversarial')
source = Path('/tmp/raggard-resume-05/postgres/evaluation/dependencies/postgres_controls/qualify.py')
spec = importlib.util.spec_from_file_location('review_qualify', source)
module = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = module
spec.loader.exec_module(module)
blob = out / 'synthetic-archive.txt'
blob.write_text('Synthetic invalid archive. No package bytes.\n')
records = [{'package': name, 'version': '16.15-0ubuntu0.24.04.1', 'archive': str(blob), 'bytes': blob.stat().st_size, 'sha256': hashlib.sha256(blob.read_bytes()).hexdigest()} for name in ('libpq5', 'postgresql-16', 'postgresql-client-16')]
manifest = out / 'synthetic-manifest.json'
manifest.write_text(json.dumps({'records': records}))
reached = []
def intercept(command, env, directory, name, timeout):
    reached.append({'name': name, 'argv': command})
    raise RuntimeError('review sentinel: stopped before any native subprocess')
def ps_only(command, **kwargs):
    if command[:1] != ['ps']:
        raise RuntimeError('unexpected subprocess command')
    return SimpleNamespace(stdout=b'synthetic-row\n')
args = SimpleNamespace(evidence_dir=Path('/tmp/raggard-resume-05/pg-lab/review-adversarial-identity-01'),native_root=Path('/tmp/raggard-resume-02/native-root'),native_manifest=manifest)
with patch.object(module,'process',intercept), patch.object(module.subprocess,'run',ps_only):
    code = module.qualify(args)
result={'evaluator_sha256':hashlib.sha256(source.read_bytes()).hexdigest(),'manifest_sha256':hashlib.sha256(manifest.read_bytes()).hexdigest(),'arbitrary_nonarchive_manifest_passed_all_identity_checks':bool(reached),'first_intercepted_command':reached,'exit_code':code,'no_native_subprocess_started':True,'limits':'in-memory process interceptor and synthetic ps response; no behavioral cases run; this does not invalidate retained real archive evidence'}
(out/'identity-probe-result.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps(result,indent=2))
