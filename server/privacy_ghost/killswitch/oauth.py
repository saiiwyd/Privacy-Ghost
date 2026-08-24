"""OAuth 2.0 Authorization-Code + PKCE flow and RFC 7009 revocation.

Transparency: These helpers build the consent URL the user is redirected to,
exchange the returned authorization code for a short-lived access token, and
revoke a token when the user is done. We use PKCE (S256) plus a one-time
``state`` value for CSRF protection, and we deliberately do NOT request offline
access — so the provider issues no refresh token to Killswitch. The access
token returned here is handed straight to the in-RAM session store; it is never
persisted.
"""

from __future__ import annotations

import base64
import hashlib
import secrets
from dataclasses import dataclass
from urllib.parse import urlencode

from .audited_client import AuditedClient
from .providers import OAuthProvider


def _b64url(raw: bytes) -> str:
    """Base64url-encode without padding (per RFC 7636)."""
    return base64.urlsafe_b64encode(raw).rstrip(b"=").decode("ascii")


def generate_pkce_pair() -> tuple[str, str]:
    """Return ``(code_verifier, code_challenge)`` using the S256 method."""
    code_verifier = _b64url(secrets.token_bytes(32))  # 43-char, high-entropy
    challenge = _b64url(hashlib.sha256(code_verifier.encode("ascii")).digest())
    return code_verifier, challenge


def generate_state() -> str:
    """Opaque, single-use CSRF/state value for the authorization request."""
    return secrets.token_urlsafe(24)


@dataclass(frozen=True)
class AuthorizationRequest:
    url: str            # full provider consent URL (with state + PKCE challenge)
    state: str          # to be stashed server-side and matched on callback
    code_verifier: str  # to be stashed server-side; sent at token exchange


def build_authorization_url(
    provider: OAuthProvider,
    *,
    client_id: str,
    redirect_uri: str,
    scopes: tuple[str, ...] | None = None,
) -> AuthorizationRequest:
    """Construct the provider consent URL plus the matching state + verifier."""
    state = generate_state()
    code_verifier, code_challenge = generate_pkce_pair()
    params = {
        "client_id": client_id,
        "redirect_uri": redirect_uri,
        "response_type": "code",
        "scope": " ".join(scopes or provider.default_scopes),
        "state": state,
        "code_challenge": code_challenge,
        "code_challenge_method": "S256",
        # No access_type=offline / prompt=consent ⇒ no refresh token issued.
        "include_granted_scopes": "true",
    }
    url = provider.authorization_endpoint + "?" + urlencode(params)
    return AuthorizationRequest(url=url, state=state, code_verifier=code_verifier)


@dataclass(frozen=True)
class TokenResult:
    access_token: str
    scopes: tuple[str, ...]
    expires_in: int
    token_type: str


def exchange_code_for_tokens(
    provider: OAuthProvider,
    *,
    code: str,
    code_verifier: str,
    client_id: str,
    client_secret: str,
    redirect_uri: str,
    client: AuditedClient,
) -> TokenResult:
    """Exchange an authorization code for a short-lived access token.

    Raises ``httpx.HTTPStatusError`` if the provider rejects the exchange and
    ``KeyError`` if the response lacks an access token.
    """
    data = {
        "grant_type": "authorization_code",
        "code": code,
        "code_verifier": code_verifier,
        "client_id": client_id,
        "redirect_uri": redirect_uri,
    }
    if client_secret:
        # Confidential clients (web apps with a server secret) include it;
        # public clients rely on PKCE alone.
        data["client_secret"] = client_secret

    response = client.post(
        provider.token_endpoint,
        purpose="oauth.token_exchange",
        data=data,
    )
    response.raise_for_status()
    payload = response.json()

    scope_str = payload.get("scope", "")
    scopes = tuple(scope_str.split()) if scope_str else ()
    return TokenResult(
        access_token=payload["access_token"],
        scopes=scopes,
        expires_in=int(payload.get("expires_in", 0)),
        token_type=payload.get("token_type", "Bearer"),
    )


def revoke_token_at(
    revocation_endpoint: str,
    *,
    token: str,
    client: AuditedClient,
) -> bool:
    """Revoke a token at an explicit RFC 7009 endpoint.

    The token is sent in the request BODY (never the URL query string, where it
    could leak into access logs). Returns True on a 2xx response; raises
    ``ValueError`` if no endpoint is given.
    """
    if not revocation_endpoint:
        raise ValueError("no revocation endpoint configured")

    response = client.post(
        revocation_endpoint,
        purpose="oauth.revoke",
        data={"token": token},
        headers={"Content-Type": "application/x-www-form-urlencoded"},
    )
    return 200 <= response.status_code < 300


def revoke_token(provider: OAuthProvider, *, token: str, client: AuditedClient) -> bool:
    """Revoke a token via the provider's RFC 7009 endpoint."""
    if not provider.revocation_endpoint:
        raise ValueError(f"{provider.name}: no revocation endpoint configured")
    return revoke_token_at(provider.revocation_endpoint, token=token, client=client)


def fetch_userinfo(
    provider: OAuthProvider,
    *,
    token: str,
    client: AuditedClient,
) -> dict:
    """Fetch the OpenID userinfo (email, name) for the authenticated user.

    Used to bind later actions (e.g. erasure requests) to the verified identity
    the user logged in as. Returns {} if the provider exposes no userinfo
    endpoint. Raises ``httpx.HTTPStatusError`` on a non-2xx response.
    """
    if not provider.userinfo_endpoint:
        return {}
    response = client.get(
        provider.userinfo_endpoint,
        purpose="oauth.userinfo",
        headers={"Authorization": f"Bearer {token}"},
    )
    response.raise_for_status()
    return response.json()
