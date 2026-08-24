"""Submission builder.

Pure function: given a user request + a catalog entry, returns the assembled
outbound message (subject, body, recipient, correlation id). No I/O. No state.

The actual sending happens in mailer.py — separated so we can preview and
test submissions in isolation, and so the legal-template logic lives in
one auditable place.
"""

from __future__ import annotations

import secrets
import re
from dataclasses import dataclass, field
from typing import Iterable

from .catalog import ServiceEntry


_EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


@dataclass(frozen=True)
class UserRequestInput:
    """Everything we know about the requesting user, for one submission."""
    full_name: str
    primary_email: str            # email used to verify identity at signup
    account_identifiers: tuple[str, ...] = ()   # e.g. usernames, last-4 of card
    jurisdiction_hint: str = "GDPR/CCPA"        # used in the salutation footer
    pseudonym_id: str = ""        # opaque ID that does NOT reveal the user

    def __post_init__(self) -> None:
        if not self.full_name.strip():
            raise ValueError("full_name is required")
        if not _EMAIL_RE.match(self.primary_email):
            raise ValueError(f"primary_email is not a valid email: {self.primary_email!r}")


@dataclass(frozen=True)
class AssembledSubmission:
    """Wire-ready submission. Stored verbatim as evidence."""
    correlation_id: str
    recipient: str                # email address OR url-form note
    is_web_form: bool             # True when recipient is a URL (manual handoff)
    subject: str
    body: str
    service_slug: str
    service_name: str


def _new_correlation_id() -> str:
    # 22-char URL-safe (≈128 bits) — enough to bind a confirmation to a request
    return secrets.token_urlsafe(16)


def _format_identifiers(items: Iterable[str]) -> str:
    items = [s.strip() for s in items if s.strip()]
    if not items:
        return "<none provided>"
    return ", ".join(items)


_TEMPLATE = """To the Privacy Officer of {service_name},

I am writing as an Authorized Agent for {full_name}, who is a data subject
under GDPR Article 17 and/or a Consumer under the California Consumer Privacy
Act (Cal. Civ. Code §1798.105).

The data subject hereby requests deletion of all personal information your
organization holds about them, in accordance with the rights granted under
the applicable law(s).

Attached (when sent in production):
  1. Signed authorization (PDF) granting Privacy Ghost authority to act
     on the data subject's behalf.
  2. Verified identity attestation from our identity-verification provider.
  3. Account identifiers the data subject recalls: {identifiers}

Please confirm receipt within 10 business days and complete deletion within
{sla_days} days as required under the applicable law.

Send confirmation of completion to the From: address on this message.
We will NOT follow links contained in your response; please include the
correlation ID below verbatim so we can attach your confirmation to the
correct request.

Correlation ID: {correlation_id}

Sincerely,
Privacy Ghost — acting as Authorized Agent for the data subject
(jurisdictional basis: {jurisdiction})
""".strip()


def assemble(entry: ServiceEntry, req: UserRequestInput) -> AssembledSubmission:
    """Build the outbound submission for a single (entry, user) pair.

    Behavior is determined by ``entry.deletion_mechanism``:

      email_gdpr_ccpa: standard GDPR/CCPA email to ``entry.privacy_contact``.
      web_form:        we surface a URL — never auto-submit here.
      in_account_only: we refuse — caller should route to the "coach" flow.
      both:            we email; the user is encouraged to also use in-account.
    """
    if entry.deletion_mechanism == "in_account_only":
        raise ValueError(
            f"{entry.slug}: deletion is in_account_only — assemble() not applicable; "
            f"route through the coach flow instead."
        )

    correlation_id = _new_correlation_id()
    contact = entry.privacy_contact.strip()
    is_web_form = contact.startswith("http://") or contact.startswith("https://")

    # Even when the canonical channel is a web form, we still build the message
    # — the operator can paste it into the form. We just flag it so callers
    # don't accidentally email a URL.
    subject = (
        f"GDPR Article 17 / CCPA §1798.105 Verified Consumer Request — "
        f"{(req.pseudonym_id or correlation_id)}"
    )
    body = _TEMPLATE.format(
        service_name=entry.name,
        full_name=req.full_name,
        identifiers=_format_identifiers(req.account_identifiers),
        sla_days=entry.response_sla_days,
        correlation_id=correlation_id,
        jurisdiction=req.jurisdiction_hint,
    )

    return AssembledSubmission(
        correlation_id=correlation_id,
        recipient=contact,
        is_web_form=is_web_form,
        subject=subject,
        body=body,
        service_slug=entry.slug,
        service_name=entry.name,
    )


# ── Verification probe (CATALOG.md §3.1) ──────────────────────
_PROBE_TEMPLATE = """Hello,

We are Privacy Ghost, an Authorized Agent service that assists individuals
in submitting data deletion requests under GDPR Article 17 and the CCPA.

This message is a non-actioned verification probe. We are confirming that
the address {contact} is the correct point of contact for verified
consumer deletion requests addressed to {service_name}.

If this is the correct contact, no reply is necessary.
If it is not, please direct us to the proper channel.

We do not request action on any specific consumer in this message.

Thanks,
Privacy Ghost — Catalog Maintenance
""".strip()


def assemble_probe(entry: ServiceEntry, mail_from: str) -> AssembledSubmission:
    """Build the §3.1 'is this still the right contact?' verification probe."""
    contact = entry.privacy_contact.strip()
    if not contact:
        raise ValueError(
            f"{entry.slug}: privacy_contact is empty — entry is in_account_only "
            f"or misconfigured; probe not applicable."
        )

    correlation_id = _new_correlation_id()
    is_web_form = contact.startswith("http://") or contact.startswith("https://")
    subject = f"Catalog maintenance probe — {entry.name} privacy contact"
    body = _PROBE_TEMPLATE.format(contact=contact, service_name=entry.name)

    return AssembledSubmission(
        correlation_id=correlation_id,
        recipient=contact,
        is_web_form=is_web_form,
        subject=subject,
        body=body,
        service_slug=entry.slug,
        service_name=entry.name,
    )
