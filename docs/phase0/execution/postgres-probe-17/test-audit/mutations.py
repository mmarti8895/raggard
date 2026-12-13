from pathlib import Path
import json
import subprocess

ROOT = Path('/tmp/raggard-pg-probe-17/test-audit')
WORKER = ROOT.parent / 'worker'
source = (WORKER / 'index.py').read_text()
tests = (WORKER / 'test_index.py').read_text()
variants = {
    'baseline': source,
    'allow_external_transitive_origin': source.replace("elif name=='urllib3' or name.startswith('urllib3.') or not path.is_relative_to(Path('/usr/lib/python3.12')):", "elif name=='urllib3' or name.startswith('urllib3.'):") ,
    'skip_site_transitive_digest': source.replace("                    checked_bytes(path,item['sha256'])", "                    pass  # audit mutant: omit imported site closure hash"),
    'accept_closed_socket': source.replace("self.probe_state=='ACTIVE' and args[0].fileno()>=0", "self.probe_state=='ACTIVE'"),
    'allow_bind_event': source.replace("            raise ValueError('Forbidden case action: socket.bind')", "            return  # audit mutant: do not deny actual bind"),
}
results = {}
for name, code in variants.items():
    if name != 'baseline':
        assert code != source, name
    directory = ROOT / name
    directory.mkdir(parents=True, exist_ok=True)
    (directory / 'index.py').write_text(code)
    (directory / 'test_index.py').write_text(tests)
    command = ['/usr/bin/python3.12', '-I', '-B', '-S', str(directory / 'test_index.py')]
    completed = subprocess.run(command, capture_output=True, text=True, timeout=30, env={'PATH':'/usr/bin:/bin','LANG':'C.UTF-8'})
    (directory / 'run.log').write_text(completed.stdout + completed.stderr)
    results[name] = {'returncode': completed.returncode, 'summary': completed.stderr[-250:], 'command': command}
(ROOT / 'mutation-results.json').write_text(json.dumps(results, indent=2) + '\n')
print(json.dumps(results, indent=2))
