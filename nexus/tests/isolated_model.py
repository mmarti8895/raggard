"""Run a disposable CPU server inside a loopback-only test namespace."""

import hashlib
import http.client
import json
import os
import socket
import subprocess
import sys
import time
from pathlib import Path


def exchange(method, path, body):
    client = http.client.HTTPConnection("127.0.0.1", 18181, timeout=7)
    try:
        client.request(method, path, body, {"Content-Type": "application/json"})
        reply = client.getresponse()
        if reply.status != 200:
            raise RuntimeError(f"Unexpected model status {reply.status}")
        return json.loads(reply.read(16384))
    finally:
        client.close()


def run():
    if socket.if_nameindex() != [(1, "lo")]:
        raise RuntimeError("Use a fresh network namespace")
    subprocess.run(["/usr/sbin/ip", "link", "set", "lo", "up"], check=True, timeout=3)
    os.setgroups([])
    os.setgid(65534)
    os.setuid(65534)
    os.chdir(sys.argv[1])
    with Path("model.gguf").open("rb") as model:
        digest = hashlib.file_digest(model, "sha256").hexdigest()
    if digest != "74a4da8c9fdbcd15bd1f6d01d621410d31c6fc00986f5eb687824e7b93d7a9db":
        raise RuntimeError("Review the model pin")
    command = [
        "./llama-b13368/llama-server",
        "-m",
        "model.gguf",
        "--offline",
        "--no-webui",
        "--no-cache-prompt",
        "--host",
        "127.0.0.1",
        "--port",
        "18181",
        "--alias",
        "qwen2.5-0.5b-instruct-q4_k_m-" + digest,
        "-c",
        "2048",
        "-np",
        "1",
        "-t",
        "4",
    ]
    with subprocess.Popen(
        command,
        env={"LD_LIBRARY_PATH": str(Path("lib/usr/lib/x86_64-linux-gnu").resolve())},
        stdin=subprocess.DEVNULL,
        stdout=subprocess.DEVNULL,
    ) as server:
        try:
            for _ in range(100):
                if server.poll() is not None:
                    raise RuntimeError("Generator stopped during startup")
                try:
                    exchange("GET", "/health", None)
                    break
                except (OSError, RuntimeError):
                    time.sleep(0.1)
            else:
                raise TimeoutError("Generator startup timed out")
            print(
                json.dumps({"interfaces": socket.if_nameindex(), "sha256": digest}),
                flush=True,
            )
            for line in sys.stdin:
                method, path, body = json.loads(line)
                if (method, path) not in {
                    ("GET", "/v1/models"),
                    ("POST", "/v1/chat/completions"),
                }:
                    raise ValueError("Unsupported model request")
                print(json.dumps(exchange(method, path, body)), flush=True)
        finally:
            server.terminate()
            try:
                server.wait(timeout=5)
            except subprocess.TimeoutExpired:
                server.kill()


if __name__ == "__main__":
    run()
