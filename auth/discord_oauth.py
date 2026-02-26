"""Discord OAuth2 helpers (PKCE flow) - scaffold.

Implementations should provide:
- build_pkce() -> (code_verifier, code_challenge)
- get_oauth_url(code_challenge) -> str
- exchange_code(code, code_verifier) -> token_response

These functions will be used by the webapp endpoints to perform the OAuth flow.
"""

from typing import Tuple, Dict, Any, Optional
import base64
import hashlib
import secrets
import httpx
import time
from urllib.parse import urlencode
from config.settings import Settings


def build_pkce() -> Tuple[str, str]:
    """Return (code_verifier, code_challenge).

    - code_verifier: high-entropy random string
    - code_challenge: base64url(SHA256(code_verifier))
    """
    verifier = base64.urlsafe_b64encode(secrets.token_bytes(32)).rstrip(b"=").decode("ascii")
    digest = hashlib.sha256(verifier.encode("ascii")).digest()
    challenge = base64.urlsafe_b64encode(digest).rstrip(b"=").decode("ascii")
    return verifier, challenge


def get_oauth_url(code_challenge: str, state: str, scopes: str = "identify guilds") -> str:
    """Return the Discord OAuth2 authorization URL for redirecting the user."""
    s = Settings()
    params = {
        "client_id": s.DISCORD_CLIENT_ID,
        "redirect_uri": s.OAUTH_REDIRECT_URI,
        "response_type": "code",
        "scope": scopes,
        "state": state,
        "code_challenge": code_challenge,
        "code_challenge_method": "S256",
    }
    return f"https://discord.com/api/oauth2/authorize?{urlencode(params)}"


async def exchange_code(code: str, code_verifier: str) -> Dict[str, Any]:
    """Exchange authorization code for tokens using Discord's token endpoint.

    Returns token JSON including access_token, refresh_token, scope, expires_in.
    """
    s = Settings()
    token_url = "https://discord.com/api/oauth2/token"
    data = {
        "client_id": s.DISCORD_CLIENT_ID,
        "client_secret": s.DISCORD_CLIENT_SECRET,
        "grant_type": "authorization_code",
        "code": code,
        "redirect_uri": s.OAUTH_REDIRECT_URI,
        "code_verifier": code_verifier,
    }
    headers = {"Content-Type": "application/x-www-form-urlencoded"}
    async with httpx.AsyncClient(timeout=10.0) as client:
        resp = await client.post(token_url, data=data, headers=headers)
        resp.raise_for_status()
        return resp.json()


async def fetch_user_info(access_token: str) -> Optional[Dict[str, Any]]:
    """Fetch `/users/@me` from Discord to obtain `id` and username."""
    url = "https://discord.com/api/users/@me"
    headers = {"Authorization": f"Bearer {access_token}"}
    async with httpx.AsyncClient(timeout=10.0) as client:
        resp = await client.get(url, headers=headers)
        if resp.status_code != 200:
            return None
        return resp.json()

