import hashlib, importlib.util, json, sys
from pathlib import Path

root=Path('/tmp/raggard-pg-index-14/profile')
source=root/'index_profile.py'
assert hashlib.sha256(source.read_bytes()).hexdigest()=='c19f8cbf60ac14caa2ebece0930b14a40f6ee0c86a734c9133464849e358082d'
spec=importlib.util.spec_from_file_location('review_index_profile',source)
p=importlib.util.module_from_spec(spec); sys.modules[spec.name]=p; spec.loader.exec_module(p)
# Review-only location selection of the byte-identical frozen manifest. No bypass of its enforced hash.
p.MANIFEST=root/'postgresql-index-candidate.json'
assert not p.COMBINED_ROOT.exists() and not p.COMBINED_ROOT.is_symlink()
run=p.RUN_PARENT/'pgdg16-namespace-index13-review-inputs'
assert not run.exists()
p._run(run)
base,namespace,manifest,base_records,extension,payload,combined=p._inputs(run)
assert manifest['combined_tree_sha256']=='a970beaf96363cadaaf2ce15458cde792a3b4776eb682d8030826d3b9f1be6d3'
assert sum(r['type']!='directory' for r in combined.values())==2015
assert sum(r['type']=='directory' and n!='.' for n,r in combined.items())==211
assert not p.COMBINED_ROOT.exists() and not run.exists()
selected=[name for name in sys.modules if name.split('.')[0] in ('psycopg','psycopg_pool','langgraph','langchain_core','_virtualenv','sitecustomize','usercustomize')]
assert not selected
native=[line for line in Path('/proc/self/maps').read_text().splitlines() if 'libpq.so' in line or 'vector.so' in line]
assert not native
result={'status':'PASS','scope':'Data-only original namespace verification plus exact archive and tree-input verification; no prefix creation, activation, selected imports or candidate execution. Scratch manifest path supplied to reviewed module; its original hash verification remained enforced.',
 'combined_tree_sha256':manifest['combined_tree_sha256'],'base_non_directory':len([r for r in base_records.values() if r['type']!='directory']),
 'extension_non_directory':len([r for r in extension.values() if r['type']!='directory']),
 'combined_non_directory':2015,'combined_directories_excluding_root':211,'namespace_proof':base.namespace_proof,
 'combined_prefix_absent':True,'run_root_absent':True,'selected_modules':selected,'candidate_mappings':native}
Path('/tmp/raggard-pg-index-14/profile-review/input-verification.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps(result,indent=2))
