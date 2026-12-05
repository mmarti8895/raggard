import csv
import hashlib
import json
from pathlib import Path
import subprocess

REPO = Path('/home/mars/Desktop/projects/raggard')
ROOT = REPO / 'docs/phase0/execution/resume-05'
OUT = Path('/tmp/raggard-resume-05/trail-review')

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def read(path):
    return json.loads(path.read_text())

result = {'task': 'RG-P0-RESUME-05-TRAIL-REVIEW', 'source_changes': False}
info = read(ROOT / 'transcript-review-input.json')
transcript = Path(info['sanitized_path'])
records = [json.loads(line) for line in transcript.read_text().splitlines()]
result['transcript'] = {'sha256': sha(transcript), 'expected_sha256': info['sanitized_sha256'], 'matches': sha(transcript) == info['sanitized_sha256'], 'records': len(records), 'omitted_markers': sum('reason' in r and 'payload' not in r for r in records), 'opening_verification': info['opening_verified'], 'opening_verification_limit': 'Lead-provided exact-current-thread metadata; raw opening was deliberately not read by this reviewer.'}
excerpt_path = Path('/tmp/raggard-resume-05/host-skill-invocation-excerpt.json')
excerpt = read(excerpt_path)
proof = read(ROOT / 'host-invocation-proof.json')
message = excerpt['payload']['content'][0]['text']
result['host_skill'] = {'excerpt_sha256': sha(excerpt_path), 'role': excerpt['payload']['role'], 'timestamp': excerpt['timestamp'], 'source_record_line': excerpt['source_record_line'], 'delivered_characters': len(message), 'delivered_sha256': hashlib.sha256(message.encode()).hexdigest(), 'proof_hash_matches': hashlib.sha256(message.encode()).hexdigest() == proof['delivered_message_sha256'], 'actual_skill_tag': '<name>pstack:poteto-mode</name>' in message, 'instruction_markers': {k:k in message for k in proof['delivered_instruction_markers_present']}}
initial = subprocess.check_output(['git','show','eeee78bf2d4572e906579b5812aab1f6ad3f0593:docs/phase0/decisions.tsv'], cwd=REPO)
trail = REPO/'docs/phase0/decisions.tsv'
result['trail'] = {'initial_prefix_preserved': trail.read_bytes().startswith(initial), 'initial_lines': len(initial.splitlines()), 'reviewed_rows': []}
with trail.open() as stream:
    for number,row in enumerate(csv.DictReader(stream,delimiter='\t'),2):
        if row['ts'] >= '2026-12-05T04:15' and number <= 65:
            p = REPO/row['evidence']
            result['trail']['reviewed_rows'].append({'line':number,'phase':row['phase'],'evidence':row['evidence'],'exists':p.is_file(),'sha256':sha(p) if p.is_file() else None})
result['integration'] = {}
for unit in ['native','postgres','cache','oauth-issuer']:
    d=read(ROOT/unit/'integration.json')
    files=d.get('files',[])
    result['integration'][unit]={'files':len(files),'mismatches':[], 'prior_snapshots':[]}
    for record in files:
        p=REPO/record['destination']
        if not p.is_file() or sha(p)!=record['sha256']:
            result['integration'][unit]['mismatches'].append(record['destination'])
        if record.get('prior_snapshot'):
            p=REPO/record['prior_snapshot']
            result['integration'][unit]['prior_snapshots'].append({'path':record['prior_snapshot'],'matches':p.is_file() and sha(p)==record['prior_sha256']})
old=read(ROOT/'oauth-diagnostics/integration.json')
new=read(ROOT/'oauth-issuer/integration.json')
new_by_path={r['destination']:r for r in new['files']}
result['superseded_oauth_diagnostics']=[{'path':r['destination'],'old_hash_preserved_by_issuer_baseline':new_by_path[r['destination']].get('prior_sha256')==r['sha256']} for r in old['files']]
source_map=read(ROOT/'dependency-review/corrected/source-evidence-map.json')
result['postgres_independent_live_evidence']={}
for key in ['live_13_cases','live_interruption','live_interruption_evidence']:
    row=source_map[key]; path=Path(row['path']); copies=[]
    for candidate in ROOT.rglob('*'):
        if candidate.is_file() and candidate.stat().st_size==row['bytes'] and sha(candidate)==row['sha256']:
            copies.append(str(candidate.relative_to(REPO)))
    result['postgres_independent_live_evidence'][key]={'source_path':str(path),'expected_sha256':row['sha256'],'temporary_bytes_match':path.is_file() and sha(path)==row['sha256'],'repository_copies':copies}
inv=read(ROOT/'dependency-review/native-replay-01/inventory.json')
bom=read(ROOT/'sbom/python-evaluation.cdx.json')
secrets=read(ROOT/'secret-scan/independent/verification.json')
result['counts']={'native_archives_and_wheels':len(inv['artifacts']),'native_elf_members':len(inv['native_members']),'native_notices':len(inv['notices']),'native_unresolved':len(inv['unresolved']),'native_exit':inv['exit_code'],'sbom_components':len(bom['components']),'sbom_dependency_edges':sum(len(x.get('dependsOn',[])) for x in bom['dependencies']),'secret_occurrence_aggregate':secrets['aggregate_counts']}
auth=read(ROOT/'oauth-authorized-outcome.json')
result['oauth_receipt']={k:auth[k] for k in ['outcome','model_slug','cleanup','http_status','request_attempts','request_writes_completed','request_writes_uncertain','billing_verified','plan_only_operator_confirmed','paid_cost','elapsed_ms']}
result['billing']=read(ROOT/'billing-status.json')
result['head_observed']=subprocess.check_output(['git','rev-parse','HEAD'],cwd=REPO,text=True).strip()
(OUT/'probe-results.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps({'status':'completed','reviewed_decision_rows':len(result['trail']['reviewed_rows']),'integration_records_checked':sum(x['files'] for x in result['integration'].values()),'integration_hash_mismatches':sum(len(x['mismatches']) for x in result['integration'].values()),'host_skill_proof_matches':result['host_skill']['proof_hash_matches'],'postgres_live_repository_copy_counts':{k:len(v['repository_copies']) for k,v in result['postgres_independent_live_evidence'].items()},'output':str(OUT/'probe-results.json')},indent=2))
