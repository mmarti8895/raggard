import json,hashlib,urllib.request,urllib.error
from pathlib import Path
from datetime import datetime,timezone
url='https://auth.openai.com/.well-known/openid-configuration'
out=Path('/tmp/raggard-oauth-03/lead')
record={'observed_at_utc':datetime.now(timezone.utc).isoformat(),'url':url,'scope':'Public metadata only. No account credentials, authorization requests or model calls.'}
try:
 with urllib.request.build_opener(urllib.request.ProxyHandler({})).open(urllib.request.Request(url,headers={'Accept':'application/json','User-Agent':'Raggard-Evaluation-Readiness/0.1'}),timeout=15) as response:
  raw=response.read(1048577)
  if len(raw)>1048576:raise ValueError('Metadata exceeds size bound')
  data=json.loads(raw)
  record.update(status=response.status,final_url=response.url,sha256=hashlib.sha256(raw).hexdigest(),bytes=len(raw),metadata={k:data.get(k) for k in ['issuer','authorization_endpoint','token_endpoint','jwks_uri','revocation_endpoint','response_types_supported','scopes_supported','code_challenge_methods_supported','id_token_signing_alg_values_supported']})
  (out/'openid-configuration.json').write_bytes(raw)
except Exception as error:
 record.update(status='blocked',error_type=type(error).__name__,error=str(error))
(out/'metadata-probe.json').write_text(json.dumps(record,indent=2)+'\n')
print(json.dumps(record,indent=2))
