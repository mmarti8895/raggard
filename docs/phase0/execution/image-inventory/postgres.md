# Identify the PostgreSQL parent by layer bytes

RG-P0-ASSETS-49D.6, December 20, 2026. Partial 2.5 for CORE-009, CORE-011, CORE-012 and HUB-024, after [49E](members.md).

The current 16.16-bookworm tag returned amd64 manifest `da65aeb3d0418e47f1939a325595e6d33d2679bba09a8b52dbca501ce9f705f6`. It had 13 layers and zero ordered matches. The [November 12 record](https://github.com/docker-library/repo-info/blob/d9cdc26dad9e251c788eee9dd792f10f5892f229/repos/postgres/remote/16.16-bookworm.md) identified a different amd64 manifest. Its SHA-256 is `f45d631d050c2fe068f384ed6c4faac506e9cd7f4da605ce703648e4b0985848`. All 14 descriptors matched by size and digest, as did 14 expanded identities and 25 configuration history entries. The [child](../distribution/registry/pg.json) adds two [pgvector layers](pgvector.md). Preserve this correspondence separately from publisher authentication and reproducible build review.

The [official recipe index](https://github.com/docker-library/official-images/blob/73d327800ad28ba14f177bd0c906e03c164fb140/library/postgres) identifies [revision 168a848](https://github.com/docker-library/postgres/tree/168a848e5905af32aaa5fd6fad4f30906c80af95/16/bookworm). Both entrypoint scripts match. The layer 8 key fingerprint matches the [PGDG evidence](../postgres-local-01/metadata/authentication.json). The binary keyring delivered in layer 9 matches the retained pgdg.gpg SHA-256 `8ca1b2fb3a2533cc44b87ee146a03858f6e8ea31c1f165dfd38dc270c04ada0f`.

The original sample configuration survives byte-for-byte in layer 10 with a .dpkg suffix. Its replacement changes one line, switching the sample from the localhost default to all addresses. The [Compose configuration](../../../../evaluation/dependencies/distribution/compose.json) overrides this with empty listen_addresses, disables networking and publishes no database ports. This is a static configuration check only. Keep runtime verification pending.

## Reproduce

From PowerShell with the [layer cache](members.md), unprivileged Ubuntu WSL and public registry access. Keep access grants in memory. The checks read the historical manifest, configuration and two upstream text files. No container or script from the image runs.

~~~powershell
$env:RG_QUALIFICATION="$env:LOCALAPPDATA/Raggard/qualification"
$env:PYTHONPATH="$PWD/evaluation/dependencies/layers"
@'
import inventory as inv
from pathlib import Path
import json,os
from urllib.request import Request
cache=Path(os.environ["RG_QUALIFICATION"])/"layers-49e"
token=json.loads(inv.get(Request("https://auth.docker.io/token?service=registry.docker.io&scope=repository:library/postgres:pull"),32768))["token"]
def get(name):
    req=Request("https://registry-1.docker.io/v2/library/postgres/manifests/"+name)
    req.add_unredirected_header("Authorization","Bearer "+token)
    req.add_header("Accept","application/vnd.oci.image.manifest.v1+json, application/vnd.docker.distribution.manifest.v2+json")
    return inv.get(req,262144)
pin="sha256:f45d631d050c2fe068f384ed6c4faac506e9cd7f4da605ce703648e4b0985848"
raw=get(pin)
assert inv.digest(raw)==pin
p=json.loads(raw)
child=json.loads((inv.REGISTRY/"pg.json").read_bytes())
assert [(x['digest'],x['size']) for x in p["layers"]]==[(x['digest'],x['size']) for x in child["layers"][:14]]
print("Matched",len(p['layers']),p["config"])
req=Request("https://registry-1.docker.io/v2/library/postgres/blobs/"+p['config']['digest'])
req.add_unredirected_header("Authorization","Bearer "+token)
config=inv.get(req,10137)
assert inv.digest(config)==p['config']['digest']
a=json.loads(config);c=json.loads((inv.REGISTRY/"pg.config.json").read_bytes())
assert a['rootfs']['diff_ids']==c['rootfs']['diff_ids'][:14]
assert len(a["history"])==25 and a["history"]==c["history"][:25]
from pathlib import Path
import os,zipfile,json,hashlib
b=Path(os.environ['LOCALAPPDATA'])/'Raggard/qualification'
d=Path('docs/phase0/execution')
def read(file): return json.loads((d/file).read_text(encoding="utf8"))
import urllib.request as u
from urllib.error import HTTPError
cache=b/'layers-49e'
def fetch(url,limit=524288):
 with u.urlopen(url, timeout=15) as r:
  raw=r.read(limit+1)
  if len(raw)>limit: raise ValueError("oversize")
  return raw
import gzip,tarfile,io,difflib
url='https://raw.githubusercontent.com/docker-library/postgres/168a848e5905af32aaa5fd6fad4f30906c80af95/16/bookworm/'
files={}
for i in (8,9,10,13):
 p=read('layers/observed.json')['postgres']['layers'][i-1]
 with (cache/f'postgres-{i}.tgz').open("rb") as f: blob=f.read(p['bytes']+1)
 assert 'sha256:'+hashlib.sha256(blob).hexdigest()==p['digest']
 data=gzip.GzipFile(fileobj=io.BytesIO(blob)).read(p['expanded_bytes']+1)
 assert 'sha256:'+hashlib.sha256(data).hexdigest()==p['diff_id']
 with tarfile.open(fileobj=io.BytesIO(data),mode='r:') as a:
  for f in a:
   if f.isfile() and f.name.endswith(('apt.postgresql.org.gpg','postgres.gpg.asc','postgresql.conf.sample','postgresql.conf.sample.dpkg','docker-entrypoint.sh','docker-ensure-initdb.sh')):
    files[i,f.name.split('/')[-1]]=a.extractfile(f).read()
assert hashlib.sha256(files[9,'apt.postgresql.org.gpg']).hexdigest() == '8ca1b2fb3a2533cc44b87ee146a03858f6e8ea31c1f165dfd38dc270c04ada0f'
for name in ('docker-entrypoint.sh','docker-ensure-initdb.sh'):
 assert files[13,name]==fetch(url+name)
assert files[9,'postgresql.conf.sample']==files[10,'postgresql.conf.sample.dpkg']
assert [l for l in difflib.unified_diff(files[10,'postgresql.conf.sample.dpkg'].decode().splitlines(),files[10,'postgresql.conf.sample'].decode().splitlines(),n=0)][3:]==["-#listen_addresses = 'localhost'\t\t# what IP address(es) to listen on;", "+listen_addresses = '*'"]
import subprocess
cmd=['wsl.exe','-d','Ubuntu-24.04','-u','raggard','--exec']
home=subprocess.check_output(cmd+['mktemp','-d'],timeout=5).decode().strip()
a=subprocess.run(cmd+['gpg','--batch','--no-options','--homedir',home,'--with-colons','--show-keys'],input=files[8,'postgres.gpg.asc'],timeout=8,capture_output=True,check=True)
pins=[x.split(':')[9] for x in a.stdout.decode().splitlines() if x.startswith('fpr:')]
print(pins)
assert pins[0]=='B97B0AFCAA1A47F044F244A07FCC7D46ACCC4CF8'
cfg=json.loads(Path('evaluation/dependencies/distribution/compose.json').read_bytes())['services']['postgres']
assert cfg['network_mode']=='none' and 'ports' not in cfg and 'listen_addresses=' in cfg['command']
'@ | .venv/Scripts/python.exe -B -
if ($LASTEXITCODE) { throw 'Parent correspondence failed' }
~~~
