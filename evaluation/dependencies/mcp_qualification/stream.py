"""Withdraw a synthetic grant between MCP progress and the final tool result."""

import asyncio
import json
from unittest.mock import patch

import httpx2
import jwt
import probe
import times
from cryptography.hazmat.primitives.asymmetric.rsa import generate_private_key
from issuer import Issuer, Reader
from mcp.server import MCPServer
from mcp.server.auth.middleware import bearer_auth
from mcp.server.auth.middleware.auth_context import get_access_token
from mcp.server.auth.provider import AccessToken
from mcp.server.auth.settings import AuthSettings
from mcp.server.mcpserver import Context
from pydantic import AnyHttpUrl


class Streaming(times.SignedClaims):
    async def test_withdrawal_during_output(self):
        self.enterContext(patch("jwt.api_jwt.datetime", times.Frozen))
        clock = self.enterContext(patch.object(bearer_auth, "time"))
        clock.time.return_value = times.NOW
        key = generate_private_key(public_exponent=65537, key_size=2048)
        binding = (probe.CLIENT, "synthetic")
        reader = Reader("lab", "alice", frozenset({"query"}))
        readers = {binding: reader}
        issuer = Issuer(
            probe.ISSUER, probe.RESOURCE, {"lab": key.public_key()}, readers
        )
        issued_at = times.NOW
        expires_at = issued_at + 300
        token = jwt.encode(
            {
                "iss": issuer.issuer,
                "aud": issuer.resource,
                "client_id": probe.CLIENT,
                "sub": binding[1],
                "jti": "local",
                "scope": "context:query",
                "iat": times.NOW,
                "exp": expires_at,
            },
            key,
            algorithm="RS256",
            headers={"kid": "lab", "typ": "at+jwt"},
        )

        async def verify(signed: str) -> AccessToken | None:
            try:
                identity = issuer.verify(signed, "query")
            except PermissionError:
                return None
            if identity.session_id in self.verifier.revoked:
                return None
            return AccessToken(
                token=signed,
                client_id=probe.CLIENT,
                subject=identity.principal_id,
                resource=issuer.resource,
                expires_at=int(identity.expires_at.timestamp()),
                claims={"iss": issuer.issuer, "tenant": identity.tenant_id},
                scopes=[probe.READ],
            )

        self.enterContext(patch.object(self.verifier, "verify_token", verify))
        server = MCPServer(
            "synthetic-stream",
            token_verifier=self.verifier,
            auth=AuthSettings(
                issuer_url=AnyHttpUrl(issuer.issuer),
                resource_server_url=AnyHttpUrl(issuer.resource),
                validate_token_resource=True,
                required_scopes=[probe.READ],
            ),
        )
        audit: list[str] = []
        delivered = asyncio.Event()
        principal = (probe.CLIENT, probe.ISSUER, reader.principal_id)

        @server.tool()
        async def read_document(ctx: Context) -> str:
            """Return a synthetic document after reporting progress."""
            admitted = get_access_token()
            assert admitted is not None
            self.assertEqual(admitted.subject, reader.principal_id)
            self.assertEqual(
                admitted.claims, {"iss": issuer.issuer, "tenant": reader.tenant_id}
            )
            marker = self.grants[principal]["a"]
            audit.append("admit")
            await ctx.report_progress(1, 2)
            await delivered.wait()
            current = await verify(admitted.token)
            if current != admitted or self.grants.get(principal, {}).get("a") != marker:
                audit.append("deny")
                return "unavailable"
            audit.append("release")
            return marker

        app = server.streamable_http_app(json_response=False, stateless_http=False)

        async def observe(scope, receive, send):
            """Apply the current case only after ASGI accepts the progress event."""

            async def forward(message):
                await send(message)
                if b"notifications/progress" in message.get("body", b""):
                    audit.append("progress")
                    change()
                    audit.append(action)
                    delivered.set()

            await app(scope, receive, forward)

        def rebind() -> None:
            readers[binding] = Reader("other", reader.principal_id, reader.operations)

        def expire() -> None:
            times.NOW = expires_at
            clock.time.return_value = expires_at

        cases = {
            "unchanged": lambda: None,
            "withdraw-reader": lambda: readers.pop(binding),
            "rebind-tenant": rebind,
            "revoke-token": lambda: self.verifier.revoked.add("local"),
            "withdraw-document": lambda: self.grants[principal].pop("a"),
            "remove-grant": lambda: self.grants.pop(principal),
            "expire-token": expire,
        }
        async with (
            app.router.lifespan_context(app),
            httpx2.AsyncClient(
                transport=httpx2.ASGITransport(app=observe),
                base_url="http://127.0.0.1:8000",
                headers=self.http.headers,
                timeout=5,
                trust_env=False,
            ) as client,
            asyncio.timeout(10),
        ):
            self.http = client
            session = await self.start(token)
            for action, change in cases.items():
                with self.subTest(action=action), patch.object(times, "NOW", issued_at):
                    clock.time.return_value = issued_at
                    audit.clear()
                    delivered.clear()
                    readers[binding] = reader
                    self.verifier.revoked.clear()
                    self.grants[principal] = {"a": "alpha-only"}
                    response = await self.send(
                        token,
                        "tools/call",
                        {
                            "name": "read_document",
                            "arguments": {},
                            "_meta": {"progressToken": 1},
                        },
                        session,
                    )
                    self.assertEqual(response.status_code, 200)
                    self.assertTrue(
                        response.headers["content-type"].startswith("text/event-stream")
                    )
                    progress, final = [
                        json.loads(line[5:])
                        for line in response.text.splitlines()
                        if line.startswith("data:")
                    ]
                    self.assertEqual(progress["method"], "notifications/progress")
                    self.assertEqual(
                        progress["params"],
                        {"progressToken": 1, "progress": 1, "total": 2},
                    )
                    self.assertEqual(final["id"], self.seq)
                    self.assertFalse(token in response.text or session in response.text)
                    self.assertNotIn("bravo-only", response.text)
                    if action == "unchanged":
                        expected, decision = "alpha-only", "release"
                    else:
                        expected, decision = "unavailable", "deny"
                        self.assertNotIn("alpha-only", response.text)
                    self.assertEqual(
                        final["result"]["content"], [{"type": "text", "text": expected}]
                    )
                    self.assertEqual(
                        final["result"]["structuredContent"], {"result": expected}
                    )
                    self.assertEqual(audit, ["admit", "progress", action, decision])
