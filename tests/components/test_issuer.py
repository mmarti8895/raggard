"""Use an ephemeral signing key and a fixed issuer clock. No login or network."""

from datetime import datetime
from unittest.mock import patch

import jwt
import pytest
from cryptography.hazmat.primitives.asymmetric.rsa import generate_private_key

from raggard.v1.issuer import Issuer, Reader


@pytest.fixture(scope="module")
def key():
    return generate_private_key(public_exponent=65537, key_size=2048)


BASE = {
    "iss": "https://localhost:8443",
    "aud": "https://localhost:8743/v1",
    "sub": "synthetic",
    "client_id": "client",
    "jti": "request1",
    "iat": 1800000000,
    "exp": 1800000300,
    "scope": "context:query",
}


@pytest.fixture(autouse=True)
def clock():
    class Frozen(datetime):
        @classmethod
        def now(cls, tz=None):
            return cls.fromtimestamp(1800000010, tz)

    with patch("jwt.api_jwt.datetime", Frozen):
        yield


def token(key, *, kid="one", typ="at+jwt", **claims):
    return jwt.encode(
        BASE | claims, key, algorithm="RS256", headers={"kid": kid, "typ": typ}
    )


def policy(key, **options):
    return Issuer(
        options.get("issuer", "https://localhost:8443"),
        options.get("resource", "https://localhost:8743/v1"),
        options.get("keys", {"one": key.public_key()}),
        options.get(
            "readers",
            {("client", "synthetic"): Reader("lab", "user", frozenset({"query"}))},
        ),
    )


def test_only_operator_mapping_grants_local_access(key):
    issuer = policy(key)
    signed = token(key, tenant_id="other", scope="context:query context:admin")
    identity = issuer.verify(signed, "query")
    assert (identity.tenant_id, identity.principal_id, identity.session_id) == (
        "lab",
        "user",
        "request1",
    )
    assert identity.expires_at.timestamp() == BASE["exp"]
    with pytest.raises(PermissionError):
        issuer.verify(signed, "admin")
    with pytest.raises(PermissionError):
        policy(key, readers={}).verify(signed, "query")


def test_token_is_valid_at_not_before_boundary(key):
    signed = token(key, nbf=1800000010)
    assert policy(key).verify(signed, "query").principal_id == "user"


def test_rotation_requires_new_key_and_id(key):
    other = generate_private_key(public_exponent=65537, key_size=2048)
    rotated = policy(key, keys={"two": other.public_key()})
    assert rotated.verify(token(other, kid="two"), "query").principal_id == "user"
    for signed in (token(key), token(key, kid="two"), "bad", "x" * 8193):
        with pytest.raises(PermissionError, match="^Unauthorized$"):
            rotated.verify(signed, "query")


@pytest.mark.parametrize(
    "change",
    [
        {"iss": "https://other"},
        {"aud": "other"},
        {"aud": [BASE["aud"], "other"]},
        {"typ": "JWT"},
        {"client_id": "other"},
        {"sub": "other"},
        {"jti": None},
        {"exp": 1800000010},
        {"exp": "1800000300"},
        {"nbf": 1800000060},
        {"nbf": 1800000010.75},
        {"nbf": True},
        {"nbf": "1800000000"},
        {"iat": 1800000200},
        {"scope": "context:query2"},
        {"scope": ["context:query"]},
        {"exp": 1800005000},
        {"client_id": []},
        {"jti": ""},
    ],
)
def test_wrong_binding_shape_or_lifetime(key, change):
    with pytest.raises(PermissionError, match="^Unauthorized$"):
        policy(key).verify(token(key, **change), "query")


@pytest.mark.parametrize(
    "change", [{"issuer": "http://localhost"}, {"resource": ""}, {"keys": {}}]
)
def test_missing_trust_configuration(key, change):
    with pytest.raises(ValueError):
        policy(key, **change)
