"""Read-only research extraction of selected package predicates, not an OVAL engine."""
from pathlib import Path
import collections,json,xml.etree.ElementTree as ET
ROOT=Path(__file__).resolve().parent;XML=ROOT/'raw/noble.cve.oval.xml'
scope=json.loads((ROOT/'inventory-scope.json').read_text())
wanted={p['binary'].split(':')[0] for p in scope['packages'] if p['mapping']=='ubuntu_source_version_identity'}
def local(e):return e.tag.split('}')[-1]
def record(e):return {'tag':local(e),'attrs':e.attrib,'text':e.text or '', 'children':[record(c) for c in e]}
variables={};objects={};tests={};states={};generator=None
for event,e in ET.iterparse(XML,events=('end',)):
 tag=local(e)
 if tag=='constant_variable':
  values=[c.text for c in e if local(c)=='value']
  if wanted.intersection(values):variables[e.attrib['id']]={'packages':values,'raw':ET.tostring(e,encoding='unicode')}
 elif tag=='dpkginfo_object':objects[e.attrib['id']]=record(e)
 elif tag=='dpkginfo_test':tests[e.attrib['id']]=record(e)
 elif tag=='dpkginfo_state':states[e.attrib['id']]=record(e)
 elif tag=='generator':generator=record(e)
 if tag in ('definition','dpkginfo_object','dpkginfo_test','dpkginfo_state','constant_variable'):e.clear()
selected={}
for test_id,test in tests.items():
 obj_refs=[c['attrs'].get('object_ref') for c in test['children'] if c['tag']=='object']
 if len(obj_refs)!=1:continue
 obj=objects[obj_refs[0]];names=[c for c in obj['children'] if c['tag']=='name']
 if len(names)!=1:continue
 var=variables.get(names[0]['attrs'].get('var_ref'))
 if not var:continue
 selected[test_id]={'packages':sorted(wanted.intersection(var['packages'])),'test':test,'object':obj,'variable':var,'states':[states[c['attrs']['state_ref']] for c in test['children'] if c['tag']=='state']}
rows=[]
for event,e in ET.iterparse(XML,events=('end',)):
 if local(e)=='definition':
  relevant=[c for c in e.iter() if local(c)=='criterion' and c.attrib.get('test_ref') in selected]
  if relevant:
   metadata=next(c for c in e if local(c)=='metadata')
   title=next((c.text for c in metadata if local(c)=='title'),None)
   references=[c.attrib for c in metadata if local(c)=='reference']
   severity=next((c.text for c in metadata.iter() if local(c)=='severity'),None)
   for criterion in relevant:
    rows.append({'definition_id':e.attrib['id'],'title':title,'severity':severity,'references':references,'criterion':criterion.attrib,'predicate':selected[criterion.attrib['test_ref']], 'definition_xml':ET.tostring(e,encoding='unicode')})
  e.clear()
output={'scope':'Selected package predicates only. No complete OVAL evaluation, OS applicability or runtime reachability assertion.','generator':generator,'definitions_with_selected_tests':len({r['definition_id'] for r in rows}),'rows':rows}
(ROOT/'selected-predicates.json').write_text(json.dumps(output,indent=2)+'\n')
print('rows',len(rows),'definitions',output['definitions_with_selected_tests'],'selected_tests',len(selected))
print('state_shapes',collections.Counter(tuple((c['tag'],tuple(c['attrs'].items())) for s in row['predicate']['states'] for c in s['children']) for row in rows))
print('criteria comments',*sorted({r['criterion'].get('comment','') for r in rows if 'postgresql-16' in r['criterion'].get('comment','')}),sep='\n')
