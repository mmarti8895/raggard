"""Resource-side checks for a configured local OpenID Connect issuer."""

from collections.abc import Mapping
from dataclasses import dataclass
from datetime import UTC, datetime

import jwt
from cryptography.hazmat.primitives.asymmetric.rsa import RSAPublicKey


@dataclass(frozen=True)
class Reader:
    tenant_id: str
    principal_id: str
    operations: frozenset[str]


@dataclass(frozen=True)
class AuthenticatedIdentity:
    tenant_id: str
    principal_id: str
    session_id: str
    expires_at: datetime
    method: str = "oidc-access-token"


@dataclass(frozen=True)
class Issuer:
    issuer: str
    resource: str
    keys: Mapping[str, RSAPublicKey]
    readers: Mapping[tuple[str, str], Reader]

    def __post_init__(self) -> None:
        if (
            not self.issuer.startswith("https://")
            or not self.resource.startswith("https://")
            or not self.keys
        ):
            raise ValueError("Configure issuer, API resource and signing keys")

    def verify(self, token: str, operation: str) -> AuthenticatedIdentity:
        """Verify again at disclosure with the current policy and key set."""
        try:
            if len(token) > 8192:
                raise ValueError
            header = jwt.get_unverified_header(token)
            key = self.keys[header["kid"]]
            result = jwt.decode_complete(
                token,
                key,
                algorithms=["RS256"],
                audience=self.resource,
                issuer=self.issuer,
                options={
                    "strict_aud": True,
                    "require": ["exp", "iat", "sub", "client_id", "jti", "scope"],
                },
            )
            claims = result["payload"]
            reader = self.readers[claims["client_id"], claims["sub"]]
            if (
                result["header"].get("typ") != "at+jwt"
                or type(claims["exp"]) is not int
                or type(claims["iat"]) is not int
                or ("nbf" in claims and type(claims["nbf"]) is not int)
                or not 0 < claims["exp"] - claims["iat"] <= 3600
                or not claims["jti"]
                or not isinstance(claims["scope"], str)
                or f"context:{operation}" not in claims["scope"].split(" ")
                or operation not in reader.operations
            ):
                raise ValueError
            return AuthenticatedIdentity(
                reader.tenant_id,
                reader.principal_id,
                claims["jti"],
                datetime.fromtimestamp(claims["exp"], UTC),
            )
        except (
            jwt.PyJWTError,
            KeyError,
            TypeError,
            ValueError,
            OverflowError,
            RecursionError,
        ):
            raise PermissionError("Unauthorized") from None
