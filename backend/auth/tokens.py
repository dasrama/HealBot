"""JWT issuance and verification helpers (scaffold).

Functions to implement:
- issue_jwt(discord_id, scopes, extra) -> (access_token, jti)
- verify_jwt(token) -> payload or raise
- revoke_jwt(jti) -> None
"""
from uuid import uuid4
import time
import jwt
from config.config import r
from config.settings import Settings

from typing import Dict, Tuple

settings = Settings()

def issue_jwt(discord_id: str, scopes: str = "", extra: Dict = None) -> Tuple[str, str]:
    """Issue a signed JWT and return (token, jti)."""
    
    if not settings.JWT_SECRET:
        raise RuntimeError("JWT_SECRET not configured in settings")

    jti = uuid4().hex
    now = int(time.time())
    exp = now + int(settings.ACCESS_TOKEN_TTL_SECONDS)
    payload = {
        "sub": str(discord_id),
        "iat": now,
        "exp": exp,
        "jti": jti,
        "scopes": scopes,
    }
    if extra:
        payload.update(extra)

    token = jwt.encode(payload, settings.JWT_SECRET, algorithm=settings.JWT_ALG)

    # No need to store active tokens; revocation is handled via revoke_jwt
    return token, jti


def verify_jwt(token: str) -> Dict:
    """Verify token and return payload. Raise if invalid/revoked."""
    if not settings.JWT_SECRET:
        raise RuntimeError("JWT_SECRET not configured in settings")

    try:
        payload = jwt.decode(token, settings.JWT_SECRET, algorithms=[settings.JWT_ALG])
    except jwt.ExpiredSignatureError:
        raise
    except Exception:
        raise

    # Check revocation key
    jti = payload.get("jti")
    if jti:
        if r.get(f"jwt:revoked:{jti}"):
            raise RuntimeError("token_revoked")

    return payload


def revoke_jwt(jti: str) -> None:
    """Revoke token by JTI (store in Redis revocation set)."""
    from config.settings import Settings
    from config.config import r

    settings = Settings()
    # Store a short-lived key to mark revocation; expire when token would have expired
    # Use ACCESS_TOKEN_TTL_SECONDS as conservative expiry
    ttl = int(settings.ACCESS_TOKEN_TTL_SECONDS)
    r.set(f"jwt:revoked:{jti}", "1")
    r.expire(f"jwt:revoked:{jti}", ttl)
