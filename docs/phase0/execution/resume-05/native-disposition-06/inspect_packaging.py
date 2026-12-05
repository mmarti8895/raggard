"""Bounded metadata/source patch reading only; does not apply patches or run rules."""
from pathlib import Path,PurePosixPath
from html.parser import HTMLParser
import hashlib,json,re,tarfile,difflib
ROOT=Path(__file__).resolve().parent
sha=lambda b:hashlib.sha256(b).hexdigest()
dsc=(ROOT/'raw/postgresql-16.dsc').read_bytes();text=dsc.decode()
block=text.split('Checksums-Sha256:\n',1)[1].split('\nFiles:',1)[0]
checksums={name:{'sha256':digest,'bytes':int(size)} for digest,size,name in re.findall(r'^ ([0-9a-f]{64}) (\d+) (\S+)$',block,re.M)}
name='postgresql-16_16.15-0ubuntu0.24.04.1.debian.tar.xz';data=(ROOT/'raw/debian.tar.xz').read_bytes()
if sha(data)!=checksums[name]['sha256'] or len(data)!=checksums[name]['bytes']:raise SystemExit('source archive does not match descriptor')
records=[];total=count=0
with tarfile.open(ROOT/'raw/debian.tar.xz',mode='r|xz') as tar:
 for m in tar:
  count+=1;total+=m.size;p=PurePosixPath(m.name)
  if count>10000 or total>128*1024*1024 or p.is_absolute() or '..' in p.parts:raise SystemExit('archive bounds/path failure')
  if m.name in ['debian/changelog','debian/rules','debian/source/format'] or m.name.startswith('debian/patches/'):
   if not m.isfile():continue
   if m.size>8*1024*1024:raise SystemExit('member bound failure')
   raw=tar.extractfile(m).read(8*1024*1024+1)
   if len(raw)!=m.size:raise SystemExit('member size mismatch')
   records.append({'member':m.name,'bytes':len(raw),'sha256':sha(raw),'text':raw.decode('utf-8')})
byname={r['member']:r for r in records}
series=[s.strip() for s in byname['debian/patches/series']['text'].splitlines() if s.strip() and not s.startswith('#')]
if not all('debian/patches/'+s in byname for s in series):raise SystemExit('missing listed patch')
changelog=byname['debian/changelog']['text'];entry=changelog.split('\npostgresql-16 (',1)[0]
(ROOT/'source-changelog-first-entry.txt').write_text(entry+'\n')
client=(ROOT/'raw/retained-libpq5-changelog.Debian').read_bytes()
pattern='CVE-2026-6460|type confusion|16\\.16'
hits=[{'member':r['member'],'matching_lines':[{'line':i,'text':line} for i,line in enumerate(r['text'].splitlines(),1) if re.search(pattern,line,re.I)]} for r in records]
hits=[r for r in hits if r['matching_lines']]
client_entry=client.decode().split('\npostgresql-16 (',1)[0]
entry_diff='\n'.join(difflib.unified_diff(entry.splitlines(),client_entry.splitlines(),fromfile='source-first-entry',tofile='retained-first-entry',n=2))+'\n'
(ROOT/'changelog-first-entry.diff').write_text(entry_diff)
result={'source_first_entry_sha256':sha(entry.encode()),'retained_first_entry_sha256':sha(client_entry.encode()),'first_entry_diff_sha256':sha(entry_diff.encode()),'source_descriptor_sha256':sha(dsc),'descriptor_signature_status':'present_not_cryptographically_verified','source_version':re.search(r'^Version: (.+)$',text,re.M).group(1),'descriptor_checksums':checksums,'packaging_archive_sha256':sha(data),'packaging_archive_bytes':len(data),'packaging_hash_matches_descriptor':True,'tar_member_count':count,'tar_declared_bytes':total,'patch_series':series,'listed_patch_count':len(series),'retained_libpq_changelog_matches_source_bytes':sha(client)==byname['debian/changelog']['sha256'],'retained_libpq_changelog_sha256':sha(client),'named_fix_search_pattern':pattern,'named_fix_search_hits':hits,'search_limitation':'No named fix match is not semantic proof of absence or binary patch status.','selected_records':records}
(ROOT/'packaging-inspection.json').write_text(json.dumps(result,indent=2)+'\n')
class Text(HTMLParser):
 def __init__(self):super().__init__();self.parts=[]
 def handle_data(self,data):
  if data.strip():self.parts.append(data.strip())
for label in ['ubuntu-CVE-2026-6460','upstream-CVE-2026-6460','ubuntu-source']:
 parser=Text();parser.feed((ROOT/'raw'/f'{label}.html').read_text());(ROOT/'raw'/f'{label}.txt').write_text('\n'.join(parser.parts)+'\n')
print(json.dumps({k:result[k] for k in ['source_version','packaging_hash_matches_descriptor','listed_patch_count','retained_libpq_changelog_matches_source_bytes','named_fix_search_hits']}))
print('first entry footer:',entry.splitlines()[-1])
