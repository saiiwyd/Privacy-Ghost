"""Dev-only demo fixtures for Killswitch.

Transparency: When demo mode is enabled (dev only — see ``Settings.demo_enabled``),
the OAuth handshake and the third-party calls (Gmail, RFC 7009, Have I Been
Pwned) are replaced with these in-memory fixtures so the full flow can be
demonstrated on localhost without registering a Google app or buying an HIBP
key. Demo mode is OFF by default and can never run in production. No real
account is ever touched, and erasure stays in dev dry-run (no mail is sent).

The demo identities/apps are obviously fake (``@example.com``); the service
slugs match real catalog entries so the dry-run erase preview is realistic.
"""

from __future__ import annotations

DEMO_PROVIDER = "demo"
DEMO_EMAIL = "alex.demo@example.com"
DEMO_NAME = "Alex Demo"
DEMO_SCOPES: tuple[str, ...] = ("openid", "email", "demo:gmail.metadata")

_DEMO_APPS: list[dict] = [
    {"service": "spotify", "sender_domain": "spotify.com", "matched_keyword": "welcome to", "evidence_subject": "Welcome to Spotify"},
    {"service": "figma", "sender_domain": "figma.com", "matched_keyword": "verify your email", "evidence_subject": "Verify your email for Figma"},
    {"service": "notion", "sender_domain": "makenotion.com", "matched_keyword": "confirm your email", "evidence_subject": "Confirm your email address"},
    {"service": "dropbox", "sender_domain": "dropbox.com", "matched_keyword": "welcome to", "evidence_subject": "Welcome to Dropbox"},
    {"service": "reddit", "sender_domain": "reddit.com", "matched_keyword": "verify your email", "evidence_subject": "Verify your Reddit email address"},
    {"service": "canva", "sender_domain": "canva.com", "matched_keyword": "activate your account", "evidence_subject": "Activate your Canva account"},
    {"service": "linkedin", "sender_domain": "linkedin.com", "matched_keyword": "welcome to", "evidence_subject": "Welcome to LinkedIn"},
]

_DEMO_BREACHES: list[dict] = [
    {"name": "Adobe", "domain": "adobe.com", "breach_date": "2013-10-04", "pwn_count": 152445165},
    {"name": "LinkedIn", "domain": "linkedin.com", "breach_date": "2012-05-05", "pwn_count": 164611595},
    {"name": "Canva", "domain": "canva.com", "breach_date": "2019-05-24", "pwn_count": 137272116},
]


def demo_scan_results() -> list[dict]:
    """A realistic fixture footprint (copies, so callers can't mutate the source)."""
    return [dict(a) for a in _DEMO_APPS]


def demo_breaches() -> list[dict]:
    return [dict(b) for b in _DEMO_BREACHES]
