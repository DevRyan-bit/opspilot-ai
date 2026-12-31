from datetime import UTC, datetime, timedelta
from typing import Any

import jwt
from argon2 import PasswordHasher
from argon2.exceptions import InvalidHashError, VerificationError

from app.core.config import settings

_hasher = PasswordHasher()


def verify_password(plain_password: str, hashed_password: str) -> bool:
    try:
        return _hasher.verify(hashed_password, plain_password)
    except (VerificationError, InvalidHashError):
        return False


def get_password_hash(password: str) -> str:
    return _hasher.hash(password)


# Verified when the username is unknown, so response time does not reveal which accounts exist.
DUMMY_HASH = get_password_hash("not-a-real-password")


def create_token(subject: str, token_type: str, extra: dict[str, Any] | None = None, lifetime: timedelta | None = None) -> str:
    now = datetime.now(UTC)
    if lifetime is None:
        is_access = token_type == "access"  # noqa: S105 - token kind, not a credential
        lifetime = timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES) if is_access else timedelta(days=settings.REFRESH_TOKEN_EXPIRE_DAYS)
    payload = {"sub": subject, "type": token_type, "iat": now, "exp": now + lifetime, **(extra or {})}
    return jwt.encode(payload, settings.SECRET_KEY, algorithm=settings.JWT_ALGORITHM)


def decode_token(token: str) -> dict[str, Any] | None:
    try:
        return jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.JWT_ALGORITHM])
    except jwt.PyJWTError:
        return None
