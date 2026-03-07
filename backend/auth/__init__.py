"""Authentication package for HealBot.

This package will contain Discord OAuth helpers, token issuance/verification
and a small server-side token store (Redis-backed).

Files to implement:
- discord_oauth.py: PKCE helpers and OAuth exchange
- tokens.py: issue/verify JWTs and revoke
- store.py: persist refresh tokens and user metadata
- audit.py: write audit records for medical interactions

"""

__all__ = [
    "discord_oauth",
    "tokens",
    "store",
    "audit",
]
