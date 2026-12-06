"""Bounded public research retrieval; does not install or execute retrieved data."""
from pathlib import Path
import datetime,hashlib,json,sys,urllib.request,urllib.parse
ROOT=Path(__file__).resolve().parent
ALLOWED={'ubuntu.com','launchpad.net','archive.ubuntu.com','security.ubuntu.com','changelogs.ubuntu.com','www.postgresql.org','git.postgresql.org','git.launchpad.net','raw.githubusercontent.com'}
class NoRedirect(urllib.request.HTTPRedirectHandler):
 def redirect_request(self,*args,**kwargs):raise ValueError('redirect not allowed')
def fetch(url,label):
 parsed=urllib.parse.urlsplit(url)
 if parsed.scheme!='https' or parsed.hostname not in ALLOWED or parsed.query or parsed.username or parsed.password:raise ValueError('unapproved public host')
 if '/' in label or '..' in label:raise ValueError('invalid label')
 limit=32*1024*1024
 existing=ROOT/'retrievals.jsonl'
 if existing.exists() and len(existing.read_text().splitlines())>=12:raise ValueError('12-request research bound exceeded')
 if sum(p.stat().st_size for p in (ROOT/'raw').iterdir())>128*1024*1024:raise ValueError('128 MiB aggregate bound exceeded')
 rec={'url':url,'label':label,'retrieved_at_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'timeout_seconds':30,'response_limit_bytes':limit,'method':'GET'}
 try:
  req=urllib.request.Request(url,headers={'User-Agent':'Raggard-bounded-public-security-research/1','Content-Type':'application/json','Accept-Encoding':'identity'})
  with urllib.request.build_opener(NoRedirect).open(req,timeout=30) as response:
   raw=response.read(limit+1)
   if len(raw)>limit:raise ValueError('response bound exceeded')
   rec.update(status=response.status,headers={k:v for k,v in response.headers.items() if k.lower() in ('content-type','etag','last-modified','date')})
   path=ROOT/'raw'/label
   if path.exists():raise ValueError('refusing overwrite')
   path.write_bytes(raw);rec.update(path=str(path.relative_to(ROOT)),bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
 except Exception as error:rec['error']=f'{type(error).__name__}: {error}'
 log=ROOT/'retrievals.jsonl'
 with log.open('a') as file:file.write(json.dumps(rec)+'\n')
 print(json.dumps(rec))
 return 1 if 'error' in rec else 0
if __name__=='__main__':sys.exit(fetch(*sys.argv[1:]))
