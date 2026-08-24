"""Data-erasure request sender for the Killswitch layer.

Transparency: Builds a standardized GDPR Article 17 / CCPA §1798.105 erasure
email (reusing the audited deletion engine) bound to the OAuth-VERIFIED email of
the user who logged in, and sends it via the AUTHENTICATED mailer
(SPF/DKIM/DMARC-aligned), or returns a dry-run preview when no SMTP credentials
are configured. It NEVER sends from an unauthenticated/spoofed connection.

For v1 this targets services in the vetted catalog (so we send to a known-good
privacy contact). Erasing arbitrary discovered domains is deferred — it needs
contact resolution and a decision on relaxing the catalog verification gate.
"""

from __future__ import annotations

from ..catalog import Catalog
from ..mailer import Mailer, render_eml_preview
from ..settings import Settings
from ..submission import UserRequestInput, assemble


def erase_for_service(
    *,
    catalog: Catalog,
    mailer: Mailer,
    settings: Settings,
    service_slug: str,
    full_name: str,
    primary_email: str,
    identifiers: tuple[str, ...] = (),
) -> dict:
    """Assemble (and, when live, send) an erasure request for one catalog service.

    Raises ``ValueError`` for unknown / in-account-only services and
    ``MailerError`` if a live send is refused (web form, or verification gate).
    """
    entry = catalog.by_slug(service_slug)
    if entry is None:
        raise ValueError(f"unknown service: {service_slug}")
    if entry.deletion_mechanism == "in_account_only":
        raise ValueError(
            f"{service_slug} is in_account_only — the user must delete in-app; "
            f"we coach rather than send."
        )

    submission = assemble(
        entry,
        UserRequestInput(
            full_name=full_name,
            primary_email=primary_email,
            account_identifiers=tuple(identifiers),
            pseudonym_id="",
        ),
    )

    if settings.is_dry_run:
        # Stateless dry-run: render the message for the client, write nothing.
        return {
            "mode": "dry_run",
            "service_slug": entry.slug,
            "recipient": submission.recipient,
            "is_web_form": submission.is_web_form,
            "correlation_id": submission.correlation_id,
            "preview": render_eml_preview(submission, settings.mail_from),
        }

    # Live: authenticated send via the existing mailer (enforces the
    # verification gate and refuses web-form URLs).
    result = mailer.send(submission, entry)
    return {
        "mode": "sent",
        "service_slug": entry.slug,
        "recipient": submission.recipient,
        "is_web_form": submission.is_web_form,
        "correlation_id": submission.correlation_id,
        "smtp_response": result.smtp_response,
    }
