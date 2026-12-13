"""RG-P0-OAUTH-04: one-shot, evaluation-only ChatGPT OAuth client.

No production adapter, credential import, refresh, retry, arbitrary input, or paid
key route. The only public operation is run_smoke. CLI runs it in a supervised
child; default CLI action is help. All returned/persisted data is allowlisted.
"""
from __future__ import annotations

import argparse
import base64
import contextlib
import ctypes
import fcntl
import hashlib
import http.client
import importlib.util
import json
import os
from pathlib import Path
import pwd
import re
import resource
import secrets
import select
import signal
import socket
import ssl
import stat
import sys
import time
import uuid
from enum import Enum
from urllib.parse import parse_qsl, urlencode, urlsplit

import jwt

_ISSUER = "https://auth.openai.com"
_RESOURCE = "https://api.openai.com/v1"
_ENDPOINTS = {
    "discovery": _ISSUER + "/.well-known/openid-configuration",
    "authorize": _ISSUER + "/api/accounts/authorize",
    "token": _ISSUER + "/api/accounts/oauth/token",
    "jwks": _ISSUER + "/.well-known/jwks.json",
    "revoke": _ISSUER + "/api/accounts/oauth/revoke",
    "catalog": _RESOURCE + "/models",
    "responses": _RESOURCE + "/responses",
}
_SCOPE = "openid profile email offline_access resource.invoke chatgpt.tokens.use.direct"
_PROMPT = "Reply with exactly RAGGARD_OAUTH_OK."
_EXPECTED = "RAGGARD_OAUTH_OK"
_BODY_MAX = 1024 * 1024
_EVENT_MAX = 65536
_OUTPUT_MAX = 4096
_CALLBACK_SECONDS = 600
_NETWORK_SECONDS = 15
_STREAM_SECONDS = 60
_WORKER_SECONDS = 730
_SUPERVISOR_SECONDS = 750
_SLUG = re.compile(r"[A-Za-z0-9][A-Za-z0-9._:-]{0,127}\Z")
_CLIENT = re.compile(r"[A-Za-z0-9][A-Za-z0-9._:-]{0,249}\Z")
_OUTCOMES = frozenset({
    "authorized_catalog", "completed", "completed_missing_usage", "memory_preflight_failed",
    "registry_failed", "registration_busy", "discovery_rejected", "network_failed",
    "http_rejected", "body_rejected", "callback_timeout", "consent_denied", "callback_rejected",
    "token_rejected", "identity_rejected", "grants_rejected", "catalog_rejected",
    "billing_confirmation_required", "audit_failed", "stream_rejected", "deadline_exceeded",
    "cancelled", "internal_failure", "supervisor_timeout", "worker_failed", "admitted", "network_deadline_exceeded",
})
_WATCHDOG_FD = None
_NETWORK_OPERATIONS = ("discovery", "jwks", "token", "catalog", "responses", "revoke")
_SOURCE_DOC_HASHES = {
    "selected_design": "1ab9ee8d22e47a04079f0526de95cca3d8c59f0104b13119830ac5811960c839",
    "independent_design_review": "a61442d65b1642c0cd158bf5183d0c21d86ba432b26f4126ca2f3c225e2c8093",
    "callback_issuer_contract": "ac2fd72eee4b890093a1c1a315103ca558baf06c1ee864503cbe02282ceab5b0",
}
_PROFILE = {"body": _BODY_MAX, "event": _EVENT_MAX, "output": _OUTPUT_MAX,
            "callback_seconds": _CALLBACK_SECONDS, "network_seconds": _NETWORK_SECONDS,
            "stream_seconds": _STREAM_SECONDS, "worker_seconds": _WORKER_SECONDS,
            "supervisor_seconds": _SUPERVISOR_SECONDS, "inferences": 1, "retries": 0}


class _Failure(Exception):
    def __init__(self, reason):
        self.reason = reason if reason in _OUTCOMES else "internal_failure"
        super().__init__(self.reason)


class _CallbackCategory(Enum):
    ATTEMPT_UNAVAILABLE = "attempt_unavailable"
    REQUEST_FORMAT = "request_format"
    CALLBACK_TARGET = "callback_target"
    HEADER_SHAPE = "header_shape"
    AUTHORITY_OR_BODY = "authority_or_body"
    QUERY_SHAPE = "query_shape"
    DUPLICATE_PARAMETER = "duplicate_parameter"
    UNKNOWN_PARAMETER = "unknown_parameter"
    CODE_SHAPE = "code_shape"
    STATE_SHAPE = "state_shape"
    CLIENT_SHAPE = "client_shape"
    ERROR_SHAPE = "error_shape"
    PROVIDER_TEXT_SHAPE = "provider_text_shape"
    ISSUER_MISMATCH = "issuer_mismatch"
    STATE_MISMATCH = "state_mismatch"
    RESPONSE_CONFLICT = "response_conflict"
    CLIENT_BINDING = "client_binding"
    CONSENT_DENIED = "consent_denied"
    REQUEST_INCOMPLETE = "request_incomplete"
    CONNECTION_ERROR = "connection_error"


class _CallbackRejected(_Failure):
    def __init__(self, category: _CallbackCategory):
        self.category = category
        super().__init__("consent_denied" if category is _CallbackCategory.CONSENT_DENIED else "callback_rejected")


_CALLBACK_SCALAR_CATEGORIES = {
    "code": _CallbackCategory.CODE_SHAPE,
    "state": _CallbackCategory.STATE_SHAPE,
    "client_id": _CallbackCategory.CLIENT_SHAPE,
    "error": _CallbackCategory.ERROR_SHAPE,
}


def _sha(value):
    return hashlib.sha256(value).hexdigest()


def _json_bytes(value):
    return json.dumps(value, separators=(",", ":"), sort_keys=True, allow_nan=False).encode("utf-8")


def _json(raw):
    def pairs(items):
        result = {}
        for key, value in items:
            if key in result:
                raise _Failure("body_rejected")
            result[key] = value
        return result

    def invalid(_):
        raise _Failure("body_rejected")

    if not isinstance(raw, bytes) or len(raw) > _BODY_MAX:
        raise _Failure("body_rejected")
    try:
        value = json.loads(raw.decode("utf-8"), object_pairs_hook=pairs, parse_constant=invalid)
        stack = [(value, 0)]
        count = 0
        while stack:
            item, depth = stack.pop()
            count += 1
            if depth > 16 or count > 20000:
                raise _Failure("body_rejected")
            if isinstance(item, dict):
                stack.extend((v, depth + 1) for v in item.values())
            elif isinstance(item, list):
                stack.extend((v, depth + 1) for v in item)
            elif isinstance(item, float):
                if not float("-inf") < item < float("inf"):
                    raise _Failure("body_rejected")
        return value
    except (UnicodeError, ValueError, TypeError, RecursionError):
        raise _Failure("body_rejected") from None


def _bounded_string(value, limit=16384):
    return isinstance(value, str) and 0 < len(value) <= limit and all(32 < ord(c) < 127 for c in value)


def _integer(value, lo=0, hi=2**31 - 1):
    return type(value) is int and lo <= value <= hi


def _issued_client(value):
    return isinstance(value, str) and _CLIENT.fullmatch(value) is not None and value != "dynamic_agent_client"


def _protect_process():
    resource.setrlimit(resource.RLIMIT_CORE, (0, 0))
    libc = ctypes.CDLL(None, use_errno=True)
    if libc.prctl(4, 0, 0, 0, 0) != 0 or libc.prctl(3, 0, 0, 0, 0) != 0:
        raise _Failure("memory_preflight_failed")
    path = Path(__file__).resolve().with_name("memory_guard.py")
    try:
        spec = importlib.util.spec_from_file_location("raggard_memory_guard", path)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        result = module.protect_process()
        if not isinstance(result, dict):
            raise RuntimeError("memory_preflight_failed")
    except Exception:
        raise _Failure("memory_preflight_failed") from None


def _registry_path():
    return Path(pwd.getpwuid(os.getuid()).pw_dir) / ".local/state/raggard-oauth-evaluation"


def _secure_directory(path):
    path = Path(path)
    if not path.is_absolute() or ".." in path.parts:
        raise _Failure("registry_failed")
    fd = os.open("/", os.O_RDONLY | os.O_DIRECTORY)
    try:
        for i, part in enumerate(path.parts[1:]):
            try:
                next_fd = os.open(part, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW, dir_fd=fd)
            except FileNotFoundError:
                os.mkdir(part, 0o700, dir_fd=fd)
                next_fd = os.open(part, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW, dir_fd=fd)
            info = os.fstat(next_fd)
            unsafe = info.st_uid not in (0, os.getuid()) or (
                info.st_mode & 0o022 and not (info.st_uid == 0 and info.st_mode & stat.S_ISVTX))
            leaf = i == len(path.parts) - 2
            if unsafe or (leaf and (info.st_uid != os.getuid() or stat.S_IMODE(info.st_mode) != 0o700)):
                os.close(next_fd)
                raise _Failure("registry_failed")
            os.close(fd)
            fd = next_fd
        return fd
    except BaseException:
        os.close(fd)
        raise


class _Registry:
    def __init__(self, path):
        self.fd = self.lock = None
        try:
            self.fd = _secure_directory(path)
            self.lock = self._open("registration.lock", os.O_RDWR | os.O_CREAT)
            try:
                fcntl.flock(self.lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
            except BlockingIOError:
                raise _Failure("registration_busy") from None
            record = self._read("registration.json")
            if record is None:
                record = {"host_id": "urn:uuid:" + str(uuid.uuid4()), "label": "eval-1",
                          "issuer": _ISSUER, "client_id": None, "identity_digest": None}
                self.write("registration.json", record)
            self._validate(record)
            self.record = record
        except BaseException:
            self.close()
            raise

    def _open(self, name, flags):
        fd = os.open(name, flags | os.O_NOFOLLOW | os.O_NONBLOCK, 0o600, dir_fd=self.fd)
        info = os.fstat(fd)
        if (not stat.S_ISREG(info.st_mode) or info.st_uid != os.getuid()
                or stat.S_IMODE(info.st_mode) != 0o600 or info.st_nlink != 1):
            os.close(fd)
            raise _Failure("registry_failed")
        return fd

    def _read(self, name):
        try:
            fd = self._open(name, os.O_RDONLY)
        except FileNotFoundError:
            return None
        try:
            data = os.read(fd, 8193)
            if len(data) > 8192:
                raise _Failure("registry_failed")
            return _json(data)
        finally:
            os.close(fd)

    def _validate(self, data):
        if not isinstance(data, dict) or set(data) != {"host_id", "label", "issuer", "client_id", "identity_digest"}:
            raise _Failure("registry_failed")
        try:
            host = data["host_id"]
            if not isinstance(host, str) or host != "urn:uuid:" + str(uuid.UUID(host.removeprefix("urn:uuid:"))):
                raise ValueError()
        except (ValueError, AttributeError):
            raise _Failure("registry_failed") from None
        client = data["client_id"]
        digest = data["identity_digest"]
        if (data["label"] != "eval-1" or data["issuer"] != _ISSUER
                or client is not None and not _issued_client(client)
                or digest is not None and (client is None or not isinstance(digest, str)
                                          or re.fullmatch("[0-9a-f]{64}", digest) is None)):
            raise _Failure("registry_failed")

    def write(self, name, data):
        if not re.fullmatch(r"(?:registration|admission-[0-9a-f]{32}|outcome-[0-9a-f]{32})\.json", name):
            raise _Failure("registry_failed")
        try:
            old = self._open(name, os.O_RDONLY)
        except FileNotFoundError:
            pass
        else:
            os.close(old)
        temporary = ".write-" + secrets.token_hex(16)
        fd = None
        try:
            fd = self._open(temporary, os.O_WRONLY | os.O_CREAT | os.O_EXCL)
            raw = _json_bytes(data)
            if len(raw) > 16384:
                raise _Failure("registry_failed")
            with os.fdopen(fd, "wb", closefd=True) as file:
                fd = None
                file.write(raw)
                file.flush()
                os.fsync(file.fileno())
            os.replace(temporary, name, src_dir_fd=self.fd, dst_dir_fd=self.fd)
            os.fsync(self.fd)
        finally:
            if fd is not None:
                os.close(fd)
            with contextlib.suppress(FileNotFoundError):
                os.unlink(temporary, dir_fd=self.fd)

    def pending_client(self, client):
        if self.record["client_id"] is None:
            record = dict(self.record, client_id=client)
            self.write("registration.json", record)
            self.record = record

    def activate(self, digest):
        old = self.record["identity_digest"]
        if old is not None and not secrets.compare_digest(old, digest):
            raise _Failure("identity_rejected")
        record = dict(self.record, identity_digest=digest)
        self.write("registration.json", record)
        self.record = record

    def close(self):
        for name in ("lock", "fd"):
            fd = getattr(self, name, None)
            if fd is not None:
                os.close(fd)
                setattr(self, name, None)


@contextlib.contextmanager
def _absolute_deadline(deadline):
    remaining = deadline - time.monotonic()
    if remaining <= 0:
        raise _Failure("deadline_exceeded")
    previous_handler = signal.getsignal(signal.SIGALRM)
    previous_timer = signal.getitimer(signal.ITIMER_REAL)
    started = time.monotonic()
    def expired(*_):
        raise _Failure("deadline_exceeded")
    signal.signal(signal.SIGALRM, expired)
    signal.setitimer(signal.ITIMER_REAL, remaining)
    try:
        yield
    finally:
        signal.setitimer(signal.ITIMER_REAL, 0)
        signal.signal(signal.SIGALRM, previous_handler)
        if previous_timer[0] > 0:
            signal.setitimer(signal.ITIMER_REAL, max(.000001, previous_timer[0] - (time.monotonic() - started)), previous_timer[1])


def _network_signal(endpoint, starting):
    if _WATCHDOG_FD is not None:
        frame = ("S" if starting else "F") + str(_NETWORK_OPERATIONS.index(endpoint)) + "\n"
        try:
            if os.write(_WATCHDOG_FD, frame.encode("ascii")) != 3:
                raise _Failure("internal_failure")
        except OSError:
            raise _Failure("internal_failure") from None


class _Transport:
    def __init__(self, deadline):
        self.deadline = deadline
        self.counts = {key: 0 for key in ("discovery", "jwks", "token", "catalog", "responses", "revoke")}
        self.written = dict(self.counts)
        self.write_uncertain = dict(self.counts)
        self.statuses = dict(self.counts)
        self.started = time.monotonic()
        self.status = 0

    def chunks(self, endpoint, *, form=None, payload=None, bearer=None, stream=False):
        if endpoint not in self.counts or self.counts[endpoint] != 0:
            raise _Failure("internal_failure")
        self.counts[endpoint] += 1
        end = min(self.deadline, time.monotonic() + (_STREAM_SECONDS if stream else _NETWORK_SECONDS))
        if end <= time.monotonic():
            raise _Failure("deadline_exceeded")
        parsed = urlsplit(_ENDPOINTS[endpoint])
        conn = None
        headers = {"Accept": "text/event-stream" if stream else "application/json", "Connection": "close"}
        body = None
        if form is not None:
            body = urlencode(form).encode("ascii")
            headers["Content-Type"] = "application/x-www-form-urlencoded"
        if payload is not None:
            body = _json_bytes(payload)
            headers["Content-Type"] = "application/json"
        if bearer is not None:
            if endpoint not in ("catalog", "responses") or not _bounded_string(bearer):
                raise _Failure("token_rejected")
            headers["Authorization"] = "Bearer " + bearer
        method = "POST" if endpoint in ("token", "responses", "revoke") else "GET"
        _network_signal(endpoint, True)
        try:
            with _absolute_deadline(end):
                conn = http.client.HTTPSConnection(parsed.hostname, 443, timeout=min(10, end - time.monotonic()),
                                                   context=ssl.create_default_context())
                self.write_uncertain[endpoint] = 1
                conn.request(method, parsed.path, body=body, headers=headers)
                self.written[endpoint] = 1
                self.write_uncertain[endpoint] = 0
                response = conn.getresponse()
                self.status = response.status if _integer(response.status, 100, 599) else 0
                self.statuses[endpoint] = self.status
                if self.status != 200:
                    raise _Failure("http_rejected")
                all_headers = response.getheaders()
                if len(all_headers) > 40 or sum(len(k) + len(v) for k, v in all_headers) > 16384:
                    raise _Failure("body_rejected")
                lower = {}
                for key, value in all_headers:
                    key = key.lower()
                    if key in lower and key in ("content-length", "content-type", "transfer-encoding", "content-encoding"):
                        raise _Failure("body_rejected")
                    lower[key] = value
                if lower.get("content-encoding", "identity").lower() != "identity":
                    raise _Failure("body_rejected")
                if "transfer-encoding" in lower and (lower["transfer-encoding"].lower() != "chunked" or "content-length" in lower):
                    raise _Failure("body_rejected")
                if "content-length" in lower and (not lower["content-length"].isdigit() or int(lower["content-length"]) > _BODY_MAX):
                    raise _Failure("body_rejected")
                expected = "text/event-stream" if stream else "application/json"
                if endpoint != "revoke" and lower.get("content-type", "").split(";", 1)[0].strip().lower() != expected:
                    raise _Failure("body_rejected")
                total = 0
                while True:
                    remaining = end - time.monotonic()
                    if remaining <= 0:
                        raise _Failure("deadline_exceeded")
                    if conn.sock is not None:
                        conn.sock.settimeout(min(5, remaining))
                    chunk = response.read1(4096)
                    if time.monotonic() > end:
                        raise _Failure("deadline_exceeded")
                    if not chunk:
                        break
                    total += len(chunk)
                    if total > _BODY_MAX:
                        raise _Failure("body_rejected")
                    yield chunk
        except (OSError, http.client.HTTPException, ValueError):
            raise _Failure("network_failed") from None
        finally:
            if conn is not None:
                conn.close()
            _network_signal(endpoint, False)
            body = bearer = None
            headers.clear()

    def json(self, endpoint, **kwargs):
        return _json(b"".join(self.chunks(endpoint, **kwargs)))


def _discovery(transport):
    data = transport.json("discovery")
    expected = {"issuer": _ISSUER, "authorization_endpoint": _ENDPOINTS["authorize"],
                "token_endpoint": _ENDPOINTS["token"], "jwks_uri": _ENDPOINTS["jwks"],
                "revocation_endpoint": _ENDPOINTS["revoke"]}
    if not isinstance(data, dict) or any(data.get(k) != v for k, v in expected.items()):
        raise _Failure("discovery_rejected")
    for key, required in (("id_token_signing_alg_values_supported", "RS256"),
                          ("code_challenge_methods_supported", "S256"),
                          ("token_endpoint_auth_methods_supported", "none"),
                          ("response_types_supported", "code")):
        if not isinstance(data.get(key), list) or required not in data[key]:
            raise _Failure("discovery_rejected")
    return _sha(_json_bytes(expected))


class _Attempt:
    def __init__(self, registry):
        self.state = secrets.token_urlsafe(32)
        self.nonce = secrets.token_urlsafe(32)
        self.verifier = secrets.token_urlsafe(64)
        self.client = registry.record["client_id"]
        self.host_id = registry.record["host_id"]
        self.expires = time.monotonic() + _CALLBACK_SECONDS
        self.consumed = False
        self.rejections = {category.value: 0 for category in _CallbackCategory}
        self.socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.socket.bind(("127.0.0.1", 0))
        self.socket.listen(4)
        self.authority = "127.0.0.1:" + str(self.socket.getsockname()[1])
        self.redirect = "http://" + self.authority + "/auth/callback"

    def url(self):
        params = {"client_id": self.client or "dynamic_agent_client", "ext_agent_host_id": self.host_id,
                  "response_type": "code", "redirect_uri": self.redirect, "scope": _SCOPE,
                  "resource": _RESOURCE, "state": self.state, "nonce": self.nonce,
                  "code_challenge_method": "S256", "code_challenge": base64.urlsafe_b64encode(
                      hashlib.sha256(self.verifier.encode("ascii")).digest()).rstrip(b"=").decode("ascii")}
        if self.client is None:
            params["agent_name_hint"] = "Raggard"
        return _ENDPOINTS["authorize"] + "?" + urlencode(params)

    def parse(self, raw):
        if self.consumed or time.monotonic() >= self.expires:
            raise _CallbackRejected(_CallbackCategory.ATTEMPT_UNAVAILABLE)
        category = _CallbackCategory.REQUEST_FORMAT
        try:
            if not raw.endswith(b"\r\n\r\n") or len(raw) > 8192:
                raise ValueError()
            lines = raw.decode("ascii").split("\r\n")
            method, target, version = lines[0].split(" ")
            if method != "GET" or version not in ("HTTP/1.0", "HTTP/1.1") or len(target) > 4096:
                raise ValueError()
            category = _CallbackCategory.CALLBACK_TARGET
            if not target.startswith("/auth/callback?") or "#" in target or re.search(r"%(?![0-9a-fA-F]{2})", target):
                raise ValueError()
            category = _CallbackCategory.HEADER_SHAPE
            headers = {}
            if len(lines) > 43:
                raise ValueError()
            for line in lines[1:-2]:
                key, value = line.split(":", 1)
                if not re.fullmatch(r"[A-Za-z0-9-]+", key) or key.lower() in headers:
                    raise ValueError()
                headers[key.lower()] = value.strip()
            category = _CallbackCategory.AUTHORITY_OR_BODY
            if (headers.get("host") != self.authority or "transfer-encoding" in headers
                    or headers.get("content-length", "0") != "0"):
                raise ValueError()
            category = _CallbackCategory.QUERY_SHAPE
            pairs = parse_qsl(target.split("?", 1)[1], keep_blank_values=True, strict_parsing=True,
                              max_num_fields=8, encoding="utf-8", errors="strict")
            params = dict(pairs)
            category = _CallbackCategory.DUPLICATE_PARAMETER
            if len(params) != len(pairs):
                raise ValueError()
            category = _CallbackCategory.UNKNOWN_PARAMETER
            if not set(params) <= {"code", "state", "client_id", "scope", "error", "error_description", "error_uri", "iss"}:
                raise ValueError()
            category = _CallbackCategory.ISSUER_MISMATCH
            if "iss" in params and params["iss"] != _ISSUER:
                raise ValueError()
            for key, value in params.items():
                if key in _CALLBACK_SCALAR_CATEGORIES and not _bounded_string(value, 2048):
                    category = _CALLBACK_SCALAR_CATEGORIES[key]
                    raise ValueError()
            category = _CallbackCategory.PROVIDER_TEXT_SHAPE
            if any(len(v) > 2048 or any(ord(c) < 32 or ord(c) == 127 for c in v)
                   for k, v in params.items() if k in ("scope", "error_description", "error_uri")):
                raise ValueError()
            category = _CallbackCategory.STATE_MISMATCH
            if not secrets.compare_digest(params.get("state", ""), self.state):
                raise ValueError()
            category = _CallbackCategory.RESPONSE_CONFLICT
            if "error" in params:
                if "code" in params or "client_id" in params:
                    raise ValueError()
                self.consumed = True
                raise _CallbackRejected(_CallbackCategory.CONSENT_DENIED)
            if "code" not in params or any(k.startswith("error") for k in params):
                raise ValueError()
            category = _CallbackCategory.CLIENT_BINDING
            client = params.get("client_id", self.client)
            if not _issued_client(client) or self.client is not None and client != self.client:
                raise ValueError()
            self.consumed = True
            return params["code"], client
        except (ValueError, UnicodeError, TypeError):
            raise _CallbackRejected(category) from None

    def wait(self):
        for _ in range(100):
            remaining = self.expires - time.monotonic()
            if remaining <= 0 or not select.select([self.socket], [], [], remaining)[0]:
                break
            self.socket.settimeout(min(1, self.expires - time.monotonic()))
            try:
                conn, address = self.socket.accept()
            except socket.timeout:
                continue
            with conn:
                try:
                    conn.settimeout(min(2, remaining))
                    raw = b""
                    started = time.monotonic()
                    while b"\r\n\r\n" not in raw:
                        if len(raw) >= 8192 or time.monotonic() - started > 2:
                            raise _CallbackRejected(_CallbackCategory.REQUEST_INCOMPLETE)
                        chunk = conn.recv(min(1024, 8193 - len(raw)))
                        if not chunk:
                            raise _CallbackRejected(_CallbackCategory.REQUEST_INCOMPLETE)
                        raw += chunk
                    result = self.parse(raw)
                except _Failure as exc:
                    if isinstance(exc, _CallbackRejected):
                        key = exc.category.value
                        self.rejections[key] = min(100, self.rejections[key] + 1)
                    self.reply(conn, False)
                    if self.consumed:
                        raise
                    continue
                except OSError:
                    key = _CallbackCategory.CONNECTION_ERROR.value
                    self.rejections[key] = min(100, self.rejections[key] + 1)
                    continue
                self.reply(conn, True)
                return result
        raise _Failure("callback_timeout")

    @staticmethod
    def reply(conn, accepted):
        content = b"Authorization received. Return to the terminal." if accepted else b"Authorization callback rejected."
        status = b"200 OK" if accepted else b"400 Bad Request"
        response = (b"HTTP/1.1 " + status + b"\r\nContent-Type: text/plain; charset=utf-8\r\n"
                    b"Cache-Control: no-store\r\nContent-Security-Policy: default-src 'none'; frame-ancestors 'none'\r\n"
                    b"Referrer-Policy: no-referrer\r\nConnection: close\r\nContent-Length: "
                    + str(len(content)).encode() + b"\r\n\r\n" + content)
        with contextlib.suppress(OSError):
            conn.sendall(response)

    def close(self):
        self.socket.close()
        self.state = self.nonce = self.verifier = ""


def _handoff(url):
    print("Continue with ChatGPT. Open this fresh URL in a browser on this computer:", flush=True)
    print(url, flush=True)
    print("Waiting for browser consent. Do not paste callback URLs or credentials.", flush=True)


def _verify_identity(token, jwks, client, nonce):
    try:
        parts = token.split(".")
        if len(parts) != 3:
            raise ValueError()
        decoded = []
        for part in parts[:2]:
            if not re.fullmatch(r"[A-Za-z0-9_-]+", part):
                raise ValueError()
            decoded.append(_json(base64.urlsafe_b64decode(part + "=" * (-len(part) % 4))))
        header, claims = decoded
        if (not isinstance(header, dict) or not isinstance(claims, dict)
                or not set(header) <= {"alg", "kid", "typ"} or header.get("alg") != "RS256"
                or not _bounded_string(header.get("kid"), 200)
                or header.get("typ", "JWT") != "JWT"):
            raise ValueError()
        if not isinstance(jwks, dict) or not isinstance(jwks.get("keys"), list) or len(jwks["keys"]) > 32:
            raise ValueError()
        keys = [key for key in jwks["keys"] if isinstance(key, dict) and key.get("kid") == header["kid"]]
        if len(keys) != 1:
            raise ValueError()
        key = keys[0]
        if (key.get("kty") != "RSA" or key.get("use", "sig") != "sig" or key.get("alg", "RS256") != "RS256"
                or key.get("key_ops", ["verify"]) != ["verify"] or any(k in key for k in ("d", "p", "q", "jku", "x5u"))):
            raise ValueError()
        public = jwt.algorithms.RSAAlgorithm.from_jwk(key)
        if not 2048 <= public.key_size <= 8192:
            raise ValueError()
        for field in ("iat", "exp"):
            if not _integer(claims.get(field), 1, 2**53 - 1):
                raise ValueError()
        if "nbf" in claims and not _integer(claims["nbf"], 1, 2**53 - 1):
            raise ValueError()
        if claims["exp"] <= claims["iat"] or claims["exp"] - claims["iat"] > 86400:
            raise ValueError()
        audiences = claims.get("aud")
        if isinstance(audiences, list):
            if (not audiences or len(audiences) > 10 or len(set(audiences)) != len(audiences)
                    or not all(_bounded_string(a, 250) for a in audiences)
                    or len(audiences) > 1 and claims.get("azp") != client):
                raise ValueError()
        elif not isinstance(audiences, str):
            raise ValueError()
        if "azp" in claims and claims["azp"] != client:
            raise ValueError()
        if not _bounded_string(claims.get("sub"), 1024) or not _bounded_string(claims.get("nonce"), 200):
            raise ValueError()
        verified = jwt.decode(token, public, algorithms=["RS256"], audience=client, issuer=_ISSUER, leeway=15,
                              options={"require": ["iss", "aud", "exp", "iat", "sub", "nonce"]})
        if not secrets.compare_digest(verified["nonce"], nonce):
            raise ValueError()
        return _sha(b"raggard-oauth-identity-v1\0" + _json_bytes([_ISSUER, client, verified["sub"]]))
    except (Exception,):
        raise _Failure("identity_rejected") from None


def _validate_tokens(data):
    if (not isinstance(data, dict) or not isinstance(data.get("token_type"), str) or data["token_type"].lower() != "bearer"
            or not _bounded_string(data.get("access_token")) or not _bounded_string(data.get("id_token"), 32768)
            or not _integer(data.get("expires_in"), 1, 86400)
            or "refresh_token" in data and not _bounded_string(data["refresh_token"])):
        raise _Failure("token_rejected")
    granted = data.get("scope")
    if not isinstance(granted, str) or len(granted) > 2048 or not {"resource.invoke", "chatgpt.tokens.use.direct"} <= set(granted.split(" ")):
        raise _Failure("grants_rejected")


def _model(data):
    if not isinstance(data, dict) or not isinstance(data.get("models"), list) or len(data["models"]) > 1000:
        raise _Failure("catalog_rejected")
    for item in data["models"]:
        if not isinstance(item, dict):
            raise _Failure("catalog_rejected")
        if item.get("visibility") == "list":
            slug = item.get("slug")
            if not isinstance(slug, str) or not _SLUG.fullmatch(slug):
                raise _Failure("catalog_rejected")
            return slug
    raise _Failure("catalog_rejected")


def _usage(value):
    if value is None:
        return None
    keys = ("input_tokens", "output_tokens", "total_tokens")
    if not isinstance(value, dict) or not all(_integer(value.get(k), 0, 10**9) for k in keys):
        raise _Failure("stream_rejected")
    result = {k: value[k] for k in keys}
    if result["input_tokens"] + result["output_tokens"] != result["total_tokens"]:
        raise _Failure("stream_rejected")
    return result


def _stream(chunks):
    pending = b""
    data_lines = []
    event_name = None
    event_bytes = total = events = 0
    text = ""
    terminal = False
    done = False
    usage = None
    for chunk in chunks:
        total += len(chunk)
        if total > _BODY_MAX:
            raise _Failure("stream_rejected")
        pending += chunk
        if len(pending) > _EVENT_MAX and b"\n" not in pending:
            raise _Failure("stream_rejected")
        while b"\n" in pending:
            line, pending = pending.split(b"\n", 1)
            if line.endswith(b"\r"):
                line = line[:-1]
            if b"\r" in line or len(line) > _EVENT_MAX:
                raise _Failure("stream_rejected")
            event_bytes += len(line) + 1
            if event_bytes > _EVENT_MAX:
                raise _Failure("stream_rejected")
            if line:
                if line.startswith(b":"):
                    continue
                field, sep, value = line.partition(b":")
                if value.startswith(b" "):
                    value = value[1:]
                if not sep or field not in (b"data", b"event"):
                    raise _Failure("stream_rejected")
                if field == b"data":
                    data_lines.append(value)
                else:
                    if event_name is not None:
                        raise _Failure("stream_rejected")
                    event_name = value
                continue
            if not data_lines:
                event_name = None
                event_bytes = 0
                continue
            events += 1
            if events > 2048 or done:
                raise _Failure("stream_rejected")
            raw = b"\n".join(data_lines)
            data_lines = []
            event_bytes = 0
            if raw == b"[DONE]":
                if not terminal:
                    raise _Failure("stream_rejected")
                done = True
                event_name = None
                continue
            event = _json(raw)
            if not isinstance(event, dict) or not isinstance(event.get("type"), str):
                raise _Failure("stream_rejected")
            kind = event["type"]
            if event_name is not None and event_name != kind.encode("utf-8"):
                raise _Failure("stream_rejected")
            event_name = None
            if terminal or kind in ("error", "response.failed", "response.incomplete", "response.cancelled"):
                raise _Failure("stream_rejected")
            if kind == "response.output_text.delta":
                delta = event.get("delta")
                if not isinstance(delta, str):
                    raise _Failure("stream_rejected")
                text += delta
                if len(text.encode("utf-8")) > _OUTPUT_MAX:
                    raise _Failure("stream_rejected")
            elif kind == "response.completed":
                response = event.get("response")
                if not isinstance(response, dict) or response.get("status") != "completed" or response.get("error") is not None or response.get("incomplete_details") is not None:
                    raise _Failure("stream_rejected")
                output = response.get("output")
                if not isinstance(output, list) or not output or len(output) > 10:
                    raise _Failure("stream_rejected")
                final_text = ""
                for item in output:
                    if not isinstance(item, dict) or item.get("type") not in ("message", "reasoning"):
                        raise _Failure("stream_rejected")
                    if item["type"] == "reasoning":
                        continue
                    if item.get("role") != "assistant" or not isinstance(item.get("content"), list):
                        raise _Failure("stream_rejected")
                    for part in item["content"]:
                        if not isinstance(part, dict) or part.get("type") != "output_text" or not isinstance(part.get("text"), str):
                            raise _Failure("stream_rejected")
                        final_text += part["text"]
                        if len(final_text.encode("utf-8")) > _OUTPUT_MAX:
                            raise _Failure("stream_rejected")
                if text != _EXPECTED or final_text != _EXPECTED:
                    raise _Failure("stream_rejected")
                usage = _usage(response.get("usage"))
                terminal = True
            elif kind not in {"response.created", "response.in_progress", "response.output_item.added",
                              "response.content_part.added", "response.output_text.done", "response.content_part.done",
                              "response.output_item.done", "response.reasoning_summary_part.added", "response.reasoning_summary_text.delta",
                              "response.reasoning_summary_text.done", "response.reasoning_summary_part.done"}:
                raise _Failure("stream_rejected")
    if pending or data_lines or event_name is not None or not terminal:
        raise _Failure("stream_rejected")
    return usage


def _audit_record(run_id, transport, outcome, cleanup, *, model=None, usage=None, metadata_hash=None, phase="outcome", confirmed=False, callback_diagnostics=None):
    if outcome not in _OUTCOMES or cleanup not in ("not_needed", "confirmed", "unconfirmed"):
        raise _Failure("audit_failed")
    record = {"task_id": "RG-P0-OAUTH-04", "run_id": run_id, "phase": phase, "outcome": outcome,
              "cleanup": cleanup, "request_attempts": dict(transport.counts),
              "request_writes_completed": dict(transport.written), "request_writes_uncertain": dict(transport.write_uncertain),
              "http_status": dict(transport.statuses), "elapsed_ms": int((time.monotonic() - transport.started) * 1000),
              "provider_generation_cap": "deferred", "paid_cost": "unknown", "billing_verified": False,
              "plan_only_operator_confirmed": confirmed, "input_sha256": _sha(_PROMPT.encode()),
              "profile_sha256": _sha(_json_bytes(_PROFILE)), "source_doc_hashes": _SOURCE_DOC_HASHES,
              "model_slug": model, "model_sha256": _sha(model.encode()) if model else None,
              "metadata_sha256": metadata_hash, "usage": usage,
              "callback_diagnostics": callback_diagnostics if callback_diagnostics is not None else {"status": "not_started"}}
    return record


def run_smoke(*, authorize_only=True, confirm_plan_only=False):
    """Authorize, validate and catalog; optionally perform one fixed synthetic call.

    Hard native/DNS deadlines require the live CLI's credential-free supervisor.
    This operation runs on the main thread for scoped POSIX signal deadlines. Boolean
    confirmation is an operator statement, never authoritative billing proof.
    """
    registry = attempt = tokens = None
    transport = _Transport(time.monotonic() + _WORKER_SECONDS)
    run_id = uuid.uuid4().hex
    outcome = "internal_failure"
    cleanup = "not_needed"
    model = usage = metadata_hash = client = None
    callback_diagnostics = None
    token_deadline = 0
    try:
        if type(authorize_only) is not bool or type(confirm_plan_only) is not bool:
            raise _Failure("internal_failure")
        if not authorize_only and not confirm_plan_only:
            raise _Failure("billing_confirmation_required")
        try:
            _protect_process()
        except Exception:
            raise _Failure("memory_preflight_failed") from None
        try:
            registry = _Registry(_registry_path())
        except _Failure:
            raise
        except Exception:
            raise _Failure("registry_failed") from None
        if not authorize_only and registry.record["identity_digest"] is None:
            raise _Failure("billing_confirmation_required")
        metadata_hash = _discovery(transport)
        jwks = transport.json("jwks")
        attempt = _Attempt(registry)
        callback_diagnostics = {"status": "available", "rejections": attempt.rejections}
        _handoff(attempt.url())
        code, client = attempt.wait()
        registry.pending_client(client)
        try:
            tokens = transport.json("token", form={"grant_type": "authorization_code", "client_id": client,
                                    "code": code, "code_verifier": attempt.verifier,
                                    "redirect_uri": attempt.redirect, "resource": _RESOURCE})
        finally:
            code = None
        _validate_tokens(tokens)
        token_deadline = time.monotonic() + tokens["expires_in"]
        digest = _verify_identity(tokens["id_token"], jwks, client, attempt.nonce)
        registry.activate(digest)
        tokens.pop("id_token", None)
        attempt.close()
        attempt = None
        if time.monotonic() >= token_deadline:
            raise _Failure("token_rejected")
        model = _model(transport.json("catalog", bearer=tokens["access_token"]))
        if authorize_only:
            outcome = "authorized_catalog"
        else:
            admission = _audit_record(run_id, transport, "admitted", cleanup, model=model,
                                      metadata_hash=metadata_hash, phase="admission", confirmed=confirm_plan_only,
                                      callback_diagnostics=callback_diagnostics)
            try:
                registry.write("admission-" + run_id + ".json", admission)
            except Exception:
                raise _Failure("audit_failed") from None
            if time.monotonic() + _STREAM_SECONDS >= token_deadline:
                raise _Failure("token_rejected")
            chunks = transport.chunks("responses", bearer=tokens["access_token"], stream=True,
                                      payload={"model": model, "input": [{"role": "user", "content": _PROMPT}],
                                               "store": False, "stream": True})
            try:
                usage = _stream(chunks)
            finally:
                chunks.close()
            outcome = "completed" if usage is not None else "completed_missing_usage"
    except _Failure as exc:
        outcome = exc.reason
    except (KeyboardInterrupt, SystemExit):
        outcome = "cancelled"
    except Exception:
        outcome = "internal_failure"
    finally:
        if attempt is not None:
            attempt.close()
        if transport.counts["token"]:
            cleanup = "unconfirmed"
        refresh = tokens.get("refresh_token") if isinstance(tokens, dict) else None
        if client is not None and _bounded_string(refresh):
            cleanup = "unconfirmed"
            try:
                transport.deadline = time.monotonic() + _NETWORK_SECONDS
                response = b"".join(transport.chunks("revoke", form={"token": refresh,
                                       "token_type_hint": "refresh_token", "client_id": client}))
                if response == b"":
                    cleanup = "confirmed"
            except BaseException:
                pass
        refresh = None
        if isinstance(tokens, dict):
            tokens.clear()
        tokens = None
        result = _audit_record(run_id, transport, outcome, cleanup, model=model, usage=usage,
                               metadata_hash=metadata_hash, confirmed=confirm_plan_only,
                               callback_diagnostics=callback_diagnostics)
        if registry is not None:
            try:
                registry.write("outcome-" + run_id + ".json", result)
            except Exception:
                result["outcome"] = "audit_failed"
            finally:
                registry.close()
    result["inference_requests"] = transport.written["responses"]
    return result


@contextlib.contextmanager
def _supervisor_signals():
    """Queue cancellation through fork setup; keep cleanup immune to repeats."""
    signals = (signal.SIGTERM, signal.SIGINT)
    previous_mask = signal.pthread_sigmask(signal.SIG_BLOCK, signals)
    previous_handlers = {}
    cancelled = False

    def cancel(*_):
        nonlocal cancelled
        cancelled = True

    try:
        for signum in signals:
            previous_handlers[signum] = signal.getsignal(signum)
            signal.signal(signum, cancel)
        yield lambda: cancelled, previous_mask
    finally:
        signal.pthread_sigmask(signal.SIG_BLOCK, signals)
        for signum, handler in previous_handlers.items():
            signal.signal(signum, handler)
        signal.pthread_sigmask(signal.SIG_SETMASK, previous_mask)


def _supervise(authorize_only, confirmed, *, limit=_SUPERVISOR_SECONDS):
    global _WATCHDOG_FD
    with _supervisor_signals() as (cancelled, previous_mask):
        read_fd, write_fd = os.pipe2(os.O_CLOEXEC | os.O_NONBLOCK)
        try:
            pid = os.fork()
        except BaseException:
            os.close(read_fd)
            os.close(write_fd)
            raise
        if pid == 0:
            os.close(read_fd)
            _WATCHDOG_FD = write_fd
            try:
                os.environ.clear()
                os.umask(0o077)
                os.chdir("/")
                interrupted = False

                def interrupt_worker(*_):
                    nonlocal interrupted
                    if not interrupted:
                        interrupted = True
                        raise KeyboardInterrupt()

                signal.signal(signal.SIGTERM, interrupt_worker)
                signal.signal(signal.SIGINT, interrupt_worker)
                signal.pthread_sigmask(signal.SIG_SETMASK, previous_mask)
                result = run_smoke(authorize_only=authorize_only, confirm_plan_only=confirmed)
                print(json.dumps(result, sort_keys=True), flush=True)
                if result["cleanup"] == "unconfirmed":
                    print("Remote revocation unconfirmed. Disconnect the app in https://chatgpt.com/settings/usage", flush=True)
                os._exit(0 if result["outcome"] in ("authorized_catalog", "completed", "completed_missing_usage") else 1)
            except BaseException:
                print('{"outcome":"worker_failed","cleanup":"unconfirmed","callback_diagnostics":{"status":"unavailable"}}', flush=True)
                os._exit(1)
        os.close(write_fd)
        deadline = time.monotonic() + limit
        network_deadline = None
        active = None
        pending = b""
        frames = 0

        def stop(outcome):
            with contextlib.suppress(ProcessLookupError):
                os.kill(pid, signal.SIGKILL)
            os.waitpid(pid, 0)
            print(json.dumps({"outcome": outcome, "cleanup": "unconfirmed", "request_completion": "unknown",
                              "active_operation": active, "callback_diagnostics": {"status": "unavailable"}}, separators=(",", ":")), flush=True)
            print("Disconnect the app in https://chatgpt.com/settings/usage", flush=True)
            return 1

        pipe_closed = False
        try:
            signal.pthread_sigmask(signal.SIG_SETMASK, previous_mask)
            while True:
                if cancelled():
                    raise KeyboardInterrupt()
                now = time.monotonic()
                child, status = os.waitpid(pid, os.WNOHANG)
                if child:
                    return os.waitstatus_to_exitcode(status)
                while not pipe_closed and select.select([read_fd], [], [], 0)[0]:
                    data = os.read(read_fd, 64)
                    if not data:
                        pipe_closed = True
                        break
                    pending += data
                    if len(pending) > 64:
                        return stop("worker_failed")
                    while len(pending) >= 3:
                        frame, pending = pending[:3], pending[3:]
                        frames += 1
                        if frames > 12 or re.fullmatch(b"[SF][0-5]\n", frame) is None:
                            return stop("worker_failed")
                        operation = _NETWORK_OPERATIONS[frame[1] - ord("0")]
                        if frame[0] == ord("S"):
                            if active is not None:
                                return stop("worker_failed")
                            active = operation
                            network_deadline = time.monotonic() + (_STREAM_SECONDS if operation == "responses" else _NETWORK_SECONDS)
                        else:
                            if active != operation:
                                return stop("worker_failed")
                            active = network_deadline = None
                if now >= deadline:
                    return stop("supervisor_timeout")
                if network_deadline is not None and now >= network_deadline:
                    return stop("network_deadline_exceeded")
                wait = min(.05, deadline - now)
                if network_deadline is not None:
                    wait = min(wait, network_deadline - now)
                if pipe_closed:
                    time.sleep(max(0, wait))
                else:
                    select.select([read_fd], [], [], max(0, wait))
        except KeyboardInterrupt:
            with contextlib.suppress(ProcessLookupError):
                os.kill(pid, signal.SIGTERM)
            deadline = time.monotonic() + _NETWORK_SECONDS + 1
            while time.monotonic() < deadline:
                child, status = os.waitpid(pid, os.WNOHANG)
                if child:
                    return 1
                time.sleep(.05)
            return stop("cancelled")
        finally:
            os.close(read_fd)


def _main():
    parser = argparse.ArgumentParser(description="One-shot Raggard OAuth evaluation. No credential import or persistence.")
    parser.add_argument("operation", nargs="?", choices=("smoke",))
    parser.add_argument("--authorize-only", action="store_true", help="Authorize, verify catalog, revoke; no inference.")
    parser.add_argument("--confirm-plan-only-no-paid-credits", action="store_true",
                        help="Operator confirms plan usage enabled and paid-credit spillover disabled; billing remains unverified.")
    args = parser.parse_args()
    if args.operation is None:
        parser.print_help()
        return 0
    if not args.authorize_only and not args.confirm_plan_only_no_paid_credits:
        print('{"outcome":"billing_confirmation_required","inference_requests":0,"callback_diagnostics":{"status":"not_started"}}')
        return 1
    return _supervise(args.authorize_only, args.confirm_plan_only_no_paid_credits)


if __name__ == "__main__":
    raise SystemExit(_main())
