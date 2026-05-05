from app.main import app, create_app
from app.core.config import settings
from app.core.security import password_hasher as bcrypt_context
from app.presentation.api.dependencies import oauth2_schema


SECRET_KEY = settings.secret_key
ALGORITHM = settings.algorithm
ACCESS_TOKEN_EXPIRE_MINUTES = settings.access_token_expire_minutes


__all__ = [
    "ACCESS_TOKEN_EXPIRE_MINUTES",
    "ALGORITHM",
    "SECRET_KEY",
    "app",
    "bcrypt_context",
    "create_app",
    "oauth2_schema",
]
