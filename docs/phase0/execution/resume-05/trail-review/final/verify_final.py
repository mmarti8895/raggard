import csv
import hashlib
import json
from pathlib import Path
import subprocess

REPO=Path('/home/mars/Desktop/projects/raggard');ROOT=REPO/'docs/phase0/execution/resume-05';OUT=Path('/tmp/raggard-resume-05/trail-review/final')
def read(p):return json.loads(p.read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
r={'task':'RG-P0-RESUME-05-TRAIL-FINAL','main_files_modified_by_reviewer':False,'product_suites_rerun':False}
meta=read(ROOT/'transcript-review-input.json');trans=Path(meta['sanitized_path']);records=[json.loads(x) for x in trans.read_text().splitlines()]
r['transcript']={'sha256':sha(trans),'matches':sha(trans)==meta['sanitized_sha256'],'retained_records':sum('payload' in x for x in records),'omissions':sum('omitted' in x for x in records),'snapshot_at_utc':meta['snapshot_at_utc']}
r['decisions']=[{'line':n,'phase':row['phase'],'evidence':row['evidence'],'evidence_exists':(REPO/row['evidence']).is_file(),'evidence_sha256':sha(REPO/row['evidence'])} for n,row in enumerate(csv.DictReader((REPO/'docs/phase0/decisions.tsv').open(),delimiter='\t'),2) if n>=66]
r['integrations']={}
for name in ['native-advisory-integration.json','native-disposition-integration.json']:
 m=read(ROOT/name);r['integrations'][name]={'entries':len(m['entries']),'mismatches':[x['path'] for x in m['entries'] if sha(REPO/x['path'])!=x['sha256'] or (REPO/x['path']).stat().st_size!=x['bytes']]}
review=read(ROOT/'native-disposition-review/review.json');r['disposition_review']={'commands':review['commands'],'entries':len(review['entries']),'mismatches':[x['path'] for x in review['entries'] if sha(REPO/x['path'])!=x['sha256'] or (REPO/x['path']).stat().st_size!=x['bytes']],'candidate_executions':review['candidate_executions'],'fix_status':review['exact_artifact_fix_status'],'dependency_acceptance':review['dependency_acceptance']}
f=ROOT/'secret-scan/independent/final-documents';v=read(f/'verification.json');report=read(f/'report.json');entry=report['results'][0]
blob=subprocess.check_output(entry['evidence']['git_read_argv'],cwd=REPO)
r['final_secret_triage']={'counts':report['counts'],'coverage_accounting':report['coverage_accounting'],'record_count':len(report['results']),'verification_exit':v['exit_code'],'artifact_mismatches':[k for k,h in v['artifact_sha256'].items() if sha(f/k)!=h],'input_findings_match':sha(ROOT/'secret-scan/final-document-findings.json')==report['input_findings_sha256'],'input_run_match':sha(ROOT/'secret-scan/final-document-run.json')==report['input_run_sha256'],'candidate_document_matches':sha(REPO/entry['file'])==entry['file_sha256'],'historical_source_digest_matches':hashlib.sha256(blob).hexdigest()==entry['evidence']['subject_sha256'],'source_commit':entry['evidence']['subject_commit'],'candidate_kind':entry['evidence']['kind']}
r['final_verification']=read(ROOT/'final-verification.json');manifest=read(ROOT/'handoff-manifest.json')
r['initial_handoff_snapshot']={'entries':len(manifest['entries']),'hash_matches_verification_receipt':sha(ROOT/'handoff-manifest.json')==r['final_verification']['manifest_sha256'],'known_later_mutable_differences':[x['path'] for x in manifest['entries'] if not (REPO/x['path']).is_file() or sha(REPO/x['path'])!=x['sha256']],'scope':'Timestamped pre-report snapshot; lead will refresh after retaining this audit to avoid circular hashes.'}
r['handoff_state']=read(ROOT/'handoff-state.json');r['head']=subprocess.check_output(['git','rev-parse','HEAD'],cwd=REPO,text=True).strip();r['owned_process_receipt']=read(ROOT/'owned-process-check.json');r['billing']=read(ROOT/'billing-status.json')
backlog=read(REPO/'tasks/backlog.yaml');r['gate_states']=[{'id':x['id'],'status':x['status']} for x in backlog['tasks'] if x['id'] in ['RG-P0-DEPS','RG-P0-PLATFORM','RG-P0-RUNTIME','RG-GATE-IMPLEMENT']]
r['approved_artifact_changes']=subprocess.check_output(['git','diff','eeee78bf2d4572e906579b5812aab1f6ad3f0593','--name-only','--','PRD.md','docs/requirements/resource-integration/PRD.md','ARCHITECTURE.md','docs/traceability/RTM.md','tasks/dependencies.yaml'],cwd=REPO,text=True).splitlines()
(OUT/'final-verification-results.json').write_text(json.dumps(r,indent=2)+'\n')
print(json.dumps({'later_decision_rows':len(r['decisions']),'integrated_advisory_files':r['integrations']['native-advisory-integration.json']['entries'],'integrated_disposition_files':r['integrations']['native-disposition-integration.json']['entries'],'integration_mismatches':sum(len(x['mismatches']) for x in r['integrations'].values()),'review_receipt_mismatches':r['disposition_review']['mismatches'],'final_triage_verified':r['final_secret_triage']['historical_source_digest_matches'],'total_scoped_secret_occurrences':r['final_secret_triage']['coverage_accounting']['total_classified_occurrences_across_passes'],'initial_manifest_entries':r['initial_handoff_snapshot']['entries'],'initial_manifest_later_differences':r['initial_handoff_snapshot']['known_later_mutable_differences'],'approved_artifact_changes':r['approved_artifact_changes']},indent=2))
