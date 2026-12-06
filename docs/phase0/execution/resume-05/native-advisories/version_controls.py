"""Literal positive and negative Debian ordering controls; no candidate execution."""
from pathlib import Path
import hashlib, json, subprocess

ROOT = Path(__file__).resolve().parent
CONTROLS = [
    ('older OpenSSL revision matches affected predicate', '3.0.13-0ubuntu3.17', 'lt', '3.0.13-0ubuntu3.18', 0),
    ('exact fixed OpenSSL revision rejects affected predicate', '3.0.13-0ubuntu3.18', 'lt', '3.0.13-0ubuntu3.18', 1),
    ('newer OpenSSL revision rejects affected predicate', '3.0.13-0ubuntu3.19', 'lt', '3.0.13-0ubuntu3.18', 1),
    ('numeric Debian revision is not lexical ordering', '2.39-0ubuntu8.9', 'lt', '2.39-0ubuntu8.12', 0),
    ('epoch is significant', '1:1.3.dfsg-3.1ubuntu2.3', 'gt', '1.3.dfsg-3.1ubuntu2.3', 0),
    ('omitted epoch equals explicit zero', '1.3.dfsg-3.1ubuntu2.3', 'eq', '0:1.3.dfsg-3.1ubuntu2.3', 0),
    ('tilde sorts before final release', '1.0~rc1', 'lt', '1.0', 0),
    ('retained PostgreSQL exact boundary is not below itself', '16.15-0ubuntu0.24.04.1', 'lt', '16.15-0ubuntu0.24.04.1', 1),
]
records = []
for label, actual, operation, boundary, expected in CONTROLS:
    cmd = ['/usr/bin/dpkg', '--compare-versions', actual, operation, boundary]
    r = subprocess.run(cmd, capture_output=True, text=True, timeout=5,
                       env={'PATH': '/usr/bin:/bin', 'LANG': 'C', 'LC_ALL': 'C'})
    records.append({'control': label, 'argv': cmd, 'expected_exit_code': expected,
                    'actual_exit_code': r.returncode, 'stdout': r.stdout,
                    'stderr': r.stderr, 'pass': r.returncode == expected})
result = {'literal_oracles': True, 'dpkg_sha256': hashlib.sha256(Path('/usr/bin/dpkg').read_bytes()).hexdigest(),
          'controls': records, 'pass': all(row['pass'] for row in records)}
(ROOT / 'version-controls.json').write_text(json.dumps(result, indent=2) + '\n')
print(json.dumps({'controls': len(records), 'passed': sum(row['pass'] for row in records), 'pass': result['pass']}))
raise SystemExit(0 if result['pass'] else 1)
