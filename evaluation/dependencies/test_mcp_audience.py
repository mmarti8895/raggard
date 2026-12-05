"""RG-P0-DEPS: synthetic SDK configuration proof, no production verifier."""

import argparse
import importlib.metadata
import json
import sys
import unittest


def deny_external_effects(event, args):
    if event in {"socket.connect", "socket.bind", "socket.getaddrinfo", "subprocess.Popen", "os.system"}:
        raise RuntimeError(f"Forbidden external effect in in-process qualification: {event}")


sys.addaudithook(deny_external_effects)

import httpx2
from mcp.server import MCPServer
from mcp.server.auth.provider import AccessToken
from mcp.server.auth.settings import AuthSettings

RESOURCE = "https://resource.example.invalid/mcp"
ISSUER = "https://issuer.example.invalid"
VALIDATE_RESOURCE = False


class SyntheticVerifier:
    """Supply already-decoded fixtures; deliberately do not check audience here."""

    def __init__(self):
        self.calls = []

    async def verify_token(self, token):
        self.calls.append(token)
        variants = {
            "synthetic-valid": (RESOURCE, 4102444800, ["read:fixture"]),
            "synthetic-wrong": ("https://other.example.invalid/mcp", 4102444800, ["read:fixture"]),
            "synthetic-missing": (None, 4102444800, ["read:fixture"]),
            "synthetic-other-path": ("https://resource.example.invalid/other", 4102444800, ["read:fixture"]),
            "synthetic-expired": (RESOURCE, 1, ["read:fixture"]),
            "synthetic-no-scope": (RESOURCE, 4102444800, []),
        }
        if token not in variants:
            return None
        resource, expires_at, scopes = variants[token]
        return AccessToken(
            token=token,
            client_id="synthetic-client",
            subject="synthetic-subject",
            claims={"iss": ISSUER},
            scopes=scopes,
            expires_at=expires_at,
            resource=resource,
        )


class AudienceConfigurationTests(unittest.IsolatedAsyncioTestCase):
    async def test_http_authentication_blocks_before_tool_dispatch(self):
        self.assertEqual(importlib.metadata.version("mcp"), "2.3.0")
        verifier = SyntheticVerifier()
        dispatches = []
        server = MCPServer(
            "synthetic-audience-qualification",
            token_verifier=verifier,
            auth=AuthSettings(
                issuer_url=ISSUER,
                resource_server_url=RESOURCE,
                validate_token_resource=VALIDATE_RESOURCE,
                required_scopes=["read:fixture"],
            ),
        )

        @server.tool()
        async def read_fixture() -> str:
            """Return a synthetic fixture and record actual tool execution."""
            dispatches.append("synthetic-read")
            return "synthetic dispatch acknowledged"

        app = server.streamable_http_app(json_response=True, stateless_http=True)
        cases = [
            ("positive-before", "synthetic-valid", 200, 1),
            ("wrong-resource", "synthetic-wrong", 401, 0),
            ("missing-resource", "synthetic-missing", 401, 0),
            ("wrong-resource-path", "synthetic-other-path", 401, 0),
            ("unknown-token", "synthetic-unknown", 401, 0),
            ("missing-header", None, 401, 0),
            ("expired-token", "synthetic-expired", 401, 0),
            ("missing-scope", "synthetic-no-scope", 403, 0),
            ("positive-after", "synthetic-valid", 200, 1),
        ]
        async with app.router.lifespan_context(app):
            async with httpx2.AsyncClient(
                transport=httpx2.ASGITransport(app=app),
                base_url="http://127.0.0.1:8000",
                trust_env=False,
                timeout=5,
            ) as client:
                for number, (name, token, expected_status, expected_dispatches) in enumerate(cases, 1):
                    headers = {"accept": "application/json, text/event-stream", "mcp-protocol-version": "2025-11-25"}
                    if token is not None:
                        headers["authorization"] = f"Bearer {token}"
                    before = len(dispatches)
                    response = await client.post(
                        "/mcp",
                        headers=headers,
                        json={"jsonrpc": "2.0", "id": number, "method": "tools/call", "params": {"name": "read_fixture", "arguments": {}}},
                    )
                    delta = len(dispatches) - before
                    print(json.dumps({"case": name, "http_status": response.status_code, "dispatch_delta": delta, "validate_token_resource": VALIDATE_RESOURCE}), flush=True)
                    with self.subTest(case=name):
                        self.assertEqual((response.status_code, delta), (expected_status, expected_dispatches))
                        if expected_status == 200:
                            body = response.json()
                            self.assertFalse(body["result"].get("isError", False))
                            self.assertIn("synthetic dispatch acknowledged", json.dumps(body["result"]))
                        else:
                            self.assertTrue(response.headers.get("www-authenticate", "").startswith("Bearer "))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--validate-resource", choices=("off", "on"), required=True)
    options = parser.parse_args()
    VALIDATE_RESOURCE = options.validate_resource == "on"
    unittest.main(argv=[sys.argv[0]], verbosity=2)
