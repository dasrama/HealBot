"""JWT issuance and verification helpers (scaffold).

Functions to implement:
- issue_jwt(discord_id, scopes, extra) -> (access_token, jti)
- verify_jwt(token) -> payload or raise
- revoke_jwt(jti) -> None
"""

from typing import Dict, Tuple


def issue_jwt(discord_id: str, scopes: str = "", extra: Dict = None) -> Tuple[str, str]:
    """Issue a signed JWT and return (token, jti)."""
    raise NotImplementedError()


def verify_jwt(token: str) -> Dict:
    """Verify token and return payload. Raise if invalid/revoked."""
    raise NotImplementedError()


def revoke_jwt(jti: str) -> None:
    """Revoke token by JTI (store in Redis revocation set)."""
    raise NotImplementedError()
