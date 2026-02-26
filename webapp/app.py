"""Minimal webapp scaffold for OAuth endpoints.

This file should be wired to a web framework (FastAPI/Flask) in future.
Planned endpoints:
- GET /login -> start PKCE and redirect to Discord
- GET /callback -> exchange code, persist tokens, issue session JWT
- GET /logout -> revoke session and clear cookies

Keep UI minimal: a login button and a small dashboard. A full Vue SPA is optional —
start with server-side pages and add Vue later for admin dashboards.
"""

from fastapi import FastAPI, Request, Response
from fastapi.responses import RedirectResponse, HTMLResponse
import uuid
import json
from config.settings import Settings
from auth.discord_oauth import build_pkce, get_oauth_url, exchange_code, fetch_user_info
from auth.store import save_user_tokens
from config.config import r


app = FastAPI()


@app.get("/login")
async def login():
    """Start PKCE flow and redirect user to Discord OAuth2 consent.

    Stores `pkce:{state}` -> code_verifier in Redis temporarily.
    """
    verifier, challenge = build_pkce()
    state = uuid.uuid4().hex
    # store verifier in redis for 10 minutes
    r.set(f"pkce:{state}", verifier)
    r.expire(f"pkce:{state}", 600)
    url = get_oauth_url(challenge, state, scopes="identify guilds")
    return RedirectResponse(url)


@app.get("/callback")
async def callback(request: Request):
    """Handle OAuth callback: exchange code, persist tokens, create session cookie."""
    s = Settings()
    params = request.query_params
    code = params.get("code")
    state = params.get("state")
    if not code or not state:
        return HTMLResponse("Missing code/state", status_code=400)

    verifier = r.get(f"pkce:{state}")
    if not verifier:
        return HTMLResponse("PKCE verifier not found or expired", status_code=400)

    try:
        token_json = await exchange_code(code, verifier)
    except Exception as e:
        return HTMLResponse(f"Token exchange failed: {str(e)}", status_code=500)

    access_token = token_json.get("access_token")
    if not access_token:
        return HTMLResponse("No access token returned", status_code=500)

    user = await fetch_user_info(access_token)
    if not user or not user.get("id"):
        return HTMLResponse("Failed to fetch user info", status_code=500)

    discord_id = str(user.get("id"))
    # persist tokens
    save_user_tokens(discord_id, {
        "token": token_json,
        "user": user,
        "created_at": int(__import__("time").time()),
    })

    # create session and set cookie
    session_id = uuid.uuid4().hex
    r.set(f"session:{session_id}", discord_id)
    r.expire(f"session:{session_id}", s.SESSION_TTL_SECONDS)

    html = f"<html><body><h2>Login successful</h2><p>Logged in as {user.get('username')}#{user.get('discriminator')}</p><p>Close this page and return to Discord.</p></body></html>"
    response = HTMLResponse(html)
    response.set_cookie("healbot_session", session_id, max_age=s.SESSION_TTL_SECONDS, httponly=True)
    return response


@app.get("/logout")
async def logout(request: Request):
    session_id = request.cookies.get("healbot_session")
    if session_id:
        r.delete(f"session:{session_id}")
    response = HTMLResponse("<html><body><h2>Logged out</h2></body></html>")
    response.delete_cookie("healbot_session")
    return response

