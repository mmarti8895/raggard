"""Compare extracted package EVR predicates locally; never claim a full OVAL scan."""
from pathlib import Path
import collections,hashlib,json,re,subprocess,xml.etree.ElementTree as ET
ROOT=Path(__file__).resolve().parent
scope=json.loads((ROOT/'inventory-scope.json').read_text())
extracted=json.loads((ROOT/'selected-predicates.json').read_text())
cache={};commands=[];table=[]
for package in scope['packages']:
 row={**package,'findings':[]}
 if package['mapping']!='ubuntu_source_version_identity':
  row['disposition']='unsupported_distribution_build';table.append(row);continue
 for evidence in extracted['rows']:
  if package['binary'].split(':')[0] not in evidence['predicate']['packages']:continue
  comment=evidence['criterion'].get('comment','')
  if not comment.startswith(package['source']+' source package in noble, '):continue
  cve=next((r['ref_id'] for r in evidence['references'] if r.get('source')=='CVE'),None)
  detail={'cve':cve,'url':'https://ubuntu.com/security/'+cve,'severity':evidence['severity'],'definition_id':evidence['definition_id'],'test_id':evidence['criterion']['test_ref'],'criterion_comment':comment}
  states=evidence['predicate']['states']
  xml=evidence['definition_xml']
  if 'negate="true"' in xml:
   detail['disposition']='unsupported_negation'
  elif not states:
   detail['disposition']='unresolved_no_fixed_version_predicate'
  elif len(states)!=1 or len(states[0]['children'])!=1:
   detail['disposition']='unsupported_state_shape'
  else:
   evr=states[0]['children'][0]
   if evr['tag']!='evr' or evr['attrs']!={'datatype':'debian_evr_string','operation':'less than'}:
    detail['disposition']='unsupported_version_semantics'
   else:
    version=package['binary_version'];fixed=evr['text']
    if not all(re.fullmatch(r'[0-9][A-Za-z0-9.+:~_-]{0,200}',v) for v in (version,fixed)):raise RuntimeError('invalid version input')
    key=(version,fixed)
    if key not in cache:
     cmd=['/usr/bin/dpkg','--compare-versions',version,'lt',fixed]
     r=subprocess.run(cmd,capture_output=True,text=True,timeout=5,env={'PATH':'/usr/bin:/bin','LANG':'C','LC_ALL':'C'})
     commands.append({'argv':cmd,'exit_code':r.returncode,'stdout':r.stdout,'stderr':r.stderr,'timeout_seconds':5})
     if r.returncode not in (0,1):raise RuntimeError('dpkg version comparison failed')
     cache[key]=r.returncode
    detail.update(fixed_version=fixed,comparison_exit_code=cache[key],disposition='below_fixed_version' if cache[key]==0 else 'fixed_boundary_satisfied')
  row['findings'].append(detail)
 row['disposition']='selected_binary_predicates_compared' if row['findings'] else 'no_selected_binary_predicate_in_snapshot'
 table.append(row)
result={'task':'RG-P0-DEPS-NATIVE-ADVISORIES-05','claim':'Conditional Ubuntu package-identity predicates only, not full OVAL/system/runtime evaluation.','snapshot_generator':extracted['generator'],'source_url':'https://security-metadata.canonical.com/oval/com.ubuntu.noble.cve.oval.xml.bz2','feed_sha256':hashlib.sha256((ROOT/'raw/noble.cve.oval.xml.bz2').read_bytes()).hexdigest(),'packages':table}
(ROOT/'package-advisories.json').write_text(json.dumps(result,indent=2)+'\n')
(ROOT/'version-comparisons.json').write_text(json.dumps({'dpkg_sha256':hashlib.sha256(Path('/usr/bin/dpkg').read_bytes()).hexdigest(),'commands':commands},indent=2)+'\n')
summary={}
for p in table:
 key=(p['source'],p['source_version'],p['scope'])
 g=summary.setdefault(key,{'binaries':set(),'findings':{}});g['binaries'].add(p['binary'])
 for f in p['findings']:g['findings'][(f['cve'],f['disposition'])]=f
for (name,version,kind),g in sorted(summary.items()):
 print(name,version,kind,'binaries',len(g['binaries']),dict(collections.Counter(d for c,d in g['findings'])))
 print(' below-fixed',[(f['cve'],f['severity'],f.get('fixed_version')) for f in g['findings'].values() if f['disposition']=='below_fixed_version'])
 print(' unresolved-high',[(f['cve'],f['severity']) for f in g['findings'].values() if f['disposition'].startswith('unresolved') and f['severity'] in ('High','Critical')])
print('commands',len(commands))
