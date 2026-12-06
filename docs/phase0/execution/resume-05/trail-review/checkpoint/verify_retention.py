import json,hashlib,pathlib
repo=pathlib.Path('/home/mars/Desktop/projects/raggard')
root=repo/'docs/phase0/execution/resume-05'
p=root/'review-live-evidence-retention.json'
d=json.loads(p.read_text())
r={'retention_map_sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'files_checked':len(d['files']),'mismatches':[],'closed_finding':'TRAIL-01','receipt_mapping':{}}
for x in d['files']:
 path=repo/x['retained']; original=pathlib.Path(x['original'])
 if not path.is_file() or path.is_symlink() or len(path.read_bytes())!=x['bytes'] or hashlib.sha256(path.read_bytes()).hexdigest()!=x['sha256'] or original.read_bytes()!=path.read_bytes():r['mismatches'].append(x['retained'])
m=json.loads((root/'dependency-review/corrected/source-evidence-map.json').read_text());by_original={x['original']:x for x in d['files']}
for k in ['live_13_cases','live_interruption','live_interruption_evidence']:
 entry=m[k]; retained=by_original.get(entry['path']);r['receipt_mapping'][k]={'retained':retained['retained'] if retained else None,'exact_original_hash':bool(retained and retained['sha256']==entry['sha256'])}
r['closed']=not r['mismatches'] and all(x['exact_original_hash'] for x in r['receipt_mapping'].values())
(pathlib.Path('/tmp/raggard-resume-05/trail-review')/'retention-verification.json').write_text(json.dumps(r,indent=2)+'\n')
print(json.dumps(r,indent=2))
