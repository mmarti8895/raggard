"""Synthetic boundary tests: no account, model service, or credential import."""
import base64
import contextlib
import hashlib
import http.client
import importlib.util
import io
import json
import os
from pathlib import Path
import signal
import socket
import subprocess
import sys
import tempfile
import threading
import time
import unittest
from unittest import mock
from urllib.parse import parse_qs, urlencode, urlsplit

import jwt
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.asymmetric import padding, rsa

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("oauth_eval", ROOT / "oauth_eval.py")
app = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = app
spec.loader.exec_module(app)

ISSUER = "https://auth.openai.com"
ACCESS = "synthetic-access-secret-canary-9487"
REFRESH = "synthetic-refresh-secret-canary-3182"
SUBJECT = "synthetic-private-subject-canary-7124"
CODE = "synthetic-code-secret-canary-8512"
CLIENT = "oaiapp_synthetic1"
DIAGNOSTIC_CATEGORIES = (
    "attempt_unavailable", "request_format", "callback_target", "header_shape",
    "authority_or_body", "query_shape", "duplicate_parameter", "unknown_parameter",
    "code_shape", "state_shape", "client_shape", "error_shape", "provider_text_shape",
    "issuer_mismatch",
    "state_mismatch", "response_conflict", "client_binding", "consent_denied",
    "request_incomplete", "connection_error",
)


def pack(value):
    return json.dumps(value, separators=(",", ":")).encode()


def event(value):
    return b"data: " + pack(value) + b"\n\n"


def completed(usage=True):
    response = {"status": "completed", "output": [{"type": "message", "role": "assistant",
                "content": [{"type": "output_text", "text": "RAGGARD_OAUTH_OK"}]}]}
    if usage:
        response["usage"] = {"input_tokens": 8, "output_tokens": 7, "total_tokens": 15}
    return {"type": "response.completed", "response": response}


def valid_stream():
    return event({"type": "response.output_text.delta", "delta": "RAGGARD_OAUTH_OK"}) + event(completed())


class Boundary:
    """Replace the outbound socket boundary, retain actual client protocol code."""
    def __init__(self, key):
        self.key = key
        self.calls = []
        self.responses = []
        self.auth = None
        self.threads = []
        self.callback_statuses = []
        self.callback_requests = []
        self.claim_changes = {}
        self.header_changes = {}
        self.token_changes = {}
        self.token_raw = None
        self.signing_key = key
        self.duplicate_claim = False
        self.duplicate_header = False
        self.metadata_changes = {}
        self.jwks_changes = None
        self.status_by_path = {}
        self.raw_by_path = {}
        self.headers_by_path = {}
        self.delay_by_path = {}
        self.before_callback = []
        self.success_callback = True
        self.callback_client = CLIENT
        self.callback_issuer = None
        self.catalog = {"models": [{"slug": "hidden", "visibility": "hidden"},
                                   {"slug": "synthetic-model-1", "visibility": "list"},
                                   {"slug": "synthetic-model-2", "visibility": "list"}]}
        self.stream = valid_stream()
        self.fragments = 7

    def connection(self, host, port, timeout, context):
        boundary = self
        class Connection:
            sock = None
            def __init__(self):
                self.request_data = None
            def request(self, method, path, body, headers):
                self.request_data = {"host": host, "port": port, "method": method, "path": path,
                                     "body": body, "headers": dict(headers), "tls_hostname": context.check_hostname,
                                     "tls_verify": int(context.verify_mode)}
                boundary.calls.append(self.request_data)
            def getresponse(self):
                return boundary.response(self.request_data)
            def close(self):
                pass
        return Connection()

    def response(self, request):
        path = request["path"]
        status = self.status_by_path.get(path, 200)
        if path.endswith("openid-configuration"):
            payload = {"issuer": ISSUER, "authorization_endpoint": ISSUER + "/api/accounts/authorize",
                       "token_endpoint": ISSUER + "/api/accounts/oauth/token", "jwks_uri": ISSUER + "/.well-known/jwks.json",
                       "revocation_endpoint": ISSUER + "/api/accounts/oauth/revoke",
                       "id_token_signing_alg_values_supported": ["RS256"], "code_challenge_methods_supported": ["S256"],
                       "token_endpoint_auth_methods_supported": ["none"], "response_types_supported": ["code"]}
            payload.update(self.metadata_changes)
            raw = pack(payload)
        elif path.endswith("jwks.json"):
            key = json.loads(jwt.algorithms.RSAAlgorithm.to_jwk(self.key.public_key()))
            key.update({"kid": "synthetic-key", "use": "sig", "alg": "RS256"})
            raw = pack(self.jwks_changes if self.jwks_changes is not None else {"keys": [key]})
        elif path.endswith("/token"):
            now = int(time.time())
            claims = {"iss": ISSUER, "sub": SUBJECT, "aud": CLIENT, "iat": now, "exp": now + 3600,
                      "nonce": self.auth["nonce"][0]}
            claims.update(self.claim_changes)
            headers = {"kid": "synthetic-key"}
            headers.update(self.header_changes)
            if self.duplicate_claim or self.duplicate_header:
                header_raw = pack({"alg": "RS256", "kid": "synthetic-key"})
                if self.duplicate_header:
                    header_raw = header_raw[:-1] + b',"alg":"RS256"}'
                header = base64.urlsafe_b64encode(header_raw).rstrip(b"=")
                body = pack(claims)
                if self.duplicate_claim:
                    body = body[:-1] + b',"sub":"ambiguous"}'
                body = base64.urlsafe_b64encode(body).rstrip(b"=")
                signature = self.key.sign(header + b"." + body, padding.PKCS1v15(), hashes.SHA256())
                token = (header + b"." + body + b"." + base64.urlsafe_b64encode(signature).rstrip(b"=")).decode()
            else:
                token = jwt.encode(claims, self.signing_key, algorithm="RS256", headers=headers)
            payload = {"access_token": ACCESS, "refresh_token": REFRESH, "id_token": token,
                       "token_type": "Bearer", "expires_in": 3600,
                       "scope": "openid resource.invoke chatgpt.tokens.use.direct"}
            payload.update(self.token_changes)
            raw = self.token_raw if self.token_raw is not None else pack(payload)
        elif path.endswith("/models"):
            raw = pack(self.catalog)
        elif path.endswith("/responses"):
            raw = self.stream
        elif path.endswith("/revoke"):
            raw = b""
        else:
            raise AssertionError("unexpected outbound path")
        raw = self.raw_by_path.get(path, raw)
        headers = self.headers_by_path.get(path, [("Content-Type", "text/event-stream" if path.endswith("/responses") else "application/json")])
        fragments = self.fragments
        delay = self.delay_by_path.get(path, 0)
        class Response:
            def __init__(self):
                self.status = status
                self.raw = raw
            def getheaders(self):
                return headers
            def read1(self, limit):
                if delay:
                    time.sleep(delay)
                out, self.raw = self.raw[:min(limit, fragments)], self.raw[min(limit, fragments):]
                return out
        return Response()

    def handoff(self, url):
        self.auth = parse_qs(urlsplit(url).query)
        self.authorization_url = url
        redirect = urlsplit(self.auth["redirect_uri"][0])
        params = {"code": CODE, "state": self.auth["state"][0]}
        if self.callback_client is not None:
            params["client_id"] = self.callback_client
        if self.callback_issuer is not None:
            params["iss"] = self.callback_issuer
        target = "/auth/callback?" + urlencode(params)
        good = f"GET {target} HTTP/1.1\r\nHost: 127.0.0.1:{redirect.port}\r\n\r\n".encode()
        requests = [fn(self.auth, redirect) for fn in self.before_callback]
        if self.success_callback:
            requests.append(good)
        self.callback_requests.extend(requests)
        def worker():
            for raw in requests:
                with socket.create_connection(("127.0.0.1", redirect.port), timeout=2) as sock:
                    sock.sendall(raw)
                    response = b""
                    while True:
                        chunk = sock.recv(8192)
                        if not chunk:
                            break
                        response += chunk
                    self.callback_statuses.append(response.split(b"\r\n", 1)[0])
                    self.responses.append(response)
        thread = threading.Thread(target=worker, daemon=True)
        self.threads.append(thread)
        thread.start()


class SmokeBehavior(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.key = rsa.generate_private_key(public_exponent=65537, key_size=2048)
        cls.other_key = rsa.generate_private_key(public_exponent=65537, key_size=2048)

    def setUp(self):
        self.directory = tempfile.TemporaryDirectory(prefix="raggard-synthetic-test-")
        self.path = Path(self.directory.name) / "registry"
        self.boundary = Boundary(self.key)
        self.stdout = io.StringIO()

    def tearDown(self):
        for thread in self.boundary.threads:
            thread.join(3)
        self.directory.cleanup()

    def run_flow(self, *, authorize_only=True, confirmed=False, guard=None, seed_verified=True):
        if not authorize_only and confirmed and seed_verified and not self.path.exists():
            registry = app._Registry(self.path)
            registry.pending_client(CLIENT)
            registry.activate(hashlib.sha256(b"raggard-oauth-identity-v1\0" + pack([ISSUER, CLIENT, SUBJECT])).hexdigest())
            registry.close()
        with contextlib.ExitStack() as stack:
            stack.enter_context(mock.patch.object(app, "_protect_process", guard or (lambda: None)))
            stack.enter_context(mock.patch.object(app, "_registry_path", lambda: self.path))
            stack.enter_context(mock.patch.object(app, "_handoff", self.boundary.handoff))
            stack.enter_context(mock.patch.object(app.http.client, "HTTPSConnection", self.boundary.connection))
            stack.enter_context(contextlib.redirect_stdout(self.stdout))
            result = app.run_smoke(authorize_only=authorize_only, confirm_plan_only=confirmed)
        for thread in self.boundary.threads:
            thread.join(3)
        return result

    def paths(self):
        return [call["path"] for call in self.boundary.calls]

    def files_text(self):
        return "".join(p.read_text() for p in self.path.glob("*") if p.is_file()) if self.path.exists() else ""

    def test_authorize_only_without_required_preflight_cannot_report_success(self):
        def fail():
            raise RuntimeError("synthetic secret must not escape")
        result = self.run_flow(guard=fail)
        self.assertEqual(result["outcome"], "memory_preflight_failed")
        self.assertEqual(self.boundary.calls, [])
        self.assertFalse(self.path.exists())
        self.assertEqual(self.run_flow()["outcome"], "authorized_catalog")

    def test_authorize_only_signed_positive_and_persistence(self):
        result = self.run_flow()
        self.assertEqual(result["outcome"], "authorized_catalog")
        self.assertEqual(result["cleanup"], "confirmed")
        self.assertEqual(result["request_attempts"], {"discovery": 1, "jwks": 1, "token": 1, "catalog": 1, "responses": 0, "revoke": 1})
        self.assertEqual(self.boundary.callback_statuses, [b"HTTP/1.1 200 OK"])
        registry = json.loads((self.path / "registration.json").read_bytes())
        self.assertEqual(registry["client_id"], CLIENT)
        expected_digest = hashlib.sha256(b"raggard-oauth-identity-v1\0" + pack([ISSUER, CLIENT, SUBJECT])).hexdigest()
        self.assertEqual(registry["identity_digest"], expected_digest)
        self.assertEqual(self.path.stat().st_mode & 0o777, 0o700)
        for path in self.path.iterdir():
            self.assertEqual(path.stat().st_mode & 0o777, 0o600)
        for secret in (ACCESS, REFRESH, SUBJECT, CODE, self.boundary.auth["state"][0], self.boundary.auth["nonce"][0]):
            self.assertNotIn(secret, self.files_text() + self.stdout.getvalue() + json.dumps(result))
        request = next(c for c in self.boundary.calls if c["path"].endswith("/token"))
        form = parse_qs(request["body"].decode())
        challenge = base64.urlsafe_b64encode(hashlib.sha256(form["code_verifier"][0].encode()).digest()).rstrip(b"=").decode()
        self.assertEqual(challenge, self.boundary.auth["code_challenge"][0])
        self.assertEqual(form["redirect_uri"], self.boundary.auth["redirect_uri"])
        self.assertEqual(form["client_id"], [CLIENT])
        self.assertEqual(form["resource"], ["https://api.openai.com/v1"])
        self.assertNotIn("client_secret", form)
        for request in self.boundary.calls:
            expected_host = "api.openai.com" if request["path"].startswith("/v1/") else "auth.openai.com"
            self.assertEqual((request["host"], request["port"]), (expected_host, 443))
            self.assertEqual((request["tls_hostname"], request["tls_verify"]), (True, 2))

    def test_one_smoke_has_durable_admission_exact_payload_and_usage(self):
        result = self.run_flow(authorize_only=False, confirmed=True)
        self.assertEqual(result["outcome"], "completed")
        self.assertEqual(result["usage"], {"input_tokens": 8, "output_tokens": 7, "total_tokens": 15})
        self.assertEqual(result["inference_requests"], 1)
        request = next(c for c in self.boundary.calls if c["path"].endswith("/responses"))
        self.assertEqual(json.loads(request["body"]), {"model": "synthetic-model-1", "input": [{"role": "user", "content": "Reply with exactly RAGGARD_OAUTH_OK."}], "store": False, "stream": True})
        self.assertEqual(request["headers"]["Authorization"], "Bearer " + ACCESS)
        admission = json.loads(next(self.path.glob("admission-*.json")).read_bytes())
        self.assertEqual(admission["request_attempts"]["responses"], 0)
        self.assertEqual(admission["outcome"], "admitted")
        self.assertEqual(result["model_slug"], "synthetic-model-1")
        self.assertFalse(result["billing_verified"])
        self.assertEqual(result["paid_cost"], "unknown")

    def test_billing_gate_precedes_authorization(self):
        result = self.run_flow(authorize_only=False)
        self.assertEqual(result["outcome"], "billing_confirmation_required")
        self.assertEqual(self.boundary.calls, [])
        self.assertEqual(self.run_flow(authorize_only=False, confirmed=True)["outcome"], "completed")

    def test_inference_confirmation_requires_previously_verified_registration(self):
        result = self.run_flow(authorize_only=False, confirmed=True, seed_verified=False)
        self.assertEqual(result["outcome"], "billing_confirmation_required")
        self.assertEqual(self.boundary.calls, [])
        self.assertEqual(self.run_flow()["outcome"], "authorized_catalog")
        self.boundary = Boundary(self.key)
        self.assertEqual(self.run_flow(authorize_only=False, confirmed=True)["outcome"], "completed")

    def test_callback_attack_then_positive_control(self):
        def request(params, redirect, *, method="GET", host=None, path="/auth/callback", suffix="", extra=""):
            target = path + "?" + urlencode(params) + suffix
            return f"{method} {target} HTTP/1.1\r\nHost: {host or '127.0.0.1:' + str(redirect.port)}\r\n{extra}\r\n".encode()
        mutations = [
            lambda a, r: request({"code": CODE, "state": "wrong", "client_id": CLIENT}, r),
            lambda a, r: request({"code": CODE, "client_id": CLIENT}, r),
            lambda a, r: request({"code": CODE, "state": a["state"][0], "client_id": CLIENT}, r, suffix="&state=duplicate"),
            lambda a, r: request({"code": CODE, "state": a["state"][0]}, r),
            lambda a, r: request({"code": CODE, "state": a["state"][0], "client_id": CLIENT}, r, host="localhost:" + str(r.port)),
            lambda a, r: request({"code": CODE, "state": a["state"][0], "client_id": CLIENT}, r, path="/callback"),
            lambda a, r: request({"code": CODE, "state": a["state"][0], "client_id": CLIENT}, r, method="POST"),
            lambda a, r: request({"code": CODE, "state": a["state"][0], "client_id": CLIENT, "error": "access_denied"}, r),
            lambda a, r: request({"code": CODE, "state": a["state"][0], "client_id": CLIENT}, r, extra="Content-Length: 1\r\n"),
            lambda a, r: request({"code": CODE, "state": a["state"][0], "client_id": CLIENT}, r, extra="Host: evil.test\r\n"),
        ]
        self.boundary.before_callback = mutations
        result = self.run_flow()
        self.assertEqual(result["outcome"], "authorized_catalog")
        self.assertEqual(result["request_attempts"]["token"], 1)
        self.assertEqual(self.boundary.callback_statuses, [b"HTTP/1.1 400 Bad Request"] * len(mutations) + [b"HTTP/1.1 200 OK"])

    def test_consent_denial_consumes_without_exchange(self):
        self.boundary.success_callback = False
        self.boundary.before_callback = [lambda a, r: f"GET /auth/callback?state={a['state'][0]}&error=access_denied HTTP/1.1\r\nHost: 127.0.0.1:{r.port}\r\n\r\n".encode()]
        result = self.run_flow()
        self.assertEqual(result["outcome"], "consent_denied")
        self.assertEqual(result["request_attempts"]["token"], 0)
        self.assertEqual(self.boundary.callback_statuses, [b"HTTP/1.1 400 Bad Request"])

    def test_callback_issuer_absent_or_exact_accepts_new_and_returning_registration(self):
        for issuer in (None, ISSUER, ISSUER, None):
            self.boundary = Boundary(self.key)
            self.boundary.callback_issuer = issuer
            if self.path.exists():
                self.boundary.callback_client = None
            with mock.patch.object(app, "_CALLBACK_SECONDS", .5):
                result = self.run_flow()
            self.assertEqual(result["outcome"], "authorized_catalog")
            self.assertEqual((result["request_attempts"]["token"], result["request_attempts"]["catalog"], result["inference_requests"]), (1, 1, 0))
            self.assertEqual(self.boundary.callback_statuses, [b"HTTP/1.1 200 OK"])
            token_request = next(call for call in self.boundary.calls if call["path"].endswith("/token"))
            self.assertEqual(parse_qs(token_request["body"].decode())["client_id"], [CLIENT])

    def test_callback_issuer_rejections_do_not_exchange_or_emit_callback_data(self):
        variants = [
            ("iss=" + urlencode({"v": "https://synthetic-issuer-canary.invalid"})[2:], "issuer_mismatch"),
            ("iss=", "issuer_mismatch"),
            ("iss=https%3A%2F%2Fauth.openai.com%2F", "issuer_mismatch"),
            ("iss=http%3A%2F%2Fauth.openai.com", "issuer_mismatch"),
            ("iss=https%3A%2F%2FAUTH.openai.com", "issuer_mismatch"),
            ("iss=https%3A%2F%2Fauth.openai.com%3A443", "issuer_mismatch"),
            ("iss=https%3A%2F%2Fauth.openai.com.synthetic.invalid", "issuer_mismatch"),
            ("iss=https%253A%252F%252Fauth.openai.com", "issuer_mismatch"),
            ("iss=https%3A%2F%2Fauth.openai.com%3Fsynthetic%3D1", "issuer_mismatch"),
            ("iss=https%3A%2F%2Fauth.openai.com%23synthetic", "issuer_mismatch"),
            ("iss=https%3A%2F%2Fauth.openai.com%00", "issuer_mismatch"),
            ("iss=https%3A%2F%2Fauth.openai.com&iss=https%3A%2F%2Fauth.openai.com", "duplicate_parameter"),
            ("iss=https%3A%2F%2Fauth.openai.com&synthetic-secret-field=synthetic-secret-value", "unknown_parameter"),
            ("iss=https%GG", "callback_target"),
            ("iss=%FF", "query_shape"),
        ]
        for suffix, category in variants:
            with self.subTest(category=category, case=variants.index((suffix, category))):
                self.boundary = Boundary(self.key)
                self.boundary.success_callback = False
                self.boundary.before_callback = [lambda a, r, suffix=suffix: f"GET /auth/callback?code={CODE}&state={a['state'][0]}&client_id={CLIENT}&{suffix} HTTP/1.1\r\nHost: 127.0.0.1:{r.port}\r\n\r\n".encode()]
                with mock.patch.object(app, "_CALLBACK_SECONDS", .08):
                    result = self.run_flow()
                self.assertEqual(result["outcome"], "callback_timeout")
                self.assertEqual((result["request_attempts"]["token"], result["request_attempts"]["catalog"], result["request_attempts"]["responses"]), (0, 0, 0))
                self.assertFalse(any(call["path"].endswith(("/token", "/models", "/responses")) for call in self.boundary.calls))
                expected = {key: 0 for key in DIAGNOSTIC_CATEGORIES}
                expected[category] = 1
                self.assertEqual(result["callback_diagnostics"], {"status": "available", "rejections": expected})
                self.assertEqual(self.boundary.responses[0].split(b"\r\n\r\n", 1)[1], b"Authorization callback rejected.")
                evidence = self.stdout.getvalue() + self.files_text() + json.dumps(result)
                for secret in (CODE, ACCESS, REFRESH, SUBJECT, self.boundary.auth["state"][0], "synthetic-issuer-canary", "synthetic-secret-field", "synthetic-secret-value"):
                    self.assertNotIn(secret, evidence)
        self.boundary = Boundary(self.key)
        self.boundary.callback_issuer = ISSUER
        with mock.patch.object(app, "_CALLBACK_SECONDS", .5):
            self.assertEqual(self.run_flow()["outcome"], "authorized_catalog")

    def test_callback_issuer_with_wrong_state_has_no_exchange(self):
        self.boundary.success_callback = False
        self.boundary.before_callback = [lambda a, r: f"GET /auth/callback?code={CODE}&state=synthetic-wrong-state&client_id={CLIENT}&iss=https%3A%2F%2Fauth.openai.com HTTP/1.1\r\nHost: 127.0.0.1:{r.port}\r\n\r\n".encode()]
        with mock.patch.object(app, "_CALLBACK_SECONDS", .08):
            result = self.run_flow()
        self.assertEqual(result["outcome"], "callback_timeout")
        self.assertEqual(result["callback_diagnostics"]["rejections"]["state_mismatch"], 1)
        self.assertEqual((result["request_attempts"]["token"], result["request_attempts"]["catalog"], result["request_attempts"]["responses"]), (0, 0, 0))
        self.assertEqual(self.boundary.callback_statuses, [b"HTTP/1.1 400 Bad Request"])

    def test_callback_issuer_preserves_matched_denial(self):
        for suffix in ("", "&iss=https%3A%2F%2Fauth.openai.com"):
            self.boundary = Boundary(self.key)
            self.boundary.success_callback = False
            self.boundary.before_callback = [lambda a, r, suffix=suffix: f"GET /auth/callback?state={a['state'][0]}&error=access_denied{suffix} HTTP/1.1\r\nHost: 127.0.0.1:{r.port}\r\n\r\n".encode()]
            with mock.patch.object(app, "_CALLBACK_SECONDS", .08):
                result = self.run_flow()
            self.assertEqual(result["outcome"], "consent_denied")
            self.assertEqual(result["callback_diagnostics"]["rejections"]["consent_denied"], 1)
            self.assertEqual((result["request_attempts"]["token"], result["request_attempts"]["catalog"], result["request_attempts"]["responses"]), (0, 0, 0))

    def test_callback_issuer_invalid_denial_does_not_consume_attempt(self):
        self.boundary.callback_issuer = ISSUER
        self.boundary.before_callback = [lambda a, r: f"GET /auth/callback?state={a['state'][0]}&error=access_denied&iss=https%3A%2F%2Fsynthetic-wrong-issuer.invalid HTTP/1.1\r\nHost: 127.0.0.1:{r.port}\r\n\r\n".encode()]
        with mock.patch.object(app, "_CALLBACK_SECONDS", .5):
            result = self.run_flow()
        self.assertEqual(result["outcome"], "authorized_catalog")
        self.assertEqual(self.boundary.callback_statuses, [b"HTTP/1.1 400 Bad Request", b"HTTP/1.1 200 OK"])
        self.assertEqual(result["callback_diagnostics"]["rejections"]["issuer_mismatch"], 1)
        self.assertEqual(result["callback_diagnostics"]["rejections"]["consent_denied"], 0)
        self.assertEqual(self.paths().count("/api/accounts/oauth/token"), 1)

    def test_callback_issuer_does_not_allow_replay_or_expired_attempt(self):
        self.boundary.callback_issuer = ISSUER
        original_wait = app._Attempt.wait
        def wait_with_checks(attempt):
            raw = self.boundary.callback_requests[-1]
            expires = attempt.expires
            attempt.expires = time.monotonic() - 1
            with self.assertRaises(app._Failure) as expired:
                attempt.parse(raw)
            self.assertEqual(expired.exception.category.value, "attempt_unavailable")
            attempt.expires = expires
            result = original_wait(attempt)
            with self.assertRaises(app._Failure) as rejected:
                attempt.parse(raw)
            self.assertEqual(rejected.exception.category.value, "attempt_unavailable")
            return result
        with mock.patch.object(app, "_CALLBACK_SECONDS", .5), mock.patch.object(app._Attempt, "wait", wait_with_checks):
            result = self.run_flow()
        self.assertEqual(result["outcome"], "authorized_catalog")
        self.assertEqual((result["request_attempts"]["token"], result["request_attempts"]["catalog"], result["inference_requests"]), (1, 1, 0))
        self.assertEqual(self.paths().count("/api/accounts/oauth/token"), 1)

    def test_denial_description_with_spaces_is_consumed(self):
        self.boundary.success_callback = False
        self.boundary.before_callback = [lambda a, r: f"GET /auth/callback?state={a['state'][0]}&error=access_denied&error_description=User+denied+access HTTP/1.1\r\nHost: 127.0.0.1:{r.port}\r\n\r\n".encode()]
        with mock.patch.object(app, "_CALLBACK_SECONDS", .1):
            result = self.run_flow()
        self.assertEqual(result["outcome"], "consent_denied")
        self.assertEqual(result["request_attempts"]["token"], 0)

    def test_issued_identifier_without_example_prefix_is_bound_to_signed_audience(self):
        self.boundary.callback_client = "issued-client-42"
        self.boundary.claim_changes = {"aud": "issued-client-42"}
        with mock.patch.object(app, "_CALLBACK_SECONDS", .1):
            result = self.run_flow()
        self.assertEqual(result["outcome"], "authorized_catalog")
        self.assertEqual(json.loads((self.path / "registration.json").read_bytes())["client_id"], "issued-client-42")

    def test_callback_expiry_and_replay_have_no_second_exchange(self):
        registry = mock.Mock(record={"client_id": None, "host_id": "urn:uuid:synthetic"})
        attempt = app._Attempt(registry)
        try:
            raw = f"GET /auth/callback?state={attempt.state}&code=synthetic&client_id={CLIENT} HTTP/1.1\r\nHost: {attempt.authority}\r\n\r\n".encode()
            expires = attempt.expires
            attempt.expires = time.monotonic() - 1
            with self.assertRaisesRegex(app._Failure, "callback_rejected"):
                attempt.parse(raw)
            attempt.expires = expires
            self.assertEqual(attempt.parse(raw), ("synthetic", CLIENT))
            with self.assertRaisesRegex(app._Failure, "callback_rejected"):
                attempt.parse(raw)
        finally:
            attempt.close()

    def test_callback_diagnostic_classification_preserves_parser_acceptance(self):
        cases = [
            ("request_format", lambda good, a: b"bad request"),
            ("callback_target", lambda good, a: good.replace(b"/auth/callback?", b"/wrong?")),
            ("header_shape", lambda good, a: good.replace(b"\r\n\r\n", b"\r\nHost: repeated\r\n\r\n")),
            ("authority_or_body", lambda good, a: good.replace(a.authority.encode(), b"synthetic-wrong-host")),
            ("query_shape", lambda good, a: good.replace(b"?", b"?broken&", 1)),
            ("duplicate_parameter", lambda good, a: good.replace(b" HTTP", b"&state=synthetic-secret-state HTTP", 1)),
            ("unknown_parameter", lambda good, a: good.replace(b" HTTP", b"&synthetic-secret-field=synthetic-secret-value HTTP", 1)),
            ("code_shape", lambda good, a: good.replace(CODE.encode(), b"x" * 2049)),
            ("state_shape", lambda good, a: good.replace(a.state.encode(), b"x" * 2049)),
            ("client_shape", lambda good, a: good.replace(CLIENT.encode(), b"synthetic%20secret%20client")),
            ("error_shape", lambda good, a: good.replace(b" HTTP", b"&error=synthetic%20secret%20error HTTP", 1)),
            ("provider_text_shape", lambda good, a: good.replace(b" HTTP", b"&scope=synthetic%01secret HTTP", 1)),
            ("state_mismatch", lambda good, a: good.replace(a.state.encode(), b"synthetic-wrong-state")),
            ("response_conflict", lambda good, a: good.replace(b" HTTP", b"&error=access_denied HTTP", 1)),
            ("client_binding", lambda good, a: good.replace(CLIENT.encode(), b"dynamic_agent_client")),
            ("consent_denied", lambda good, a: f"GET /auth/callback?state={a.state}&error=access_denied HTTP/1.1\r\nHost: {a.authority}\r\n\r\n".encode()),
        ]
        for category, mutate in cases:
            with self.subTest(category=category):
                attempt = app._Attempt(mock.Mock(record={"client_id": None, "host_id": "urn:uuid:synthetic"}))
                try:
                    good = f"GET /auth/callback?code={CODE}&state={attempt.state}&client_id={CLIENT} HTTP/1.1\r\nHost: {attempt.authority}\r\n\r\n".encode()
                    with self.assertRaises(app._Failure) as caught:
                        attempt.parse(mutate(good, attempt))
                    actual = getattr(getattr(caught.exception, "category", None), "value", None)
                    self.assertEqual(actual, category)
                    self.assertEqual(str(caught.exception), "consent_denied" if category == "consent_denied" else "callback_rejected")
                    self.assertEqual(getattr(attempt, "rejections", None), {key: 0 for key in DIAGNOSTIC_CATEGORIES})
                    if category != "consent_denied":
                        self.assertEqual(attempt.parse(good), (CODE, CLIENT))
                    with self.assertRaises(app._Failure) as replay:
                        attempt.parse(good)
                    self.assertEqual(getattr(getattr(replay.exception, "category", None), "value", None), "attempt_unavailable")
                finally:
                    attempt.close()

    def test_callback_diagnostics_count_listener_rejections_without_emitting_secrets(self):
        def raw(a, r, suffix="", state=None, code=CODE):
            return (f"GET /auth/callback?code={code}&state={state or a['state'][0]}&client_id={CLIENT}{suffix} HTTP/1.1\r\nHost: 127.0.0.1:{r.port}\r\n\r\n").encode()
        self.boundary.before_callback = [
            lambda a, r: raw(a, r, "&synthetic-secret-field=synthetic-secret-value"),
            lambda a, r: raw(a, r, state="synthetic-secret-state"),
            lambda a, r: raw(a, r, code="synthetic-secret-code" * 120),
        ]
        result = self.run_flow()
        expected = {key: 0 for key in DIAGNOSTIC_CATEGORIES}
        expected.update(unknown_parameter=1, state_mismatch=1, code_shape=1)
        self.assertEqual(result.get("callback_diagnostics"), {"status": "available", "rejections": expected})
        self.assertEqual(result["outcome"], "authorized_catalog")
        self.assertEqual(result["request_attempts"]["token"], 1)
        self.assertEqual([response.split(b"\r\n\r\n", 1)[1] for response in self.boundary.responses],
                         [b"Authorization callback rejected."] * 3 + [b"Authorization received. Return to the terminal."])
        saved = json.loads(next(self.path.glob("outcome-*.json")).read_bytes())
        self.assertEqual(saved["callback_diagnostics"], result["callback_diagnostics"])
        evidence = self.stdout.getvalue() + self.files_text() + json.dumps(result)
        for secret in ("synthetic-secret-field", "synthetic-secret-value", "synthetic-secret-state", "synthetic-secret-code", CODE, ACCESS, REFRESH, SUBJECT, self.boundary.auth["state"][0]):
            self.assertNotIn(secret, evidence)
        self.boundary = Boundary(self.key)
        positive = self.run_flow()
        self.assertEqual(positive.get("callback_diagnostics"), {"status": "available", "rejections": {key: 0 for key in DIAGNOSTIC_CATEGORIES}})

    def test_callback_diagnostic_counts_saturate_across_listener_waits(self):
        attempt = app._Attempt(mock.Mock(record={"client_id": None, "host_id": "urn:uuid:synthetic"}))
        self.addCleanup(attempt.close)
        def send_rejections():
            for _ in range(100):
                with socket.create_connection(("127.0.0.1", attempt.socket.getsockname()[1]), timeout=2) as sock:
                    sock.sendall(f"GET /wrong?code=synthetic HTTP/1.1\r\nHost: {attempt.authority}\r\n\r\n".encode())
                    while sock.recv(8192):
                        pass
        for _ in range(2):
            sender = threading.Thread(target=send_rejections, daemon=True)
            sender.start()
            with self.assertRaisesRegex(app._Failure, "callback_timeout"):
                attempt.wait()
            sender.join(3)
            self.assertFalse(sender.is_alive())
        expected = {key: 0 for key in DIAGNOSTIC_CATEGORIES}
        expected["callback_target"] = 100
        self.assertEqual(getattr(attempt, "rejections", None), expected)

    def test_callback_diagnostics_are_not_started_before_listener(self):
        result = self.run_flow(guard=lambda: (_ for _ in ()).throw(RuntimeError("synthetic")))
        self.assertEqual(result.get("callback_diagnostics"), {"status": "not_started"})
        self.assertEqual(result["outcome"], "memory_preflight_failed")

    def test_callback_diagnostics_are_unavailable_on_hard_supervisor_kill(self):
        script = '''import importlib.util,time,sys
s=importlib.util.spec_from_file_location("e",sys.argv[1]);m=importlib.util.module_from_spec(s);s.loader.exec_module(m)
def run(**kwargs): time.sleep(20)
m.run_smoke=run
raise SystemExit(m._supervise(True,False,limit=.05))
'''
        result = subprocess.run([sys.executable, "-I", "-c", script, str(ROOT / "oauth_eval.py")], capture_output=True, text=True, timeout=3)
        receipt = json.loads(result.stdout.splitlines()[0])
        self.assertEqual(receipt.get("callback_diagnostics"), {"status": "unavailable"})
        self.assertEqual(receipt["outcome"], "supervisor_timeout")
        self.assertEqual(result.returncode, 1)
        self.assertEqual(result.stderr, "")

    def test_synthetic_cli_reports_callback_diagnostics_after_real_loopback(self):
        script = '''import importlib.util,json,sys,tempfile
from pathlib import Path
s=importlib.util.spec_from_file_location("fixtures",sys.argv[1]);f=importlib.util.module_from_spec(s);s.loader.exec_module(f)
b=f.Boundary(f.rsa.generate_private_key(public_exponent=65537,key_size=2048))
b.callback_issuer=f.ISSUER if sys.argv[2]=="exact" else None
f.app._CALLBACK_SECONDS=.5
b.before_callback=[lambda a,r:f"GET /auth/callback?state={a['state'][0]}&code={f.CODE}&client_id={f.CLIENT}&synthetic-secret-field=synthetic-secret-value HTTP/1.1\\r\\nHost: 127.0.0.1:{r.port}\\r\\n\\r\\n".encode()]
with tempfile.TemporaryDirectory(prefix="raggard-synthetic-cli-") as directory:
    f.app._registry_path=lambda:Path(directory)/"registry"
    f.app._protect_process=lambda:None
    f.app._handoff=b.handoff
    f.app.http.client.HTTPSConnection=b.connection
    sys.argv=["oauth_eval.py","smoke","--authorize-only"]
    code=f.app._main()
    receipt=json.loads(next((Path(directory)/"registry").glob("outcome-*.json")).read_bytes())
    assert receipt["outcome"]=="authorized_catalog"
    assert receipt["request_attempts"]["responses"]==0
raise SystemExit(code)
'''
        for issuer_mode in ("exact", "absent"):
            result = subprocess.run([sys.executable, "-I", "-c", script, str(Path(__file__).resolve()), issuer_mode], capture_output=True, text=True, timeout=5)
            self.assertEqual(result.returncode, 0, result.stderr)
            receipt = json.loads(result.stdout)
            expected = {key: 0 for key in DIAGNOSTIC_CATEGORIES}
            expected["unknown_parameter"] = 1
            self.assertEqual(receipt.get("callback_diagnostics"), {"status": "available", "rejections": expected})
            self.assertEqual((receipt["outcome"], receipt["cleanup"], receipt["inference_requests"]), ("authorized_catalog", "confirmed", 0))
            for secret in ("synthetic-secret-field", "synthetic-secret-value", ACCESS, REFRESH, CODE, SUBJECT):
                self.assertNotIn(secret, result.stdout + result.stderr)

    def test_invalid_identity_variants_never_reach_catalog(self):
        variants = [
            {"iss": "https://evil.example"}, {"aud": "oaiapp_other"}, {"azp": "oaiapp_other"},
            {"nonce": "wrong"}, {"sub": ""}, {"sub": None}, {"iat": int(time.time()) + 300},
            {"exp": int(time.time()) - 300}, {"exp": True}, {"iat": "wrong"},
            {"nbf": int(time.time()) + 300}, {"aud": [CLIENT, "other"]},
        ]
        for claims in variants:
            with self.subTest(claims=claims):
                self.boundary = Boundary(self.key)
                self.boundary.claim_changes = claims
                result = self.run_flow()
                self.assertEqual(result["outcome"], "identity_rejected")
                self.assertEqual((result["request_attempts"]["catalog"], result["inference_requests"]), (0, 0))
                self.assertEqual(result["cleanup"], "confirmed")
        self.boundary = Boundary(self.key)
        self.assertEqual(self.run_flow()["outcome"], "authorized_catalog")

    def test_signature_key_url_duplicate_claim_and_key_ambiguity_rejected(self):
        def wrong_signature(b): b.signing_key = self.other_key
        def injected_header(b): b.header_changes = {"jku": "https://evil.example/key"}
        def unknown_key(b): b.header_changes = {"kid": "unknown"}
        def duplicate_claim(b): b.duplicate_claim = True
        def duplicate_header(b): b.duplicate_header = True
        def unsigned(b): b.token_changes = {"id_token": jwt.encode({"sub": SUBJECT}, key=None, algorithm="none")}
        def symmetric(b): b.token_changes = {"id_token": jwt.encode({"sub": SUBJECT}, key="synthetic-hmac-key-that-is-long-enough", algorithm="HS256", headers={"kid": "synthetic-key"})}
        key = json.loads(jwt.algorithms.RSAAlgorithm.to_jwk(self.key.public_key()))
        key.update({"kid": "synthetic-key", "use": "sig", "alg": "RS256"})
        def duplicate_key(b): b.jwks_changes = {"keys": [key, key]}
        def wrong_use(b): b.jwks_changes = {"keys": [dict(key, use="enc")]}
        for mutation in (wrong_signature, injected_header, unknown_key, duplicate_claim, duplicate_header, unsigned, symmetric, duplicate_key, wrong_use):
            with self.subTest(mutation=mutation.__name__):
                self.boundary = Boundary(self.key)
                mutation(self.boundary)
                result = self.run_flow()
                self.assertEqual(result["outcome"], "identity_rejected")
                self.assertEqual(result["request_attempts"]["catalog"], 0)
        self.boundary = Boundary(self.key)
        self.assertEqual(self.run_flow()["outcome"], "authorized_catalog")

    def test_both_grants_are_mandatory(self):
        for scope in ("resource.invoke", "chatgpt.tokens.use.direct", None, ["resource.invoke", "chatgpt.tokens.use.direct"]):
            self.boundary = Boundary(self.key)
            self.boundary.token_changes = {"scope": scope}
            result = self.run_flow()
            self.assertEqual(result["outcome"], "grants_rejected")
            self.assertEqual(result["request_attempts"]["catalog"], 0)
        self.boundary = Boundary(self.key)
        self.assertEqual(self.run_flow()["outcome"], "authorized_catalog")

    def test_token_response_types_are_strict(self):
        for change in ({"token_type": 17}, {"expires_in": True}, {"access_token": "bad\r\nheader"}, {"refresh_token": []}):
            self.boundary = Boundary(self.key)
            self.boundary.token_changes = change
            result = self.run_flow()
            self.assertEqual(result["outcome"], "token_rejected")
            self.assertEqual(result["request_attempts"]["catalog"], 0)
        self.boundary = Boundary(self.key)
        self.assertEqual(self.run_flow()["outcome"], "authorized_catalog")

    def test_registration_reused_and_failed_reauthorization_does_not_replace_identity(self):
        self.assertEqual(self.run_flow()["outcome"], "authorized_catalog")
        before = (self.path / "registration.json").read_bytes()
        host = self.boundary.auth["ext_agent_host_id"]
        self.boundary = Boundary(self.key)
        self.boundary.claim_changes = {"sub": "different-subject-same-email", "email": "same@example.test"}
        result = self.run_flow()
        self.assertEqual(result["outcome"], "identity_rejected")
        self.assertEqual(result["request_attempts"]["catalog"], 0)
        self.assertEqual((self.path / "registration.json").read_bytes(), before)
        self.assertEqual(self.boundary.auth["client_id"], [CLIENT])
        self.assertEqual(self.boundary.auth["ext_agent_host_id"], host)
        self.assertNotIn("agent_name_hint", self.boundary.auth)
        self.boundary = Boundary(self.key)
        self.boundary.callback_client = None
        self.assertEqual(self.run_flow()["outcome"], "authorized_catalog")

    def test_changed_returning_client_rejected_before_valid_callback(self):
        self.assertEqual(self.run_flow()["outcome"], "authorized_catalog")
        self.boundary = Boundary(self.key)
        self.boundary.before_callback = [lambda a, r: f"GET /auth/callback?state={a['state'][0]}&code=bad&client_id=oaiapp_other HTTP/1.1\r\nHost: 127.0.0.1:{r.port}\r\n\r\n".encode()]
        self.assertEqual(self.run_flow()["outcome"], "authorized_catalog")
        self.assertEqual(self.boundary.callback_statuses, [b"HTTP/1.1 400 Bad Request", b"HTTP/1.1 200 OK"])
        forms = [parse_qs(c["body"].decode()) for c in self.boundary.calls if c["path"].endswith("/token")]
        self.assertEqual(forms[0]["code"], [CODE])

    def test_hostile_discovery_never_contacts_its_destination(self):
        for destination in ("http://evil.example/token", "https://auth.openai.com.evil.test/token", "https://x@auth.openai.com/api/accounts/oauth/token", "https://auth.openai.com:444/api/accounts/oauth/token", "https://auth.openai.com/api/accounts/oauth/token?x=1"):
            self.boundary = Boundary(self.key)
            self.boundary.metadata_changes = {"token_endpoint": destination}
            result = self.run_flow()
            self.assertEqual(result["outcome"], "discovery_rejected")
            self.assertEqual(self.paths(), ["/.well-known/openid-configuration"])
        self.boundary = Boundary(self.key)
        self.assertEqual(self.run_flow()["outcome"], "authorized_catalog")

    def test_redirects_and_errors_never_retry_or_forward_bearer(self):
        for path in ("/.well-known/openid-configuration", "/.well-known/jwks.json", "/api/accounts/oauth/token", "/v1/models", "/v1/responses"):
            for status in (302, 403, 429):
                self.boundary = Boundary(self.key)
                self.boundary.status_by_path[path] = status
                self.boundary.headers_by_path[path] = [("Location", "https://evil.example/leak")]
                result = self.run_flow(authorize_only=False, confirmed=True)
                self.assertEqual(result["outcome"], "http_rejected")
                self.assertEqual(self.paths().count(path), 1)
                self.assertTrue(all(c["host"] in ("auth.openai.com", "api.openai.com") for c in self.boundary.calls))
        self.boundary = Boundary(self.key)
        self.assertEqual(self.run_flow(authorize_only=False, confirmed=True)["outcome"], "completed")

    def test_duplicate_and_deep_json_are_rejected(self):
        bad = [b'{"models":[],"models":[]}', b'{"models":NaN}', b'[' * 18 + b'0' + b']' * 18,
               b'{"models":"' + b'a' * (1024 * 1024) + b'"}']
        for raw in bad:
            self.boundary = Boundary(self.key)
            self.boundary.fragments = 4096
            self.boundary.raw_by_path["/v1/models"] = raw
            result = self.run_flow()
            self.assertEqual(result["outcome"], "body_rejected")
            self.assertEqual(result["inference_requests"], 0)
        self.boundary = Boundary(self.key)
        self.assertEqual(self.run_flow()["outcome"], "authorized_catalog")

    def test_stream_terminal_errors_duplicates_truncation_and_bad_usage(self):
        delta = event({"type": "response.output_text.delta", "delta": "RAGGARD_OAUTH_OK"})
        bad_usage = completed()
        bad_usage["response"]["usage"]["input_tokens"] = True
        bad_sum = completed()
        bad_sum["response"]["usage"]["total_tokens"] = 99
        variants = [b"", delta, delta + event({"type": "response.failed"}), delta + event({"type": "response.incomplete"}),
                    valid_stream() + event(completed()), valid_stream() + event({"type": "error"}),
                    delta + event(bad_usage), delta + event(bad_sum), valid_stream()[:-1],
                    event({"type": "response.output_text.delta", "delta": "wrong"}) + event(completed()),
                    b"data: " + b"a" * 70000 + b"\n\n", b"data: [DONE]\n\n"]
        for raw in variants:
            self.boundary = Boundary(self.key)
            self.boundary.fragments = 4096
            self.boundary.stream = raw
            result = self.run_flow(authorize_only=False, confirmed=True)
            self.assertEqual(result["outcome"], "stream_rejected")
            self.assertEqual((result["inference_requests"], result["cleanup"]), (1, "confirmed"))
        self.boundary = Boundary(self.key)
        self.assertEqual(self.run_flow(authorize_only=False, confirmed=True)["outcome"], "completed")

    def test_missing_usage_is_explicit_not_successful_usage_claim(self):
        self.boundary.stream = event({"type": "response.output_text.delta", "delta": "RAGGARD_OAUTH_OK"}) + event(completed(False))
        result = self.run_flow(authorize_only=False, confirmed=True)
        self.assertEqual(result["outcome"], "completed_missing_usage")
        self.assertIsNone(result["usage"])

    def test_fragmented_multiline_sse_succeeds(self):
        self.boundary.fragments = 1
        self.boundary.stream = b': comment\r\nevent: response.output_text.delta\r\ndata: {"type":"response.output_text.delta",\r\ndata: "delta":"RAGGARD_OAUTH_OK"}\r\n\r\n' + event(completed()) + b"data: [DONE]\n\n"
        result = self.run_flow(authorize_only=False, confirmed=True)
        self.assertEqual(result["outcome"], "completed")

    def test_admission_persistence_failure_blocks_dispatch(self):
        real_write = app._Registry.write
        def broken(registry, name, data):
            if name.startswith("admission-"):
                raise OSError("synthetic-secret-in-exception")
            return real_write(registry, name, data)
        with mock.patch.object(app._Registry, "write", broken):
            result = self.run_flow(authorize_only=False, confirmed=True)
        self.assertEqual(result["outcome"], "audit_failed")
        self.assertEqual((result["inference_requests"], result["cleanup"]), (0, "confirmed"))
        self.assertNotIn("synthetic-secret-in-exception", self.files_text() + json.dumps(result))
        self.boundary = Boundary(self.key)
        self.assertEqual(self.run_flow(authorize_only=False, confirmed=True)["outcome"], "completed")

    def test_symlinks_permissions_and_concurrent_registration_fail_closed(self):
        target = Path(self.directory.name) / "target"
        target.mkdir(mode=0o700)
        self.path.symlink_to(target)
        result = self.run_flow()
        self.assertEqual(result["outcome"], "registry_failed")
        self.assertEqual(list(target.iterdir()), [])
        self.path.unlink()
        self.path.mkdir(mode=0o755)
        self.assertEqual(self.run_flow()["outcome"], "registry_failed")
        self.path.chmod(0o700)
        registry = app._Registry(self.path)
        try:
            self.assertEqual(self.run_flow()["outcome"], "registration_busy")
        finally:
            registry.close()
        self.assertEqual(self.run_flow()["outcome"], "authorized_catalog")

    def test_symlink_record_not_followed_or_replaced(self):
        self.path.mkdir(mode=0o700)
        target = Path(self.directory.name) / "sensitive"
        target.write_text("unchanged")
        (self.path / "registration.json").symlink_to(target)
        self.assertEqual(self.run_flow()["outcome"], "registry_failed")
        self.assertEqual(target.read_text(), "unchanged")
        self.assertTrue((self.path / "registration.json").is_symlink())

    def test_revocation_failure_visible_and_no_secret_evidence(self):
        self.boundary.status_by_path["/api/accounts/oauth/revoke"] = 500
        self.boundary.raw_by_path["/api/accounts/oauth/revoke"] = ACCESS.encode()
        result = self.run_flow()
        self.assertEqual(result["outcome"], "authorized_catalog")
        self.assertEqual(result["cleanup"], "unconfirmed")
        self.assertEqual(result["request_attempts"]["revoke"], 1)
        for secret in (ACCESS, REFRESH, SUBJECT, CODE):
            self.assertNotIn(secret, self.files_text() + json.dumps(result) + self.stdout.getvalue())

    def test_unconfirmed_cleanup_when_exchange_does_not_return_refresh_token(self):
        self.boundary.token_changes = {"refresh_token": None}
        result = self.run_flow()
        self.assertEqual(result["outcome"], "token_rejected")
        self.assertEqual(result["cleanup"], "unconfirmed")
        self.assertEqual(result["request_attempts"]["revoke"], 0)
        self.boundary = Boundary(self.key)
        self.boundary.status_by_path["/api/accounts/oauth/token"] = 500
        result = self.run_flow()
        self.assertEqual((result["outcome"], result["cleanup"]), ("http_rejected", "unconfirmed"))
        self.boundary = Boundary(self.key)
        self.assertEqual(self.run_flow()["cleanup"], "confirmed")

    def test_short_lived_token_cannot_start_a_stream(self):
        self.boundary.token_changes = {"expires_in": 1}
        result = self.run_flow(authorize_only=False, confirmed=True)
        self.assertEqual(result["outcome"], "token_rejected")
        self.assertEqual(result["inference_requests"], 0)
        self.assertEqual(result["cleanup"], "confirmed")

    def test_environment_api_key_does_not_change_billing_or_payload(self):
        with mock.patch.dict(os.environ, {"OPENAI_API_KEY": "synthetic-unused-api-key", "ACCESS_TOKEN": "synthetic-unused-token", "HTTPS_PROXY": "https://evil.example"}):
            result = self.run_flow(authorize_only=False, confirmed=True)
        self.assertEqual(result["outcome"], "completed")
        self.assertNotIn("synthetic-unused", str(self.boundary.calls) + self.files_text())

    def test_catalog_injection_is_never_printed_or_dispatched(self):
        self.boundary.catalog = {"models": [{"slug": "https://evil.example/\x1b[31m", "visibility": "list", "display_name": "run rm now"}]}
        result = self.run_flow(authorize_only=False, confirmed=True)
        self.assertEqual(result["outcome"], "catalog_rejected")
        self.assertEqual(result["inference_requests"], 0)
        self.assertNotIn("evil.example", self.files_text() + self.stdout.getvalue())
        self.boundary = Boundary(self.key)
        self.assertEqual(self.run_flow(authorize_only=False, confirmed=True)["outcome"], "completed")

    def test_network_total_deadline_rejects_slow_trickle(self):
        self.boundary.delay_by_path["/v1/models"] = .02
        with mock.patch.object(app, "_NETWORK_SECONDS", .01):
            result = self.run_flow()
        self.assertEqual(result["outcome"], "deadline_exceeded")
        self.assertEqual(result["inference_requests"], 0)

    def test_absolute_deadline_covers_real_http_header_parser(self):
        previous_handler = signal.getsignal(signal.SIGALRM)
        for delay in (0, .04):
            listener = socket.socket()
            listener.bind(("127.0.0.1", 0))
            listener.listen(1)
            port = listener.getsockname()[1]
            def serve():
                try:
                    conn, _ = listener.accept()
                    with conn:
                        raw = b""
                        while b"\r\n\r\n" not in raw:
                            raw += conn.recv(4096)
                        conn.sendall(b"HTTP/1.1 200 OK\r\n")
                        for _ in range(12):
                            time.sleep(delay)
                            conn.sendall(b"X-Probe: synthetic\r\n")
                        conn.sendall(b"Content-Type: application/json\r\nContent-Length: 2\r\n\r\n{}")
                except OSError:
                    pass
                finally:
                    listener.close()
            thread = threading.Thread(target=serve, daemon=True)
            thread.start()
            def local(*args, **kwargs):
                return http.client.HTTPConnection("127.0.0.1", port, timeout=kwargs["timeout"])
            started = time.monotonic()
            with mock.patch.object(app, "_NETWORK_SECONDS", .1), mock.patch.object(app.http.client, "HTTPSConnection", local):
                transport = app._Transport(started + 2)
                if delay:
                    with self.assertRaisesRegex(app._Failure, "deadline_exceeded"):
                        transport.json("discovery")
                else:
                    self.assertEqual(transport.json("discovery"), {})
            elapsed = time.monotonic() - started
            thread.join(2)
            self.assertLess(elapsed, .25)
            self.assertEqual(signal.getsignal(signal.SIGALRM), previous_handler)
            self.assertEqual(signal.getitimer(signal.ITIMER_REAL), (0.0, 0.0))

    def test_expired_reservation_is_not_reported_as_written_request(self):
        original = app._Transport.chunks
        def expire(transport, endpoint, **kwargs):
            if endpoint == "responses":
                transport.deadline = time.monotonic() - 1
            return original(transport, endpoint, **kwargs)
        with mock.patch.object(app._Transport, "chunks", expire):
            result = self.run_flow(authorize_only=False, confirmed=True)
        self.assertEqual(result["outcome"], "deadline_exceeded")
        self.assertEqual(result["inference_requests"], 0)
        self.assertEqual(self.paths().count("/v1/responses"), 0)
        self.boundary = Boundary(self.key)
        self.assertEqual(self.run_flow(authorize_only=False, confirmed=True)["inference_requests"], 1)

    def test_supervisor_bounds_stalled_network_without_relying_on_python_alarm(self):
        script = '''import contextlib,importlib.util,time,sys
s=importlib.util.spec_from_file_location("e",sys.argv[1]);m=importlib.util.module_from_spec(s);s.loader.exec_module(m)
m._NETWORK_SECONDS=.1
m._absolute_deadline=lambda deadline:contextlib.nullcontext()
def stall(*a,**kw): time.sleep(20)
m.http.client.HTTPSConnection=stall
def run(**kw): m._Transport(time.monotonic()+30).json("discovery")
m.run_smoke=run
raise SystemExit(m._supervise(True,False,limit=2))
'''
        started = time.monotonic()
        result = subprocess.run([sys.executable, "-I", "-c", script, str(ROOT / "oauth_eval.py")], capture_output=True, text=True, timeout=4)
        self.assertEqual(result.returncode, 1)
        self.assertIn('"outcome":"network_deadline_exceeded"', result.stdout)
        self.assertLess(time.monotonic() - started, 1)
        self.assertEqual(result.stderr, "")

    def test_supervisor_accepts_completed_network_deadline_frames(self):
        script = '''import importlib.util,time,sys
s=importlib.util.spec_from_file_location("e",sys.argv[1]);m=importlib.util.module_from_spec(s);s.loader.exec_module(m)
class Response:
    status=200
    raw=b"{}"
    def getheaders(self): return [("Content-Type","application/json")]
    def read1(self,n): out,self.raw=self.raw,b"";return out
class Connection:
    sock=None
    def __init__(self,*a,**kw): pass
    def request(self,*a,**kw): pass
    def getresponse(self): return Response()
    def close(self): pass
m.http.client.HTTPSConnection=Connection
def run(**kw):
    assert m._Transport(time.monotonic()+2).json("discovery")=={}
    return {"outcome":"authorized_catalog","cleanup":"not_needed"}
m.run_smoke=run
raise SystemExit(m._supervise(True,False,limit=2))
'''
        result = subprocess.run([sys.executable, "-I", "-c", script, str(ROOT / "oauth_eval.py")], capture_output=True, text=True, timeout=3)
        self.assertEqual(result.returncode, 0)
        self.assertEqual(json.loads(result.stdout), {"outcome": "authorized_catalog", "cleanup": "not_needed"})
        self.assertEqual(result.stderr, "")

    def test_supervisor_does_not_timeout_completed_work_after_parent_scheduling_delay(self):
        script = '''import importlib.util,inspect,json,os,time,sys
s=importlib.util.spec_from_file_location("e",sys.argv[1]);m=importlib.util.module_from_spec(s);s.loader.exec_module(m)
parent=os.getpid(); real_clock=time.monotonic; delayed=[False]
def clock():
    frame=inspect.currentframe().f_back
    if (os.getpid()==parent and not delayed[0] and frame.f_code.co_name=="_supervise"
        and frame.f_locals.get("active")=="discovery" and frame.f_locals.get("network_deadline") is not None):
        delayed[0]=True;time.sleep(.15)
    return real_clock()
def run(**kw):
    m._network_signal("discovery",True);time.sleep(.02);m._network_signal("discovery",False)
    time.sleep(float(sys.argv[2]))
    return {"outcome":"authorized_catalog","cleanup":"not_needed"}
m.run_smoke=run;m._NETWORK_SECONDS=.1;m.time.monotonic=clock
status=m._supervise(True,False,limit=2)
print(json.dumps({"status":status,"delay_injected":delayed[0]}))
raise SystemExit(status)
'''
        for remaining_work in ("0", ".25"):
            with self.subTest(remaining_work=remaining_work):
                result = subprocess.run([sys.executable, "-I", "-c", script, str(ROOT / "oauth_eval.py"), remaining_work], capture_output=True, text=True, timeout=3)
                self.assertEqual(result.returncode, 0)
                records = [json.loads(line) for line in result.stdout.splitlines()]
                self.assertEqual(records, [{"outcome": "authorized_catalog", "cleanup": "not_needed"}, {"status": 0, "delay_injected": True}])
                self.assertEqual(result.stderr, "")

    def test_cancelled_stream_cleans_up(self):
        original = self.boundary.response
        def interrupt(request):
            if request["path"].endswith("/responses"):
                raise KeyboardInterrupt()
            return original(request)
        self.boundary.response = interrupt
        result = self.run_flow(authorize_only=False, confirmed=True)
        self.assertEqual((result["outcome"], result["cleanup"], result["inference_requests"]), ("cancelled", "confirmed", 1))

    def test_revocation_has_independent_budget_after_exhausted_dispatch_deadline(self):
        original = app._Transport.chunks
        def expire(transport, endpoint, **kwargs):
            if endpoint == "responses":
                transport.deadline = time.monotonic() - 100
            return original(transport, endpoint, **kwargs)
        with mock.patch.object(app._Transport, "chunks", expire):
            result = self.run_flow(authorize_only=False, confirmed=True)
        self.assertEqual((result["outcome"], result["cleanup"]), ("deadline_exceeded", "confirmed"))

    def test_second_dispatch_is_denied_at_transport_boundary(self):
        transport = app._Transport(time.monotonic() + 10)
        with mock.patch.object(app.http.client, "HTTPSConnection", self.boundary.connection):
            self.assertEqual(app._stream(transport.chunks("responses", bearer=ACCESS, payload={}, stream=True)), {"input_tokens": 8, "output_tokens": 7, "total_tokens": 15})
            with self.assertRaisesRegex(app._Failure, "internal_failure"):
                list(transport.chunks("responses", bearer=ACCESS, payload={}, stream=True))
        self.assertEqual(self.paths(), ["/v1/responses"])

    def test_cli_without_operation_does_not_authorize(self):
        run = subprocess.run([sys.executable, "-I", str(ROOT / "oauth_eval.py")], capture_output=True, text=True, timeout=5)
        self.assertEqual(run.returncode, 0)
        self.assertIn("One-shot Raggard OAuth evaluation", run.stdout)
        self.assertNotIn("https://auth.openai.com", run.stdout + run.stderr)

    def test_cli_billing_refusal_reports_listener_not_started(self):
        run = subprocess.run([sys.executable, "-I", str(ROOT / "oauth_eval.py"), "smoke"],
                             capture_output=True, text=True, timeout=5)
        self.assertEqual(run.returncode, 1)
        self.assertEqual(json.loads(run.stdout), {
            "outcome": "billing_confirmation_required", "inference_requests": 0,
            "callback_diagnostics": {"status": "not_started"},
        })
        self.assertEqual(run.stderr, "")

    def test_supervisor_kills_stalled_worker_with_sanitized_status(self):
        script = '''import importlib.util,time,sys
s=importlib.util.spec_from_file_location("e",sys.argv[1]);m=importlib.util.module_from_spec(s);s.loader.exec_module(m)
def hang(**kwargs): time.sleep(20)
m.run_smoke=hang
raise SystemExit(m._supervise(True,False,limit=.1))
'''
        started = time.monotonic()
        result = subprocess.run([sys.executable, "-I", "-c", script, str(ROOT / "oauth_eval.py")], capture_output=True, text=True, timeout=3)
        self.assertEqual(result.returncode, 1)
        self.assertIn('"outcome":"supervisor_timeout"', result.stdout)
        self.assertLess(time.monotonic() - started, 3)
        self.assertEqual(result.stderr, "")


if __name__ == "__main__":
    unittest.main()
