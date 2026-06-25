from datetime import timedelta

import jwt
import pytest

from app.core.security import (
    ACCESS_TOKEN_TYPE,
    ALGORITHM,
    REFRESH_TOKEN_TYPE,
    create_access_token,
    create_refresh_token,
    decode_token,
    hash_password,
    verify_password,
)

# ---------------------------------------------------------------------------
# Password hashing
# ---------------------------------------------------------------------------


class TestPasswordHashing:
    def test_hash_returns_bcrypt_string(self) -> None:
        hashed = hash_password("mypassword")
        assert hashed.startswith("$2b$")

    def test_hash_is_not_plaintext(self) -> None:
        hashed = hash_password("mypassword")
        assert hashed != "mypassword"

    def test_different_passwords_produce_different_hashes(self) -> None:
        h1 = hash_password("password1")
        h2 = hash_password("password2")
        assert h1 != h2

    def test_same_password_produces_different_hashes(self) -> None:
        """bcrypt uses random salt each time."""
        h1 = hash_password("samepassword")
        h2 = hash_password("samepassword")
        assert h1 != h2

    def test_verify_correct_password(self) -> None:
        hashed = hash_password("correctpassword")
        assert verify_password("correctpassword", hashed) is True

    def test_verify_wrong_password(self) -> None:
        hashed = hash_password("correctpassword")
        assert verify_password("wrongpassword", hashed) is False


# ---------------------------------------------------------------------------
# Access token
# ---------------------------------------------------------------------------


class TestAccessToken:
    def test_create_and_decode(self) -> None:
        token = create_access_token(subject=42)
        payload = decode_token(token)
        assert payload["sub"] == "42"
        assert payload["type"] == ACCESS_TOKEN_TYPE

    def test_subject_is_string_in_claims(self) -> None:
        token = create_access_token(subject=99)
        payload = decode_token(token)
        assert isinstance(payload["sub"], str)

    def test_contains_required_claims(self) -> None:
        token = create_access_token(subject=1)
        payload = decode_token(token)
        assert "sub" in payload
        assert "type" in payload
        assert "exp" in payload
        assert "iat" in payload

    def test_custom_expiry(self) -> None:
        token = create_access_token(subject=1, expires_delta=timedelta(minutes=1))
        payload = decode_token(token)
        assert payload["exp"] - payload["iat"] == 60

    def test_expired_token_raises(self) -> None:
        token = create_access_token(subject=1, expires_delta=timedelta(seconds=-1))
        with pytest.raises(jwt.ExpiredSignatureError):
            decode_token(token)


# ---------------------------------------------------------------------------
# Refresh token
# ---------------------------------------------------------------------------


class TestRefreshToken:
    def test_returns_tuple_of_jwt_and_jti(self) -> None:
        token, jti = create_refresh_token(subject=1)
        assert isinstance(token, str)
        assert isinstance(jti, str)
        assert len(jti) > 0

    def test_jti_in_claims(self) -> None:
        token, jti = create_refresh_token(subject=1)
        payload = decode_token(token)
        assert payload["jti"] == jti

    def test_type_is_refresh(self) -> None:
        token, _ = create_refresh_token(subject=1)
        payload = decode_token(token)
        assert payload["type"] == REFRESH_TOKEN_TYPE

    def test_custom_jti(self) -> None:
        token, jti = create_refresh_token(subject=1, jti="my-custom-jti")
        assert jti == "my-custom-jti"
        payload = decode_token(token)
        assert payload["jti"] == "my-custom-jti"

    def test_custom_expiry(self) -> None:
        token, _ = create_refresh_token(subject=1, expires_delta=timedelta(days=1))
        payload = decode_token(token)
        assert payload["exp"] - payload["iat"] == 86400

    def test_expired_refresh_token_raises(self) -> None:
        token, _ = create_refresh_token(subject=1, expires_delta=timedelta(seconds=-1))
        with pytest.raises(jwt.ExpiredSignatureError):
            decode_token(token)


# ---------------------------------------------------------------------------
# decode_token edge cases
# ---------------------------------------------------------------------------


class TestDecodeToken:
    def test_invalid_token_raises(self) -> None:
        with pytest.raises(jwt.InvalidTokenError):
            decode_token("not.a.valid.token")

    def test_tampered_token_raises(self) -> None:
        token = create_access_token(subject=1)
        tampered = token[:-4] + "XXXX"
        with pytest.raises(jwt.InvalidTokenError):
            decode_token(tampered)

    def test_wrong_algorithm_raises(self) -> None:
        """Token signed with a different algorithm should be rejected."""
        payload = {"sub": "1", "type": "access", "iat": 0, "exp": 9999999999}
        token = jwt.encode(payload, "wrong-key", algorithm=ALGORITHM)
        with pytest.raises(jwt.InvalidTokenError):
            decode_token(token)

    def test_missing_required_claim_raises(self) -> None:
        """Token missing 'type' claim should fail the require check."""
        from app.core.config import settings

        payload = {"sub": "1", "iat": 0, "exp": 9999999999}
        token = jwt.encode(payload, settings.SECRET_KEY, algorithm=ALGORITHM)
        with pytest.raises(jwt.MissingRequiredClaimError):
            decode_token(token)

    def test_access_vs_refresh_type_distinction(self) -> None:
        access = create_access_token(subject=1)
        refresh, _ = create_refresh_token(subject=1)

        access_payload = decode_token(access)
        refresh_payload = decode_token(refresh)

        assert access_payload["type"] == ACCESS_TOKEN_TYPE
        assert refresh_payload["type"] == REFRESH_TOKEN_TYPE
        assert access_payload["type"] != refresh_payload["type"]
