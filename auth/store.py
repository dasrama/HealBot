"""Redis-backed store for user tokens and metadata (scaffold).

Functions:
- save_user_tokens(discord_id, data)
- get_user_tokens(discord_id)
- delete_user_tokens(discord_id)
"""

from typing import Dict, Optional
import json
from config.config import r
from config.settings import Settings


def _key(discord_id: str) -> str:
    return f"auth:user:{discord_id}"


def save_user_tokens(discord_id: str, data: Dict, ttl: int = None) -> None:
    """Persist token data JSON for a user. TTL applied to refresh token lifetime."""
    s = Settings()
    payload = json.dumps(data)
    key = _key(discord_id)
    if ttl is None:
        ttl = s.REFRESH_TOKEN_TTL_SECONDS
    r.set(key, payload)
    r.expire(key, int(ttl))


def get_user_tokens(discord_id: str) -> Optional[Dict]:
    """Return stored token JSON or None."""
    key = _key(discord_id)
    raw = r.get(key)
    if not raw:
        return None
    try:
        return json.loads(raw)
    except Exception:
        return None


def delete_user_tokens(discord_id: str) -> None:
    """Delete stored tokens for a user."""
    key = _key(discord_id)
    r.delete(key)

