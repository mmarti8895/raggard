import json
from pathlib import Path
import subprocess
import sys
import time

root = Path(__file__).resolve().parent
runner = '/tmp/raggard-resume-02/candidate-venv/bin/python'
checks = [
    ('base-original', None, 0),
    ('feature-red-base', 'diagnostic', 1),
    ('mutant-uncapped', 'counts_saturate', 1),
    ('mutant-wrong-category', 'classification', 1),
    ('mutant-false-not-started', 'not_started_before', 1),
    ('mutant-false-unavailable', 'unavailable_on', 1),
    ('mutant-raw-diagnostic', 'count_listener', 1),
]
results = []
for name, selection, expected in checks:
    args = [runner, '-I', '-B', '-m', 'unittest', 'discover', '-s', str(root / name / 'tests'), '-v']
    if selection:
        args += ['-k', selection]
    started = time.monotonic()
    proc = subprocess.run(args, capture_output=True, text=True, timeout=60)
    output = proc.stdout + proc.stderr
    (root / (name + '.log')).write_text(output)
    summary = [line for line in output.splitlines() if line.startswith(('Ran ', 'OK', 'FAILED'))]
    row = {'snapshot': name, 'command': args, 'expected_exit': expected, 'actual_exit': proc.returncode,
           'seconds': round(time.monotonic() - started, 3), 'summary': summary,
           'assertion_failure': 'AssertionError:' in output, 'error_count_present': 'errors=' in output}
    results.append(row)
    print(json.dumps(row, sort_keys=True), flush=True)
    (root / 'mutation-results.json').write_text(json.dumps(results, indent=2) + '\n')
    if proc.returncode != expected or (expected and ('AssertionError:' not in output or 'errors=' in output)):
        raise SystemExit('Unexpected result, preserved log: ' + name)
