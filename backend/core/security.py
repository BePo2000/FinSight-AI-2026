import base64
import hashlib
import hmac
import json
import time
from typing import Any

import bcrypt

from core.config import get_settings


class SecurityError(ValueError):
    """Raised when a token is missing, invalid, or expired."""


def hash_password(password: str) -> str:
    return bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")


def verify_password(password: str, password_hash: str) -> bool:
    try:
        return bcrypt.checkpw(password.encode("utf-8"), password_hash.encode("utf-8"))
    except ValueError:
        return False


def _b64url_encode(data: bytes) -> str:
    return base64.urlsafe_b64encode(data).rstrip(b"=").decode("utf-8")


def _b64url_decode(value: str) -> bytes:
    padding = "=" * (-len(value) % 4)
    return base64.urlsafe_b64decode((value + padding).encode("utf-8"))


def _sign(signing_input: str, secret: str) -> str:
    digest = hmac.new(secret.encode("utf-8"), signing_input.encode("utf-8"), hashlib.sha256).digest()
    return _b64url_encode(digest)


def create_access_token(user_id: int, email: str, role: str, expires_minutes: int | None = None) -> str:
    settings = get_settings()
    now = int(time.time())
    expire_after = expires_minutes or settings.jwt_expire_minutes

    header = {"alg": "HS256", "typ": "JWT"}
    payload = {
        "sub": str(user_id),
        "email": email,
        "role": role,
        "iat": now,
        "exp": now + (expire_after * 60),
    }

    encoded_header = _b64url_encode(json.dumps(header, separators=(",", ":"), sort_keys=True).encode("utf-8"))
    encoded_payload = _b64url_encode(json.dumps(payload, separators=(",", ":"), sort_keys=True).encode("utf-8"))
    signing_input = f"{encoded_header}.{encoded_payload}"
    signature = _sign(signing_input, settings.jwt_secret)
    return f"{signing_input}.{signature}"


def decode_access_token(token: str) -> dict[str, Any]:
    settings = get_settings()

    try:
        header_part, payload_part, signature_part = token.split(".")
    except ValueError as exc:
        raise SecurityError("Invalid token format") from exc

    signing_input = f"{header_part}.{payload_part}"
    expected_signature = _sign(signing_input, settings.jwt_secret)
    if not hmac.compare_digest(signature_part, expected_signature):
        raise SecurityError("Invalid token signature")

    try:
        payload = json.loads(_b64url_decode(payload_part).decode("utf-8"))
    except (json.JSONDecodeError, UnicodeDecodeError, ValueError) as exc:
        raise SecurityError("Invalid token payload") from exc

    exp = payload.get("exp")
    if not isinstance(exp, int) or exp < int(time.time()):
        raise SecurityError("Token has expired")

    return payload
