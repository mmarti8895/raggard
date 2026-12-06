"""Inspect hash-verified retained .debs as inert data; never follow archive links."""
from pathlib import Path,PurePosixPath
import gzip,hashlib,io,json,tarfile,subprocess,tempfile,threading
ROOT=Path(__file__).resolve().parent
REPO=Path('/home/mars/Desktop/projects/raggard')
BASE=Path('/tmp/raggard-resume-02/native-archives')
sha=lambda b:hashlib.sha256(b).hexdigest()
commands=[]
def unpack_zstd(payload):
 with tempfile.TemporaryFile(dir=ROOT) as input_file,tempfile.TemporaryFile(dir=ROOT) as errors:
  input_file.write(payload);input_file.seek(0)
  cmd=['/usr/bin/zstd','--decompress','--stdout']
  proc=subprocess.Popen(cmd,stdin=input_file,stdout=subprocess.PIPE,stderr=errors)
  timer=threading.Timer(30,proc.kill);timer.start()
  try:
   out=proc.stdout.read(128*1024*1024+1)
   if len(out)>128*1024*1024:proc.kill();raise SystemExit('zstd expansion bound exceeded')
   code=proc.wait(timeout=5);errors.seek(0);error=errors.read(65537)
   if code or len(error)>65536:raise SystemExit('zstd decompression failed')
   commands.append({'argv':cmd,'stdin_sha256':sha(payload),'stdout_sha256':sha(out),'stdout_bytes':len(out),'stderr':error.decode(),'exit_code':code,'timeout_seconds':30,'output_bound':128*1024*1024})
   return out
  finally:timer.cancel()
def inspect(binary,expected):
 archive=BASE/f'{binary}_16.15-0ubuntu0.24.04.1_amd64.deb'
 raw=archive.read_bytes()
 if sha(raw)!=expected or raw[:8]!=b'!<arch>\n':raise SystemExit('retained archive identity mismatch')
 pos=8;members=[];selected=[]
 while pos<len(raw):
  h=raw[pos:pos+60];pos+=60
  if len(h)!=60 or h[58:60]!=b'`\n':raise SystemExit('invalid ar header')
  name=h[:16].decode('ascii').strip().rstrip('/');size=int(h[48:58]);payload=raw[pos:pos+size];pos+=size+(size%2)
  if len(payload)!=size:raise SystemExit('ar truncated')
  members.append({'name':name,'bytes':size,'sha256':sha(payload)})
  if not name.startswith(('data.tar','control.tar')):continue
  if name.endswith('.zst'):payload=unpack_zstd(payload)
  total=count=0
  with tarfile.open(fileobj=io.BytesIO(payload),mode='r|*') as tar:
   for m in tar:
    total+=m.size;count+=1
    if count>10000 or total>128*1024*1024:raise SystemExit('tar bounds exceeded')
    path=PurePosixPath(m.name)
    if path.is_absolute() or '..' in path.parts:raise SystemExit('unsafe tar path')
    wanted=f'usr/share/doc/{binary}/changelog.Debian.gz' if name.startswith('data.tar') else 'control'
    if str(path)!=wanted:continue
    rec={'member':m.name,'type':m.type.decode(),'bytes':m.size}
    if m.issym():rec.update(link_target=m.linkname,action='record_only_not_followed')
    elif m.isfile():
     if m.size>8*1024*1024:raise SystemExit('selected member bound')
     data=tar.extractfile(m).read(8*1024*1024+1)
     if len(data)!=m.size:raise SystemExit('member size mismatch')
     label=f'retained-{binary}-'+('changelog.Debian.gz' if name.startswith('data.tar') else 'control')
     (ROOT/'raw'/label).write_bytes(data);rec.update(path='raw/'+label,sha256=sha(data))
     if label.endswith('.gz'):
      with gzip.GzipFile(fileobj=io.BytesIO(data)) as gz:expanded=gz.read(8*1024*1024+1)
      if len(expanded)>8*1024*1024:raise SystemExit('changelog expansion bound')
      (ROOT/'raw'/label[:-3]).write_bytes(expanded)
      rec.update(expanded_sha256=sha(expanded),expanded_bytes=len(expanded),expanded_path='raw/'+label[:-3])
    else:raise SystemExit('unexpected selected member type')
    selected.append(rec)
  members[-1].update(tar_members=count,tar_declared_bytes=total)
 return {'archive_path':str(archive),'archive_sha256':sha(raw),'archive_bytes':len(raw),'ar_members':members,'selected_metadata':selected}
records=[inspect('postgresql-16','d60ae76fb862cd4cca7bfdcdcdcc271c5e1d75f6b7915305ce2d962735a4b666'),inspect('postgresql-client-16','4796f72e1a7270ad8c17b1ecb025cd453f692b42c10aaf89f6b476da61761eac'),inspect('libpq5','3f96dd36bcd7841172c1ead4965da20a193bb9ccf9a93a3f5a3ac7f56369dbb1')]
inputs=[]
for rel in ['docs/phase0/execution/resume-02/native-artifacts.json','docs/phase0/execution/resume-02/native-candidate-metadata.json','docs/phase0/execution/resume-05/native/run-03/inventory.json']:
 data=(REPO/rel).read_bytes();inputs.append({'path':rel,'sha256':sha(data)})
prior=Path('/tmp/raggard-resume-05/native-advisories/selected-predicates.json');data=prior.read_bytes();pred=json.loads(data)
rows=[r for r in pred['rows'] if any(x.get('ref_id')=='CVE-2026-6460' for x in r['references'])]
(ROOT/'prior-OVAL-record.json').write_text(json.dumps({'source_path':str(prior),'source_sha256':sha(data),'compressed_feed_sha256':'05989918204ee19d8d2805c56078003f668ea172386b1716e901238089da908d','records':rows},indent=2)+'\n')
result={'task':'RG-P0-DEPS-NATIVE-DISPOSITION-06','archives':records,'repository_inputs':inputs,'decompressor_sha256':sha(Path('/usr/bin/zstd').read_bytes()),'commands':commands}
(ROOT/'retained-inspection.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps({'retained_archive_hashes_verified':len(records),'metadata_records':sum(len(r['selected_metadata']) for r in records),'decompression_commands':len(commands),'prior_oval_records':len(rows)}))
