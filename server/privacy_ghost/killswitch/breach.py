"""Have I Been Pwned breach lookup.

Transparency: Checks the user's OAuth-verified email against the Have I Been
Pwned breach database. The HIBP API key lives ONLY in backend settings and is
sent only from the server to HIBP — it is never exposed to the frontend. We
request breach metadata (name, domain, date, count), never any credential or
password. The email checked is the one the user logged in as.
"""

from __future__ import annotations

from dataclasses import asdict, dataclass
from urllib.parse import quote

from .audited_client import AuditedClient

_HIBP_BREACHEDACCOUNT = "https://haveibeenpwned.com/api/v3/breachedaccount/"


class BreachLookupError(Exception):
    """Raised when HIBP cannot be queried (missing key, auth, or rate limit)."""


@dataclass(frozen=True)
class Breach:
    name: str
    domain: str
    breach_date: str
    pwn_count: int

    def as_dict(self) -> dict:
        return asdict(self)


def check_breaches(
    client: AuditedClient,
    email: str,
    *,
    api_key: str,
    user_agent: str = "PrivacyGhost-Killswitch",
) -> list[Breach]:
    """Return the breaches an email appears in (empty list if none).

    Raises ``BreachLookupError`` for missing/invalid key or rate limiting, and
    ``httpx.HTTPStatusError`` for other non-2xx responses.
    """
    if not api_key:
        raise BreachLookupError("HIBP API key not configured")

    response = client.get(
        _HIBP_BREACHEDACCOUNT + quote(email, safe=""),
        purpose="breach.hibp",
        params={"truncateResponse": "false"},
        headers={"hibp-api-key": api_key, "user-agent": user_agent},
    )

    # HIBP returns 404 when the account is found in no breaches — that's a
    # clean "no breaches" result, not an error.
    if response.status_code == 404:
        return []
    if response.status_code == 401:
        raise BreachLookupError("HIBP rejected the API key (401)")
    if response.status_code == 429:
        raise BreachLookupError("HIBP rate limit exceeded (429)")
    response.raise_for_status()

    return [
        Breach(
            name=item.get("Name", ""),
            domain=item.get("Domain", ""),
            breach_date=item.get("BreachDate", ""),
            pwn_count=int(item.get("PwnCount", 0)),
        )
        for item in response.json()
    ]
