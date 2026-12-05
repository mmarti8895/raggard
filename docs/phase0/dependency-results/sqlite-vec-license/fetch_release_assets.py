import hashlib
import json
from pathlib import Path
import urllib.parse
import urllib.request

base = Path(__file__).resolve().parent
release = json.loads((base / 'release.json').read_text())
selected = {'checksums.txt', 'sqlite-dist-manifest.json', 'sqlite-vec-0.1.9-loadable-linux-x86_64.tar.gz'}

class ReleaseRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, request, file, code, message, headers, url):
        parsed = urllib.parse.urlsplit(url)
        if parsed.scheme != 'https' or parsed.hostname not in {'github.com', 'release-assets.githubusercontent.com', 'objects.githubusercontent.com'} or parsed.username or parsed.password:
            raise ValueError('unapproved public release redirect')
        return super().redirect_request(request, file, code, message, headers, url)

opener = urllib.request.build_opener(urllib.request.ProxyHandler({}), ReleaseRedirect())
evidence = []
for asset in release['assets']:
    if asset['name'] not in selected:
        continue
    if asset['size'] > 5 * 1024 * 1024 or not asset['browser_download_url'].startswith('https://github.com/asg017/sqlite-vec/releases/download/v0.1.9/'):
        raise ValueError('unexpected exact release asset')
    with opener.open(asset['browser_download_url'], timeout=25) as response:
        raw = response.read(asset['size'] + 1)
    digest = hashlib.sha256(raw).hexdigest()
    if len(raw) != asset['size'] or 'sha256:' + digest != asset['digest']:
        raise ValueError('release artifact size or hash mismatch')
    (base / asset['name']).write_bytes(raw)
    evidence.append({'name':asset['name'],'url':asset['browser_download_url'],'size':len(raw),'sha256':digest,'release_digest':asset['digest'],'hash_matches':True})
    (base / 'release-download-evidence.json').write_text(json.dumps(evidence,indent=2)+'\n')
    print(json.dumps(evidence[-1]), flush=True)
if len(evidence) != len(selected):
    raise ValueError('missing release assets')
