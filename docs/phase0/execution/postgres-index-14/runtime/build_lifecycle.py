from pathlib import Path
source=Path('/home/mars/Desktop/projects/raggard/evaluation/dependencies/postgres_controls/namespace.py').read_text()
text=source[source.index('def qualify(run):'):source.index('\ndef main():')]
text=text.replace('def qualify(run):\n    verified, pg = verify_namespace(run)',"def qualify(run_root, rendezvous=False):\n    entry_path=Path(__file__).absolute()\n    entry_baseline=hashlib.sha256(checked_bytes(entry_path)).hexdigest()\n    verified, ns, profile = verify_entry(run_root)\n    run=verified.base.run")
text=text.replace('activate(verified)','activate_client(verified, ns)').replace('verified.native.inputs.native_root','verified.combined_root').replace('pg.native_environment(verified.native)','profile.index_native_environment(verified)').replace('verified.namespace_proof','verified.base.namespace_proof').replace("'RG-P0-PG-NAMESPACE-12'","'RG-P0-PG-INDEX-14'").replace("'dependency_acceptance': 'withheld'","'dependency_acceptance': 'withheld', 'functional_index_acceptance':'withheld', 'entry_observed_sha256':entry_baseline, 'combined_tree_digest':verified.combined_tree_digest")
text=text.replace('server_identity(verified, binding)','server_identity(verified, ns, binding)')
text=text.replace("command = limits + [HOST, '-I', '-B', '-S', str(Path(__file__).resolve()), '--run', str(run.root), '--matrix-child']", "checked_bytes(entry_path, entry_baseline)\n        command = limits + [HOST, '-I', '-B', '-S', str(entry_path), '--run', str(run.root), '--case-child']\n        if rendezvous: command.append('--signal-rendezvous')")
text=text.replace("line.removeprefix('RESULT_JSON ')","line.removeprefix('INDEX_RESULT_JSON ')").replace("line.startswith('RESULT_JSON ')","line.startswith('INDEX_RESULT_JSON ')")
text=text.replace('accept_result(results[0])','accept_observations(results[0])').replace("report['status'] = 'passed'","report['status'] = 'observations_complete_with_dependency_finding'").replace("report['status'] == 'passed'","report['status'] == 'observations_complete_with_dependency_finding'")
text=text.replace('except RunInterrupted as exc:', 'except ns.RunInterrupted as exc:')
# All helper references resolve through the checked namespace module handle.
import re
for name in ('safe_path','resource_limits','supervise','successful_command','inspect_postmaster','write_json','process_start','file_bytes','reconcile_startup','group_exists','owned_processes'):
    text=re.sub(r'(?<![\w.])'+name+r'\(', 'ns.'+name+'(',text)
text=text.replace('OUTPUT_LIMIT','ns.OUTPUT_LIMIT')
text=text.replace('signal.signal(s, interrupt)', 'signal.signal(s, ns.interrupt)')
# Strict cleanup includes completed child groups on every path.
text=text.replace("'command_cleanup_errors_absent': not any('cleanup_error' in c for c in report['commands']),", "'command_cleanup_errors_absent': not any('cleanup_error' in c for c in report['commands']),\n                        'case_groups_absent': not any(c.get('process_group_alive') for c in report['commands'] if c['stdout']=='matrix.stdout'),")
with Path('/tmp/raggard-pg-index-14/runtime/index.py').open('a') as f:f.write('\n\n'+text)
