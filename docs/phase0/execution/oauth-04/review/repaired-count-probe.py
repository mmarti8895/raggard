import importlib.util
import json
import time
from unittest.mock import patch
spec = importlib.util.spec_from_file_location('review_oauth', '/tmp/raggard-oauth-04/review/repaired/oauth_eval.py')
app = importlib.util.module_from_spec(spec)
spec.loader.exec_module(app)
results = []
for seconds in (-1, 10):
    transport = app._Transport(time.monotonic() + seconds)
    with patch.object(app.http.client, 'HTTPSConnection') as connection:
        conn = connection.return_value
        response = conn.getresponse.return_value
        response.status = 200
        response.getheaders.return_value = [('Content-Type', 'text/event-stream')]
        response.read1.return_value = b''
        try:
            list(transport.chunks('responses', payload={'synthetic': True}, stream=True))
            outcome = 'transport_completed'
        except app._Failure as error:
            outcome = error.reason
        results.append({'control': 'expired' if seconds < 0 else 'valid', 'outcome': outcome,
                        'actual_connection_creations': connection.call_count,
                        'actual_request_calls': conn.request.call_count,
                        'request_attempts': transport.counts['responses'], 'reported_inference_requests': transport.written['responses'], 'uncertain': transport.write_uncertain['responses']})
print(json.dumps(results, indent=2))
