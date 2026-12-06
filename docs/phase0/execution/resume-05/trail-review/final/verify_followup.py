import csv
import hashlib
import json
from pathlib import Path
import subprocess

REPO=Path('/home/mars/Desktop/projects/raggard')
ROOT=REPO/'docs/phase0/execution/resume-05'
OUT=Path('/tmp/raggard-resume-05/trail-review/final')
def read(path):return json.loads(path.read_text())
def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()

result={'task':'RG-P0-RESUME-05-TRAIL-FINAL','verdict':'pending_final_integration_notice','product_test_suites_rerun':False,'main_files_modified_by_reviewer':False}
meta=read(ROOT/'transcript-review-input.json');t=Path(meta['sanitized_path']);rows=[json.loads(line) for line in t.read_text().splitlines()]
omitted=sum('omitted' in r or ('reason' in r and 'payload' not in r) for r in rows)
result['transcript']={'snapshot':meta['snapshot_at_utc'],'sha256':sha(t),'expected_hash_match':sha(t)==meta['sanitized_sha256'],'retained_records':len(rows)-omitted,'omissions':omitted,'metadata_counts_match':len(rows)-omitted==meta['kept_records'] and omitted==meta['sensitive_flow_records_omitted']}
result['decisions']=[]
for n,row in enumerate(csv.DictReader((REPO/'docs/phase0/decisions.tsv').open(),delimiter='\t'),2):
 if n>=66:
  p=REPO/row['evidence'];result['decisions'].append({'line':n,'phase':row['phase'],'evidence':row['evidence'],'exists':p.is_file(),'sha256':sha(p) if p.is_file() else None})
checkpoint=read(ROOT/'trail-review/checkpoint/retention.json')
result['checkpoint_retention']={'files':len(checkpoint['entries']),'mismatches':[r['destination'] for r in checkpoint['entries'] if sha(REPO/r['destination'])!=r['sha256']]}
ret=read(ROOT/'review-live-evidence-retention.json')
result['live_retention']={'files':len(ret['files']),'sha256':sha(ROOT/'review-live-evidence-retention.json'),'mismatches':[r['retained'] for r in ret['files'] if sha(REPO/r['retained'])!=r['sha256'] or (REPO/r['retained']).stat().st_size!=r['bytes']]}
new=ROOT/'secret-scan/independent/new-history';ver=read(new/'verification.json');report=read(new/'report.json')
result['new_history']={'report_records':len(report['results']),'counts':report['counts'],'coverage_accounting':report['coverage_accounting'],'range':[report['from_head'],report['to_head']],'artifact_count':len(ver['artifact_sha256']),'artifact_mismatches':[k for k,h in ver['artifact_sha256'].items() if sha(new/k)!=h],'input_findings_match':sha(ROOT/'secret-scan/new-history-findings.json')==report['input_findings_sha256'],'input_run_match':sha(ROOT/'secret-scan/new-history-run.json')==report['input_run_sha256'],'retention_map_match':sha(ROOT/'review-live-evidence-retention.json')==report['retention_mapping_sha256'],'retained_scan_inputs':[]}
for name in ['dependency-live','cache-live']:
 d=read(new/(name+'-run.json'));base=REPO/d['scope'];findings=read(new/(name+'-findings.json'))
 result['new_history']['retained_scan_inputs'].append({'name':name,'files':len(d['files_sha256']),'exit_code':d['exit_code'],'candidates':len(findings),'mismatches':[k for k,h in d['files_sha256'].items() if sha(base/k)!=h]})
result['head']=subprocess.check_output(['git','rev-parse','HEAD'],cwd=REPO,text=True).strip()
result['external_head_record']=read(ROOT/'external-head-change.json')
result['approved_artifact_changes']=subprocess.check_output(['git','diff','eeee78bf2d4572e906579b5812aab1f6ad3f0593','--name-only','--','PRD.md','docs/requirements/resource-integration/PRD.md','ARCHITECTURE.md','docs/traceability/RTM.md','tasks/dependencies.yaml'],cwd=REPO,text=True).splitlines()
backlog=read(REPO/'tasks/backlog.yaml');tasks=backlog['tasks']
result['backlog_task_count']=len(tasks)
result['gate_states']=[{k:r[k] for k in ['id','status','verification_status'] if k in r} for r in tasks if r['id'] in ['RG-P0-DEPS','RG-P0-PLATFORM','RG-P0-RUNTIME','RG-GATE-IMPLEMENT']]
result['billing']=read(ROOT/'billing-status.json');auth=read(ROOT/'oauth-authorized-outcome.json')
result['authorization']={k:auth[k] for k in ['outcome','cleanup','model_slug','request_attempts','billing_verified','plan_only_operator_confirmed']}
result['owned_process_receipt']=read(ROOT/'owned-process-check.json')
(OUT/'preliminary-verification.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps({'status':'preliminary_checks_recorded','decisions':len(result['decisions']),'transcript_hash_match':result['transcript']['expected_hash_match'],'transcript_count_match':result['transcript']['metadata_counts_match'],'checkpoint_files':result['checkpoint_retention']['files'],'retained_live_files':result['live_retention']['files'],'new_secret_occurrences':result['new_history']['report_records'],'new_history_artifact_mismatches':result['new_history']['artifact_mismatches'],'approved_artifact_changes':result['approved_artifact_changes'],'final_verdict':'awaiting_lead_integration_notice'},indent=2))
