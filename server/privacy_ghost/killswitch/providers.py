"""OAuth 2.0 provider registry for the Killswitch layer.

Transparency: This declares WHICH identity providers Killswitch talks to and
exactly which OAuth scopes it requests. Scopes are intentionally minimal — for
Google we request read-only inbox METADATA (``gmail.metadata``: message headers
only, never bodies or attachments) plus basic identity (``openid``, ``email``).
The flow never requests offline access, so the provider issues no refresh token
for Killswitch to hold.

Only Google is wired today. Microsoft and Apple are declared (endpoints +
intended scopes) but marked ``implemented=False`` until their credentials and
scope choices are finalized; the OAuth flow itself is provider-agnostic.
"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class OAuthProvider:
    name: str
    authorization_endpoint: str
    token_endpoint: str
    revocation_endpoint: str       # RFC 7009 endpoint ("" if provider has none)
    userinfo_endpoint: str
    default_scopes: tuple[str, ...]
    implemented: bool = True


GOOGLE = OAuthProvider(
    name="google",
    authorization_endpoint="https://accounts.google.com/o/oauth2/v2/auth",
    token_endpoint="https://oauth2.googleapis.com/token",
    revocation_endpoint="https://oauth2.googleapis.com/revoke",
    userinfo_endpoint="https://openidconnect.googleapis.com/v1/userinfo",
    default_scopes=(
        "openid",
        "email",
        # Headers only — never message bodies or attachments.
        "https://www.googleapis.com/auth/gmail.metadata",
    ),
)

MICROSOFT = OAuthProvider(
    name="microsoft",
    authorization_endpoint="https://login.microsoftonline.com/common/oauth2/v2.0/authorize",
    token_endpoint="https://login.microsoftonline.com/common/oauth2/v2.0/token",
    revocation_endpoint="",  # MS Graph uses a different revoke model; TBD
    userinfo_endpoint="https://graph.microsoft.com/oidc/userinfo",
    default_scopes=("openid", "email", "Mail.ReadBasic"),  # ReadBasic = no bodies
    implemented=False,
)

APPLE = OAuthProvider(
    name="apple",
    authorization_endpoint="https://appleid.apple.com/auth/authorize",
    token_endpoint="https://appleid.apple.com/auth/token",
    revocation_endpoint="https://appleid.apple.com/auth/revoke",
    userinfo_endpoint="",
    default_scopes=("name", "email"),
    implemented=False,
)


_REGISTRY: dict[str, OAuthProvider] = {p.name: p for p in (GOOGLE, MICROSOFT, APPLE)}


def get_provider(name: str) -> OAuthProvider | None:
    """Look up a provider by (case-insensitive) name, or None if unknown."""
    return _REGISTRY.get(name.lower())
