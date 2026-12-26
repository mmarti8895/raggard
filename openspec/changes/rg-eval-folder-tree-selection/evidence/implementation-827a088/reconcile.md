# Reconcile the folder candidate

The tested checkout is a local edit on initial-scaffolding. Both target base and comparison base are 827a0882c988234e37c5d1ce4e5f90f2626bfa90 with tree 513ab8d262033e3318eae39079a5c708c3c88fb2. No merge. The complete tracked diff has eight modified files and no other tracked changes. The untracked folder proposal and its evidence are included. The parallel GitHub proposal has no role in these tests. The untracked chooser evidence is covered by its original manifest. Results apply to the Windows checkout only.

Before editing, the raw six-file planning aggregate and its manifest matched the approved values in [inspection](inspection.md). The earlier chooser manifest matched all 504 inputs in place. After integration, compare 496 unchanged paths directly. Reconstruct the eight originals from Git in memory solely to verify the starting point. The Nexus README originally had mixed endings, with CRLF on one-based lines 644, 646, 648, 654, 656, 658, 660 and 662. Preserve those checkout conventions. Reverse only the three completed task marks in memory when checking the original plan. Current task bytes remain part of the new digest.

The new manifest includes the original 504 paths at current bytes, the original chooser manifest, and every file under this change except the new manifest itself. Each row is SHA-256 over raw bytes, two spaces, the repository-relative slash path and LF, ordered by UTF-8 path bytes. The SHA-256 of that file identifies the local candidate. A future edit requires reconciliation and affected reruns. No PatchProof result or older speech assessment establishes a pass for the new UI.

From the repository root, compare the printed digest against the separately delivered value. The check is read-only.

~~~powershell
@'
from pathlib import Path
from hashlib import sha256
from subprocess import check_output
prior=Path('openspec/changes/rg-eval-unified-source-manager/evidence/priority-1-narrator-827a088/inputs.sha256')
original={s.split('  ',1)[1]:s[:64] for s in prior.read_text().splitlines()}
changed=check_output(['git','diff','--name-only','HEAD']).decode().splitlines()
h=lambda b:sha256(b).hexdigest()
import re
assert h(prior.read_bytes())=='39cf27cac609b5cef308399726de7380a86691297d498f72e5983eb8a656323d'
assert len(original)==len(prior.read_text().splitlines())==504
assert check_output(['git','rev-parse','HEAD']).strip()==b'827a0882c988234e37c5d1ce4e5f90f2626bfa90'
assert set(changed)=={'README.md','nexus/README.md','nexus/app.css','nexus/app.mjs','nexus/collection.mjs','nexus/tests/collection-browser.mjs','nexus/tests/collection.test.mjs','nexus/tests/dom.test.mjs'}
def read(n):
 p=Path(n)
 assert p.is_file() and not p.is_symlink() and p.resolve()==Path.cwd()/p and not p.is_absolute() and '..' not in p.parts and p.as_posix()==n,n
 return p.read_bytes()
for n,old in original.items():
 b=read(n)
 if n in changed:
  b=check_output(['git','cat-file','blob','HEAD:'+n])
  if n=='nexus/README.md':
   lines=b.splitlines(keepends=True)
   for i in [643,645,647,653,655,657,659,661]:
    lines[i]=lines[i].replace(b'\n',b'\r\n')
   b=b''.join(lines)
 assert h(b)==old,n
print("baseline 504/504, 496 unchanged")
root=Path('openspec/changes/rg-eval-folder-tree-selection')
candidate=root/'evidence/implementation-827a088/inputs.sha256'
review=root/'review.sha256'
aggregate=sha256(); rows=[];names=set(original)|{prior.as_posix()}
for f in sorted(root.rglob('*'),key=lambda p:p.as_posix().encode()):
 assert not f.is_symlink() and f.resolve()==Path.cwd()/f
 if not f.is_file() or f==candidate:continue
 n=f.as_posix()
 names.add(n)
 b=read(n)
 key=f.relative_to(root).as_posix()
 if f.suffix=='.png':assert b.startswith(b"\x89PNG\r\n\x1a\n")
 else:assert all(l.rstrip()==l for l in b.splitlines()),key
 if f.suffix=='.md':
  for ref in re.findall(r'\]\(([^#)]+)',re.sub('~~~.*?~~~','',b.decode(),flags=re.S)):
   assert (f.parent/ref).is_file(),(n,ref)
 if key.startswith('evidence/') or f==review:continue
 if key=='tasks.md':
  assert b.count(b'- [x] ')==3 and b.count(b'- [ ] ')==1
  b=b.replace(b'- [x] ',b'- [ ] ')
 rows.append(h(b)+'  '+key+'\n')
 aggregate.update(key.encode()+b'\0'+str(len(b)).encode()+b'\0'+b)
assert len(rows)==6
assert aggregate.hexdigest()=='48ed516fa0a779d9487a807cd891c6464a080c357383cf80b35487c57802b523'
assert review.read_bytes()==(''.join(rows)+'# aggregate-sha256 '+aggregate.hexdigest()+'\n').encode()
assert h(review.read_bytes())=='1275cac5c939bee1d8d3ccda2185492a709639713e6a44ef35e33dacbb9b71dd'
print('6/6 reviewed after reversing three task marks in memory, links and whitespace passed')
assert len(names)==len({n.casefold() for n in names})
raw=''.join(h(read(n))+'  '+n+'\n' for n in sorted(names,key=lambda n:n.encode())).encode()
assert read(candidate.as_posix())==raw
print(len(names),h(raw))
'@ | python -B -
~~~
