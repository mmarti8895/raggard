import hashlib
import importlib.util
import json
from pathlib import Path
import sys
from unittest.mock import patch

ROOT = Path('/tmp/raggard-pg-probe-17/test-audit')
results = []
for variant, scenario in [
    ('baseline', 'external_origin'),
    ('allow_external_transitive_origin', 'external_origin'),
    ('baseline', 'changed_site_source'),
    ('skip_site_transitive_digest', 'changed_site_source'),
    ('baseline', 'closed_socket'),
    ('accept_closed_socket', 'closed_socket'),
]:
    spec = importlib.util.spec_from_file_location('audit_tests', ROOT / variant / 'test_index.py')
    tests = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(tests)
    helper_name = '_raggard_probe17_inert_helper'
    action = 'sock.close(); guard("socket.bind", (sock, (host, 0)))' if scenario == 'closed_socket' else None
    tail = 'import ' + helper_name if scenario != 'closed_socket' else None
    with tests.ProbeInitializerChecks().package(action=action, tail=tail) as (guard, proof, target):
        snapshot_path = Path(proof.base.manifest['snapshot']['path'])
        snapshot = json.loads(snapshot_path.read_text())
        if scenario == 'external_origin':
            helper = proof.base.environment / (helper_name + '.py')
            helper.write_text('VALUE = 1\n')
            import_root = helper.parent
        elif scenario == 'changed_site_source':
            helper = proof.base.site / (helper_name + '.py')
            helper.write_text("with open(__file__, 'a') as stream: stream.write('# changed after import started\\n')\n")
            snapshot['members'].append({'path': str(helper.relative_to(proof.base.environment)),
                'type': 'regular', 'sha256': hashlib.sha256(helper.read_bytes()).hexdigest()})
            snapshot_path.write_text(json.dumps(snapshot))
            proof.base.manifest['snapshot']['sha256'] = hashlib.sha256(snapshot_path.read_bytes()).hexdigest()
            import_root = proof.base.site
        else:
            import_root = proof.base.site
        try:
            with patch.object(sys, 'path', [str(import_root), *sys.path]):
                guard.initialize_probe(proof)
            outcome = 'accepted'
            detail = guard.audit_record()['probe_initialization']
        except ValueError as error:
            outcome = 'rejected'
            detail = str(error)
        finally:
            sys.modules.pop(helper_name, None)
        expected = 'rejected' if variant == 'baseline' else 'accepted'
        assert outcome == expected, (variant, scenario, outcome)
        results.append({'variant': variant, 'scenario': scenario, 'outcome': outcome, 'detail': detail})
(ROOT / 'adversarial-results.json').write_text(json.dumps(results, indent=2) + '\n')
print(json.dumps(results, indent=2))
