import hashlib,json,re
from pathlib import Path
repo=Path('/home/mars/Desktop/projects/raggard')
base=repo/'docs/phase0/execution/postgres-credentials-18'
out=Path('/tmp/raggard-pg-credentials-18/security')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
receipts=json.loads((base/'native-receipt.json').read_text())
assert len(receipts)==50
for r in receipts:
 assert sha(Path(r['source']))==r['sha256']==sha(base/r['copy']),r
sources=json.loads((base/'source-receipt.json').read_text())
assert len(sources)==17
for name,digest in sources.items():
 assert sha(repo/name)==digest==sha(base/'final-source'/name),name
main=json.loads((base/'native/main/evidence.json').read_text())
term=json.loads((base/'native/term/result.json').read_text())
assert main['script_sha256']==sources['evaluation/dependencies/postgres_controls/qualify.py']==term['script_sha256']
assert main['status']=='setup_failure' and all(main['shutdown'].values())
assert sum(c['status']==c['expected'] for c in main['cases'])==12
assert [c['id'] for c in main['cases'] if c['status']!=c['expected']]==['stalled-managed']
for sub in ['main','term-cluster']:
 report=json.loads((base/'native'/sub/'evidence.json').read_text())
 for c in report['commands']:
  for stream in ('stdout','stderr'):
   assert sha(base/'native'/sub/c[stream])==c[stream+'_sha256']
assert term['passed'] is True and term['exit_code']==143 and term['signal_sent'] is True
assert not any(term[k] for k in ['pidfile_after_exit','socket_after_exit','owned_process_after_exit'])
historical=[]
for p in (base/'native/historical').glob('test_*.json'):
 d=json.loads(p.read_text());assert d['status']=='passed' and not d['audit_violations']
 assert all(d['source_hashes'][k]==sources['evaluation/dependencies/postgres_controls/'+k] for k in d['source_hashes'])
 events=[v for k,v in d.items() if k in ('audit_allowed','audit_events','allowed_events')]
 historical.append({'case':d['case'],'status':d['status'],'phase':d['phase'],'audit_violations':d['audit_violations']})
assert len(historical)==6
regressions=[]
for p in sorted((base/'regression').glob('*.log')):
 text=p.read_text();counts=re.findall(r'Ran (\d+) tests? in ',text)
 assert len(counts)==1 and '\nOK\n' in text,p
 regressions.append({'log':p.name,'count':int(counts[0]),'sha256':sha(p)})
assert sum(r['count'] for r in regressions)==167
result={'task':'RG-P0-PG-CREDENTIALS-18','audit_status':'passed_for_receipt_integrity_not_acceptance','native_copies_checked':len(receipts),'current_and_snapshot_sources_checked':len(sources),'source_sha256':main['script_sha256'],'regressions':regressions,'historical':historical,'candidate_status':'setup_failure','candidate_matched_cases':12,'candidate_total_cases':13,'managed_child':next(c for c in main['cases'] if c['id']=='stalled-managed'),'normal_shutdown':main['shutdown'],'sigterm':{'passed':term['passed'],'child_exit_code':term['exit_code'],'shutdown':term['reported_shutdown']},'sigint':'Not run after failure (lead report); no result claimed.','evidenced_cause':'Supervisor killed the managed child at the unchanged 3-second total-process deadline before explicit_close/error_propagated. The exact distribution of elapsed time across startup/provenance/activation and managed close is not measured.','code_facts':['qualify.py process() starts its monotonic deadline before Popen; no readiness handshake resets it.','stalled_child() repeats verify_profile then activate_profile and client identity before listener/pool operations.','Managed snapshot has cancelling=0/done=false at the scheduled snapshot; this is not a later terminal observation.','Existing managed close timeout=0.5 is within the same outer 3-second deadline; later asyncio.run teardown also lies within it.'],'hypotheses_not_findings':['Repeated provenance consumes most deadline margin.','Host scheduling/load variability affected available margin.','Explicit synthetic password altered startup timing.','Pool close or loop teardown did not finish in remaining time.'],'acceptance':'Credential correction and pins remain reviewed; Credentials18 completion and full dependency acceptance are withheld because the managed case failed and SIGINT remains unexecuted. Successful SIGTERM and historical results cannot substitute for the failed normal case.','recommended_next_step':{'now':'Preserve the failed run, retain current guards/deadlines, and perform read-only comparison against Startup06 stage diagnostics and current pinned close implementation.','separate_diagnostic_task':'Design and independently review a scratch observer with monotonic stage markers around verify_profile, activate_profile/client identity, accepted_startup/main_error, close begin/end, and loop teardown. First validate observer ordering and fail-closed behavior using stdlib fakes.','execution_constraint':'No automatic retry or native execution by this audit. Any subsequently reviewed diagnostic run must preserve exact artifacts, source binding, 3-second supervisory limit and owned cleanup; treat timing as diagnostic evidence, not qualification success.','decision_after_evidence':'Only consider optimization or a separately reviewed timing contract after stage evidence; never remove proof checks or silently widen a gate.'},'reviewer_actions':'Read-only receipt/source/package-code inspection and hash/assertion audit; no native execution, credential access, source edits, retries or changed limits.'}
(out/'actual-review.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps({k:result[k] for k in ['audit_status','native_copies_checked','current_and_snapshot_sources_checked','candidate_status','candidate_matched_cases','acceptance']},indent=2))
