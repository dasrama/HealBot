"""Redis-backed rate limiter (scaffold).

Provides token-bucket or fixed-window helpers for per-user and per-guild limits.
Implement atomic increment (INCR/EXPIRE or Lua) for production safety.
"""

from typing import Tuple
import time
from config.config import r


def _window_key(prefix: str, id: str, window_seconds: int) -> str:
    """Return a fixed-window key for the current time window."""
    window = int(time.time()) // int(window_seconds)
    return f"{prefix}:{id}:{window}"


def check_and_increment_user(discord_id: str, limit: int, window_seconds: int) -> Tuple[bool, int]:
    """Check and increment user counter. Return (allowed, remaining).

    Uses Redis INCR and sets EXPIRE when the key is created (count == 1).
    This implements a simple fixed-window rate limiter suitable for short windows.
    """
    key = _window_key("rl:user", discord_id, window_seconds)
    count = r.incr(key)
    if count == 1:
        # set TTL slightly larger than window to ensure key persists for window
        r.expire(key, int(window_seconds) + 2)
    allowed = count <= int(limit)
    remaining = max(0, int(limit) - int(count)) if allowed else 0
    return allowed, remaining


def check_and_increment_guild(guild_id: str, limit: int, window_seconds: int) -> Tuple[bool, int]:
    """Check and increment guild counter. Return (allowed, remaining)."""
    key = _window_key("rl:guild", guild_id, window_seconds)
    count = r.incr(key)
    if count == 1:
        r.expire(key, int(window_seconds) + 2)
    allowed = count <= int(limit)
    remaining = max(0, int(limit) - int(count)) if allowed else 0
    return allowed, remaining

