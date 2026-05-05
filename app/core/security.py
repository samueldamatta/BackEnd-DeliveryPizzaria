from __future__ import annotations

from datetime import datetime, timedelta, timezone

import bcrypt
from jose import jwt

from app.core.config import settings


class PasswordHasher:
    def hash(self, password: str) -> str:
        password_bytes = password.encode("utf-8")[:72]
        salt = bcrypt.gensalt()
        hashed = bcrypt.hashpw(password_bytes, salt)
        return hashed.decode("utf-8")

    def verify(self, password: str, hashed_password: str) -> bool:
        password_bytes = password.encode("utf-8")[:72]
        return bcrypt.checkpw(password_bytes, hashed_password.encode("utf-8"))


class JwtService:
    def create_token(self, user_id: int, duration: timedelta | None = None) -> str:
        token_duration = duration or timedelta(
            minutes=settings.access_token_expire_minutes
        )
        expires_at = datetime.now(timezone.utc) + token_duration
        payload = {"sub": str(user_id), "exp": expires_at}
        return jwt.encode(payload, settings.secret_key, settings.algorithm)

    def decode_user_id(self, token: str) -> int:
        payload = jwt.decode(token, settings.secret_key, algorithms=[settings.algorithm])
        return int(payload.get("sub"))


password_hasher = PasswordHasher()
jwt_service = JwtService()
