"""Offline review of inert retained evidence; never imports or loads sqlite-vec."""
from pathlib import Path
import hashlib,json,zipfile,tarfile,email.parser
root=Path('/home/mars/Desktop/projects/raggard')
out=Path('/tmp/raggard-sqlite-notice-04/analysis')
base=root/'docs/phase0/dependency-results/sqlite-vec-license'
w=Path('/tmp/raggard-sqlite-notice-04/verification/artifacts/wheels/sqlite_vec-0.1.9-py3-none-manylinux_2_17_x86_64.manylinux2014_x86_64.manylinux1_x86_64.whl')
hashof=lambda b:hashlib.sha256(b).hexdigest()
paths=[root/'AGENTS.md',root/'docs/phase0/execution/architecture-approval.json',root/'openspec/changes/rg-p0-deps/tasks.md',root/'docs/phase0/dependency-results/wheel-artifacts/python-artifact-inventory.json',root/'docs/phase0/execution/resume-05/native/run-03/inventory.json']
paths += [base/p for p in ['REPORT.md','source-evidence.json','sqlite-vec-license-evidence.json','tag-ref.json','commit.json','resolved-source-tree.json','release.json','sqlite-dist-manifest.json','sqlite-vec-pypi-metadata.json','sqlite-vec-0.1.9-loadable-linux-x86_64.tar.gz']]
sources=json.loads((base/'source-evidence.json').read_text())['files']
tree=json.loads((base/'resolved-source-tree.json').read_text())
assert tree['truncated'] is False
entries={e['path']:e for e in tree['tree']}
checks=[]
for s in sources:
 p=base/s['local_path'];b=p.read_bytes();paths.append(p)
 assert hashof(b)==s['sha256'] and len(b)==s['bytes']
 assert hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()==s['git_blob_sha1']==entries[s['source_path']]['sha']
 checks.append({'path':str(p.relative_to(root)),'sha256':hashof(b),'git_blob_sha1':s['git_blob_sha1'],'status':'PASS'})
assert tree['sha']=='4158801ed18d6b5f36b82661d391b1ce92208ccb'
wb=w.read_bytes();assert hashof(wb)=='1515727990b49e79bcaf75fdee2ffc7d461f8b66905013231251f1c8938e7786';paths.append(w)
with zipfile.ZipFile(w) as z:
 members=z.namelist();native=z.read('sqlite_vec/vec0.so');init=z.read('sqlite_vec/__init__.py');metadata=z.read('sqlite_vec-0.1.9.dist-info/METADATA')
 assert not any(x for x in members if any(word in x.lower() for word in ['license','notice','copying']))
helper=(base/'source/extra_init.py').read_bytes();assert init.endswith(helper)
prefix=init[:-len(helper)]
with tarfile.open(base/'sqlite-vec-0.1.9-loadable-linux-x86_64.tar.gz','r:gz') as tar:
 members_archive=tar.getmembers();assert len(members_archive)==1 and members_archive[0].isfile();assert tar.extractfile(members_archive[0]).read()==native
manifest=json.loads((base/'sqlite-dist-manifest.json').read_text())
release_match=[a for a in manifest['artifacts'] if a['name']==w.name]
assert len(release_match)==1 and release_match[0]['checksum_sha256']==hashof(wb) and release_match[0]['size']==len(wb)
assert hashof(native)=='5923730861b86c707cca5602b5f91092f9e52a46706dbc6e269fd4bb9c4498e8'
meta=email.parser.BytesParser().parsebytes(metadata)
notice_entries=[e['path'] for e in tree['tree'] if any(x in e['path'].split('/')[-1].lower() for x in ['notice','copying'])]
readme=(base/'source/README.md').read_text()
assert not any(x in readme.lower() for x in ['license','licence'])
native_inv=json.loads((root/'docs/phase0/execution/resume-05/native/run-03/inventory.json').read_text())
records=[x for x in native_inv['native_members'] if x.get('artifact')=='pkg:pypi/sqlite-vec@0.1.9']
assert len(records)==1 and records[0]['sha256']==hashof(native)
result={
 'task_id':'RG-P0-DEPS-SQLITE-NOTICE-04','openspec_task':'2.3','scope':'Independent offline technical license/notice assessment; no legal/distribution approval or task completion',
 'wheel':{'filename':w.name,'sha256':hashof(wb),'bytes':len(wb),'members':members,'embedded_notice_files':[],'metadata_license':meta.get('License'),'metadata_license_expression':meta.get('License-Expression'),'metadata_license_file':meta.get_all('License-File')},
 'source':{'commit':'e9f598abfa0c06b328d8fe5da9c3760cce74be10','tree':tree['sha'],'verified_files':checks,'readme_license_choice_statement_found':False,'notice_or_copying_paths_in_nontruncated_retained_tree':notice_entries,'license_choice':'unresolved; comma-separated declaration and two files do not establish OR versus AND or exact generated-component scope'},
 'correspondence':{'wheel_release_manifest_match':True,'native_archive_payload_byte_equal':True,'native_sha256':hashof(native),'helper_exact_suffix':True,'generated_prefix_bytes':len(prefix),'generated_prefix_sha256':hashof(prefix),'generated_prefix_source_independently_reproduced':False,'build_tool_version':manifest['build_info'].get('sqlite_dist_version'),'signed_publisher_attestation_verified':False,'reproducible_native_build':False},
 'native_inventory':records[0],
 'recommendation':{'state':'proposed_notice_bundle_pending_owner_decision_and_closure','do_not_repack_original_wheel':True,'preserve_both_license_texts':True,'license_expression_not_assigned':True,'proposed_delivery':'Ship reviewed complete texts and a component attribution/provenance index with every distributable that includes this wheel or installed content. Validate the final installed/container/archive path and recipient accessibility; a repository-only evidence directory or URL is insufficient as the sole proposed delivery.','bundle_entries':['licenses/sqlite-vec-0.1.9/LICENSE-MIT','licenses/sqlite-vec-0.1.9/LICENSE-APACHE','THIRD_PARTY_NOTICES.sqlite-vec.txt','component-provenance.json'],'owner_decisions':['Product distribution mode and product license compatibility','License expression/election and scope, including generated Python prefix','Whether proposed supplemental notice packaging resolves the exact wheel notice deficiency','Acceptance of independently completed native/static/vendored obligation closure and any exact-platform distribution requirements']},
 'license_text_conditions_for_review':[
 {'source':'source/LICENSE-MIT','clause':'copyright/permission condition','condition':'Retain the Alex Garcia copyright and full permission notice in all copies or substantial portions; proposed bundle retains the entire exact text including warranty/liability disclaimer.'},
 {'source':'source/LICENSE-APACHE','clause':'4(a)','condition':'If distributed on Apache terms, supply recipients a copy of this license.'},
 {'source':'source/LICENSE-APACHE','clause':'4(b)','condition':'If files are modified, mark the changed files prominently. No modification to this exact wheel is proposed.'},
 {'source':'source/LICENSE-APACHE','clause':'4(c)','condition':'For distributed source-form derivative works, retain applicable copyright, patent, trademark and attribution notices.'},
 {'source':'source/LICENSE-APACHE','clause':'4(d)','condition':'If the Work includes a NOTICE file, preserve its applicable attribution notices through an allowed readable delivery location. None is observed in this retained source tree or exact wheel; this does not close generated/vendor/native NOTICE scope.'},
 {'source':'source/LICENSE-APACHE','clause':'3, 6, 7-9','condition':'Preserve the complete text including patent-license/termination conditions, limited trademark permission, warranty/liability terms and optional warranty responsibilities. Attribution must not imply endorsement or alter license terms.'}],
 'outstanding_evidence':['Exact generated-prefix source/license scope and sqlite-dist generation provenance','Static/vendored native component and notice closure; readelf dynamic NEEDED is not a source inventory','Chosen target distribution and shipped host/runtime dependency obligations; ldconfig candidates are not observed linkage','Review final delivery bundle/installed locations and preserve unchanged artifact inventory missing-notice finding until explicit disposition'],
 'approval':{'architecture_approval_excludes_distribution_license_decisions':True,'distribution_approved':False,'legal_approved':False,'task_2_3_complete':False,'native_2_4_complete':False},
 'activity':{'network_requests':0,'candidate_code_executed':False,'repository_modified':False,'output_only':str(out)}
}
(out/'assessment.json').write_text(json.dumps(result,indent=2)+'\n')
(out/'source-hashes.json').write_text(json.dumps({str(p.relative_to(root)) if p.is_relative_to(root) else str(p):hashof(p.read_bytes()) for p in paths},indent=2)+'\n')
# Proposed supplemental files, not an accepted/repacked distribution.
bundle=out/'proposed-notice-bundle';license_dir=bundle/'licenses/sqlite-vec-0.1.9';license_dir.mkdir(parents=True,exist_ok=True)
for name in ['LICENSE-MIT','LICENSE-APACHE']:(license_dir/name).write_bytes((base/'source'/name).read_bytes())
(bundle/'component-provenance.json').write_text(json.dumps({'status':'proposal_only_not_distribution_approval','component':result['wheel'],'source':result['source'],'correspondence':result['correspondence'],'unresolved':result['outstanding_evidence']},indent=2)+'\n')
(bundle/'THIRD_PARTY_NOTICES.sqlite-vec.txt').write_text('PROPOSED SUPPLEMENTAL COMPONENT NOTICE — PENDING OWNER REVIEW\n\nsqlite-vec 0.1.9\nCopyright (c) 2024 Alex Garcia\nUpstream: https://github.com/asg017/sqlite-vec\nSource commit: e9f598abfa0c06b328d8fe5da9c3760cce74be10\nOriginal wheel SHA-256: '+hashof(wb)+'\n\nThe original wheel is unchanged. Exact retained source license texts accompany\nthis proposal under licenses/sqlite-vec-0.1.9/LICENSE-MIT and LICENSE-APACHE.\nThe wheel metadata declares: MIT License, Apache License, Version 2.0.\nThis proposal does not choose an OR/AND expression, relicense the component,\nor assert that generated wrapper or native dependency obligations are closed.\nIt is a Raggard supplemental index, not a recovered upstream NOTICE file.\nDo not distribute this draft as a substitute for the pending owner decision.\n')
(out/'verification.json').write_text(json.dumps({'status':'PASS','source_files_hashed_and_blob_verified':5,'exact_wheel_digest_verified':True,'wheel_native_equals_release_archive':True,'helper_suffix_verified':True,'no_candidate_execution':True,'notice_and_distribution_resolution':'BLOCKED_pending_owner_and_evidence'},indent=2)+'\n')
print(json.dumps({'source_file_count':5,'wheel_sha256':hashof(wb),'generated_prefix_bytes':len(prefix),'native_needed':records[0]['needed'],'source_notice_paths':notice_entries,'assessment_status':'proposal_not_approval'}))
