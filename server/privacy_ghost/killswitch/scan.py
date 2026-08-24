"""Gmail inbox-metadata footprint scan.

Transparency: This reads ONLY message headers (From, Subject) via the Gmail API
metadata scope — never message bodies or attachments. It maps which apps the
user has accounts with by matching registration/account-signal keywords in
subjects, keyed by the sender's domain. Results are returned to the caller and
held only in the in-RAM session; nothing is written to disk.
"""

from __future__ import annotations

from dataclasses import asdict, dataclass
from email.utils import parseaddr

from .audited_client import AuditedClient

_MESSAGES_URL = "https://gmail.googleapis.com/gmail/v1/users/me/messages"

# Account-signal keywords, matched case-insensitively against the Subject.
_KEYWORDS: tuple[str, ...] = (
    "verify your email",
    "verify your account",
    "confirm your email",
    "confirm your account",
    "welcome to",
    "activate your account",
    "account created",
    "complete your registration",
    "reset your password",
    "password reset",
    "sign in to",
)

# Sender sub-domains we strip when deriving a service label.
_NOISE_LABELS = frozenset(
    {"mail", "email", "e", "em", "no-reply", "noreply", "notifications",
     "notify", "mailer", "send", "smtp", "news", "info", "hello", "team", "account"}
)


@dataclass(frozen=True)
class IdentifiedApp:
    service: str          # derived label, e.g. "spotify"
    sender_domain: str    # e.g. "spotify.com"
    matched_keyword: str  # which signal matched
    evidence_subject: str # the subject line that matched

    def as_dict(self) -> dict:
        return asdict(self)


def derive_service(domain: str) -> str:
    """Reduce a sender domain to a coarse service label.

    e.g. ``noreply.spotify.com`` → ``spotify``; ``mail.notion.so`` → ``notion``.
    """
    parts = [p for p in domain.lower().split(".") if p]
    while len(parts) > 2 and parts[0] in _NOISE_LABELS:
        parts = parts[1:]
    if len(parts) >= 2:
        return parts[-2]
    return domain.lower()


def match_keyword(subject: str) -> str | None:
    low = subject.lower()
    for keyword in _KEYWORDS:
        if keyword in low:
            return keyword
    return None


def _headers_map(message: dict) -> dict[str, str]:
    headers = message.get("payload", {}).get("headers", [])
    return {h.get("name", "").lower(): h.get("value", "") for h in headers}


def identify_from_headers(from_header: str, subject: str) -> IdentifiedApp | None:
    """Pure helper: turn one (From, Subject) pair into an IdentifiedApp or None."""
    keyword = match_keyword(subject)
    if keyword is None:
        return None
    address = parseaddr(from_header)[1]
    if "@" not in address:
        return None
    domain = address.split("@")[-1].strip().lower()
    if not domain:
        return None
    return IdentifiedApp(
        service=derive_service(domain),
        sender_domain=domain,
        matched_keyword=keyword,
        evidence_subject=subject,
    )


def scan_inbox(
    client: AuditedClient,
    access_token: str,
    *,
    max_messages: int = 50,
) -> list[IdentifiedApp]:
    """Scan up to ``max_messages`` message headers and return identified apps.

    Two Gmail calls per scan run: one ``messages.list`` then one
    ``messages.get?format=metadata`` per id. Bodies are never requested.
    """
    auth = {"Authorization": f"Bearer {access_token}"}

    listed = client.get(
        _MESSAGES_URL,
        purpose="scan.list",
        params={"maxResults": max_messages},
        headers=auth,
    )
    listed.raise_for_status()
    ids = [m["id"] for m in listed.json().get("messages", [])][:max_messages]

    found: dict[str, IdentifiedApp] = {}
    for message_id in ids:
        got = client.get(
            f"{_MESSAGES_URL}/{message_id}",
            purpose="scan.message",
            params={"format": "metadata", "metadataHeaders": ["From", "Subject"]},
            headers=auth,
        )
        got.raise_for_status()
        headers = _headers_map(got.json())
        app = identify_from_headers(headers.get("from", ""), headers.get("subject", ""))
        if app is not None:
            found.setdefault(app.service, app)  # dedupe by service label
    return list(found.values())
