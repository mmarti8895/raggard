"""In-process Streamable HTTP evaluation with ephemeral synthetic identities."""

import unittest

import httpx2
import jwt
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
from mcp.server import MCPServer
from mcp.server.auth.middleware.auth_context import get_access_token
from mcp.server.auth.provider import AccessToken, principal_components
from mcp.server.auth.settings import AuthSettings
from pydantic import AnyHttpUrl

ISSUER = "https://issuer.example.invalid"
RESOURCE = "https://resource.example.invalid/mcp"
CLIENT = "local-evaluation"
READ = "read:fixture"


class LocalVerifier:
    def __init__(self, public_key):
        self.public_key = public_key
        self.revoked = set()

    async def verify_token(self, token):
        try:
            claims = jwt.decode(
                token,
                self.public_key,
                algorithms=["EdDSA"],
                audience=RESOURCE,
                issuer=ISSUER,
                options={
                    "strict_aud": True,
                    "require": [
                        "iss",
                        "sub",
                        "aud",
                        "exp",
                        "jti",
                        "client_id",
                        "scope",
                    ],
                },
            )
        except (jwt.InvalidTokenError, TypeError, OverflowError):
            return None
        if (
            not claims["sub"]
            or claims["client_id"] != CLIENT
            or not isinstance(claims["scope"], str)
            or type(claims["exp"]) is not int
            or claims["jti"] in self.revoked
        ):
            return None
        return AccessToken(
            token=token,
            client_id=CLIENT,
            subject=claims["sub"],
            resource=claims["aud"],
            expires_at=claims["exp"],
            claims={"iss": claims["iss"]},
            scopes=claims["scope"].split(),
        )


class SignedRequests(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self):
        self.signer = Ed25519PrivateKey.generate()
        self.verifier = LocalVerifier(self.signer.public_key())
        self.grants: dict[tuple[str, str | None, str | None], dict[str, str]] = {
            (CLIENT, ISSUER, "alice"): {"a": "alpha-only"},
            (CLIENT, ISSUER, "bob"): {"b": "bravo-only"},
        }
        self.dispatches: list[tuple[str, str | None, str | None]] = []
        server = MCPServer(
            "synthetic-mcp-48",
            token_verifier=self.verifier,
            auth=AuthSettings(
                issuer_url=AnyHttpUrl(ISSUER),
                resource_server_url=AnyHttpUrl(RESOURCE),
                validate_token_resource=True,
                required_scopes=[READ],
            ),
        )

        @server.tool()
        async def read_document(source: str) -> str:
            """Read a synthetic document using the authenticated principal."""
            identity = get_access_token()
            assert identity is not None
            principal = principal_components(identity)
            self.dispatches.append(principal)
            return self.grants.get(principal, {}).get(source, "unavailable")

        self.app = server.streamable_http_app(json_response=True, stateless_http=False)
        self.http = await self.enterAsyncContext(
            httpx2.AsyncClient(
                transport=httpx2.ASGITransport(app=self.app),
                base_url="http://127.0.0.1:8000",
                headers={
                    "accept": "application/json, text/event-stream",
                    "mcp-protocol-version": "2025-11-25",
                },
                timeout=5,
                trust_env=False,
            )
        )
        self.seq = 0

    def issue(self, subject="alice", signer=None, **changes):
        claims = {
            "iss": ISSUER,
            "aud": RESOURCE,
            "sub": subject,
            "client_id": CLIENT,
            "exp": 4102444800,
            "jti": subject + "-local",
            "scope": READ,
        }
        return jwt.encode(
            {**claims, **changes}, signer or self.signer, algorithm="EdDSA"
        )

    async def send(self, token, method, params, session=None):
        self.seq += 1
        request = {"jsonrpc": "2.0", "method": method, "params": params}
        if method != "notifications/initialized":
            request["id"] = self.seq
        headers = {"authorization": "Bearer " + token}
        if session:
            headers["mcp-session-id"] = session
        return await self.http.post("/mcp", headers=headers, json=request)

    async def start(self, token):
        response = await self.send(
            token,
            "initialize",
            {
                "protocolVersion": "2025-11-25",
                "capabilities": {},
                "clientInfo": {"name": "fixture", "version": "1.0"},
            },
        )
        self.assertEqual(response.status_code, 200)
        session = response.headers["mcp-session-id"]
        ready = await self.send(token, "notifications/initialized", {}, session)
        self.assertEqual(ready.status_code, 202)
        return session

    async def read(self, token, session, source):
        return await self.send(
            token,
            "tools/call",
            {
                "name": "read_document",
                "arguments": {"source": source},
            },
            session,
        )

    async def test_signed_requests(self):
        async with self.app.router.lifespan_context(self.app):
            alice = self.issue()
            session = await self.start(alice)
            for name, token, status in [
                ("issuer", self.issue(iss="https://other.example.invalid"), 401),
                ("signer", self.issue(signer=Ed25519PrivateKey.generate()), 401),
                ("expiry", self.issue(exp=1), 401),
                ("audience", self.issue(aud=ISSUER), 401),
                ("scope", self.issue(scope="other"), 403),
                ("subject", self.issue(subject=""), 401),
                ("expiry-list", self.issue(exp=[]), 401),
                ("client", self.issue(client_id="different"), 401),
                ("scope-type", self.issue(scope=[READ]), 401),
                ("expiry-type", self.issue(exp="4102444800"), 401),
            ]:
                with self.subTest(case=name):
                    response = await self.read(token, session, "a")
                    self.assertEqual(response.status_code, status)
                    self.assertFalse(self.dispatches)
            self.assertEqual((await self.read(alice, session, "a")).status_code, 200)
            self.assertEqual(len(self.dispatches), 1)
            self.verifier.revoked.add("alice-local")
            self.assertEqual((await self.read(alice, session, "a")).status_code, 401)
            self.assertEqual(len(self.dispatches), 1)

    async def test_scoped_reads_and_withdrawal(self):
        async with self.app.router.lifespan_context(self.app):
            tokens = {owner: self.issue(owner) for owner in ("alice", "bob")}
            sessions = {
                owner: await self.start(token) for owner, token in tokens.items()
            }
            self.assertEqual(len(set(sessions.values())), 2)
            for owner, source, other, expected in [
                ("alice", "a", "b", "alpha-only"),
                ("bob", "b", "a", "bravo-only"),
            ]:
                token, session = tokens[owner], sessions[owner]
                response = await self.read(token, session, source)
                self.assertEqual(
                    response.json()["result"]["content"][0]["text"], expected
                )
                principal = (CLIENT, ISSUER, owner)
                self.assertEqual(self.dispatches[-1], principal)
                del self.grants[principal][source]
                for hidden in (source, other, "absent"):
                    result = await self.read(token, session, hidden)
                    self.assertEqual(result.status_code, 200)
                    self.assertTrue(
                        "alpha-only" not in result.text
                        and "bravo-only" not in result.text
                    )
                    self.assertEqual(
                        result.json()["result"]["content"],
                        [{"type": "text", "text": "unavailable"}],
                    )
                closed = await self.http.delete(
                    "/mcp",
                    headers={
                        "authorization": "Bearer " + token,
                        "mcp-session-id": session,
                    },
                )
                self.assertEqual(closed.status_code, 200)
            self.assertEqual(len(self.dispatches), 8)
