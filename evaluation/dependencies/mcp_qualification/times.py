"""Exercise the local issuer on an initialized MCP-48 session."""

from datetime import datetime
from unittest.mock import patch

import jwt
import probe
import sessions
from cryptography.hazmat.primitives.asymmetric.rsa import generate_private_key
from issuer import Issuer, Reader
from mcp.server.auth.middleware import bearer_auth
from mcp.server.auth.provider import AccessToken

NOW = 1800000010


class Frozen(datetime):
    @classmethod
    def now(cls, tz=None):
        return cls.fromtimestamp(NOW, tz)


class SignedClaims(sessions.SessionOwnership):
    async def test_live_issuer(self):
        key = generate_private_key(public_exponent=65537, key_size=2048)
        binding = (probe.CLIENT, "synthetic")
        readers = {binding: Reader("lab", "alice", frozenset({"query"}))}
        issuer = Issuer(
            probe.ISSUER, probe.RESOURCE, {"lab": key.public_key()}, readers
        )

        def sign(**changes: object) -> str:
            claims = {
                "iss": probe.ISSUER,
                "aud": probe.RESOURCE,
                "client_id": probe.CLIENT,
                "sub": "synthetic",
                "jti": "local",
                "scope": "context:query",
                "iat": NOW - 10,
                "nbf": NOW,
                "exp": NOW + 300,
            }
            return jwt.encode(
                claims | changes,
                key,
                algorithm="RS256",
                headers={"kid": "lab", "typ": "at+jwt"},
            )

        async def verify(token: str) -> AccessToken | None:
            try:
                identity = issuer.verify(token, "query")
            except PermissionError:
                return None
            if identity.session_id in self.verifier.revoked:
                return None
            return AccessToken(
                token=token,
                client_id=probe.CLIENT,
                subject=identity.principal_id,
                resource=issuer.resource,
                expires_at=int(identity.expires_at.timestamp()),
                claims={"iss": issuer.issuer},
                scopes=[probe.READ],
            )

        self.enterContext(patch.object(self.verifier, "verify_token", verify))
        self.enterContext(patch("jwt.api_jwt.datetime", Frozen))
        clock = self.enterContext(patch.object(bearer_auth, "time"))
        clock.time.return_value = NOW
        async with self.app.router.lifespan_context(self.app):
            token = sign()
            session = await self.start(token)
            expected = [(probe.CLIENT, probe.ISSUER, "alice")]

            async def allowed() -> None:
                response = await self.read(token, session, "a")
                self.assertEqual(response.status_code, 200)
                self.assertEqual(
                    response.json()["result"]["content"][0]["text"], "alpha-only"
                )
                self.assertEqual(self.dispatches, expected)

            async def denied(signed: str) -> None:
                response = await self.read(signed, session, "a")
                self.assertEqual(response.status_code, 401)
                self.assertNotIn("alpha-only", response.text)
                self.assertNotIn("bravo-only", response.text)
                self.assertEqual(self.dispatches, expected)

            await allowed()
            changes: list[dict[str, object]] = [
                {"aud": probe.ISSUER},
                {"aud": [probe.RESOURCE]},
                {"nbf": str(NOW)},
                {"nbf": True},
                {"nbf": NOW + 0.75},
                {"nbf": NOW + 1},
                {"iat": NOW + 1},
                {"exp": NOW},
                {"scope": "context:admin"},
            ]
            for change in changes:
                with self.subTest(change=change):
                    await denied(sign(**change))

            grant = readers.pop(binding)
            await denied(token)
            readers[binding] = Reader("lab", "alice", frozenset({"admin"}))
            await denied(token)
            readers[binding] = grant
            expected.append((probe.CLIENT, probe.ISSUER, "alice"))
            await allowed()
            self.verifier.revoked.add("local")
            await denied(token)
