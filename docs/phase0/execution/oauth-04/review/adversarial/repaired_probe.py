"""Independent synthetic probes. No credentials and no external destinations."""
import importlib.util
import http.client
import json
import select
import socket
import sys
import threading
import time
from unittest.mock import patch

source_path = sys.argv[1] if len(sys.argv) > 1 else "/tmp/raggard-oauth-04/review/repaired/oauth_eval.py"
spec = importlib.util.spec_from_file_location("review_oauth", source_path)
oauth = importlib.util.module_from_spec(spec)
spec.loader.exec_module(oauth)


def transport_header_probe(delay):
    listener = socket.socket()
    listener.bind(("127.0.0.1", 0))
    listener.listen(1)
    port = listener.getsockname()[1]

    def server():
        conn, _ = listener.accept()
        with conn:
            raw = b""
            while b"\r\n\r\n" not in raw:
                raw += conn.recv(4096)
            try:
                conn.sendall(b"HTTP/1.1 200 OK\r\n")
                for _ in range(12):
                    time.sleep(delay)
                    conn.sendall(b"X-Probe: synthetic\r\n")
                conn.sendall(b"Content-Type: application/json\r\nContent-Length: 2\r\n\r\n{}")
            except (BrokenPipeError, ConnectionResetError):
                pass
        listener.close()

    thread = threading.Thread(target=server)
    thread.start()
    def local_connection(*args, **kwargs):
        return http.client.HTTPConnection("127.0.0.1", port, timeout=kwargs["timeout"])

    started = time.monotonic()
    with patch.object(oauth, "_NETWORK_SECONDS", 0.1), patch.object(oauth.http.client, "HTTPSConnection", local_connection):
        transport = oauth._Transport(started + 2)
        try:
            transport.json("discovery")
            outcome = "accepted"
        except oauth._Failure as exc:
            outcome = exc.reason
    elapsed = time.monotonic() - started
    thread.join()
    assert outcome == ("deadline_exceeded" if delay else "accepted")
    if delay:
        assert 0.09 <= elapsed < 0.2
    else:
        assert elapsed < 0.1
    return {"configured_total_seconds": 0.1, "actual_elapsed_seconds": round(elapsed, 3), "outcome": outcome, "requests": transport.counts}


def callback_recursion_probe():
    clock = [0.0]
    class Connection:
        def __enter__(self): return self
        def __exit__(self, *args): pass
        def settimeout(self, value): pass
        def recv(self, count): return b"GET /invalid HTTP/1.1\r\nHost: 127.0.0.1:12345\r\n\r\n"
        def sendall(self, content): pass
    class Listener:
        calls = 0
        def settimeout(self, value): pass
        def accept(self):
            self.calls += 1
            if self.calls % 2 == 0:
                clock[0] += 1
                raise socket.timeout()
            return Connection(), ("127.0.0.1", 1)
    attempt = oauth._Attempt.__new__(oauth._Attempt)
    attempt.expires = 600
    attempt.consumed = False
    attempt.socket = Listener()
    def ready(*args):
        clock[0] += 0.01
        return [attempt.socket], [], []
    with patch.object(oauth.time, "monotonic", lambda: clock[0]), patch.object(select, "select", ready):
        try:
            attempt.wait()
            outcome = "accepted"
        except RecursionError:
            outcome = "RecursionError"
        except oauth._Failure as exc:
            outcome = exc.reason
    expected = "RecursionError" if hasattr(attempt, "_wait_idle") else "callback_timeout"
    assert outcome == expected
    assert clock[0] < 600
    return {"configured_callback_seconds": 600, "virtual_elapsed_seconds": round(clock[0], 3), "listener_accept_calls": attempt.socket.calls, "outcome": outcome}


print(json.dumps({"transport_headers_positive": transport_header_probe(0), "transport_headers_slow": transport_header_probe(0.04), "callback_recursion": callback_recursion_probe()}, sort_keys=True))
