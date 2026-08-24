"""Mail sender — the I/O boundary.

Two modes:

* **Dry-run** (default in dev; forced when SMTP creds missing in prod):
  writes a fully-formed RFC 5322 .eml file under ``settings.dryrun_dir``.
  Returns the on-disk path.

* **Live**: opens an SMTP connection and sends. Returns the SMTP response
  string. Only attempted when ``settings.is_dry_run`` is False AND the
  verification gate allows it.

The mailer is responsible for the verification gate — i.e. it refuses to
send a live message for a service entry that is not at the configured
verification status. This is the last line of defense against catalog
mistakes leaking into real outbound mail.
"""

from __future__ import annotations

import asyncio
import email.utils
import smtplib
import textwrap
from dataclasses import dataclass
from datetime import datetime, timezone
from email.message import EmailMessage
from pathlib import Path
from typing import Iterable

from .catalog import ServiceEntry
from .settings import Settings
from .submission import AssembledSubmission


class MailerError(Exception):
    pass


class VerificationGateError(MailerError):
    """Raised when an entry is not at the configured minimum verification status."""


def _gate_allows(entry: ServiceEntry, gate: str) -> bool:
    if gate == "off":
        return True
    if gate == "pilot":
        return entry.verification_status in ("pilot_passed", "launch_ready")
    if gate == "strict":
        return entry.verification_status == "launch_ready"
    raise MailerError(f"Unknown verification gate: {gate!r}")


def _build_message(
    from_addr: str,
    submission: AssembledSubmission,
    extra_headers: Iterable[tuple[str, str]] = (),
) -> EmailMessage:
    """Build the EmailMessage. Used by both dry-run and live paths so the
    bytes-on-the-wire and bytes-on-disk are identical."""
    msg = EmailMessage()
    msg["From"] = from_addr
    msg["To"] = submission.recipient
    msg["Subject"] = submission.subject
    msg["Date"] = email.utils.formatdate(localtime=True)
    msg["Message-ID"] = email.utils.make_msgid(domain="privacy-ghost.local")
    msg["X-PrivacyGhost-Correlation-ID"] = submission.correlation_id
    msg["X-PrivacyGhost-Service-Slug"] = submission.service_slug
    for k, v in extra_headers:
        msg[k] = v
    msg.set_content(submission.body)
    return msg


@dataclass
class SendResult:
    dry_run: bool
    correlation_id: str
    artifact_path: Path | None    # set when dry_run; .eml on disk
    smtp_response: str | None     # set when live; raw SMTP server reply


class Mailer:
    """Encapsulates sending. One instance per process is fine."""

    def __init__(self, settings: Settings):
        self.settings = settings
        if self.settings.is_dry_run:
            self.settings.dryrun_dir.mkdir(parents=True, exist_ok=True)

    def send(
        self,
        submission: AssembledSubmission,
        entry: ServiceEntry,
    ) -> SendResult:
        """Send (or dry-run) a single assembled submission for an entry."""
        if submission.is_web_form and not self.settings.is_dry_run:
            raise MailerError(
                f"{entry.slug}: recipient is a web form URL "
                f"({submission.recipient}); live send refused. "
                f"Run in dry-run mode to capture the message for manual paste."
            )

        if not self.settings.is_dry_run and not _gate_allows(entry, self.settings.verification_gate):
            raise VerificationGateError(
                f"{entry.slug}: verification_status is "
                f"{entry.verification_status!r}; current gate "
                f"{self.settings.verification_gate!r} does not permit live send."
            )

        msg = _build_message(self.settings.mail_from, submission)

        if self.settings.is_dry_run:
            path = self._write_eml(msg, submission)
            return SendResult(
                dry_run=True,
                correlation_id=submission.correlation_id,
                artifact_path=path,
                smtp_response=None,
            )

        return self._send_smtp_blocking(msg, submission)

    # ── internals ────────────────────────────────────────────
    def _write_eml(self, msg: EmailMessage, submission: AssembledSubmission) -> Path:
        ts = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
        safe = submission.service_slug.replace("/", "-")
        fname = f"{ts}_{safe}_{submission.correlation_id}.eml"
        path = self.settings.dryrun_dir / fname
        path.write_bytes(bytes(msg))
        return path

    def _send_smtp_blocking(
        self,
        msg: EmailMessage,
        submission: AssembledSubmission,
    ) -> SendResult:
        s = self.settings
        with smtplib.SMTP(s.smtp_host, s.smtp_port, timeout=30) as smtp:
            smtp.starttls()
            smtp.login(s.smtp_username, s.smtp_password)
            errors = smtp.send_message(msg)
        return SendResult(
            dry_run=False,
            correlation_id=submission.correlation_id,
            artifact_path=None,
            smtp_response=("ok" if not errors else f"partial: {errors}"),
        )


def render_eml_preview(submission: AssembledSubmission, from_addr: str) -> str:
    """Return a human-readable preview of what would be sent (for the CLI)."""
    msg = _build_message(from_addr, submission)
    raw = bytes(msg).decode("utf-8", errors="replace")
    return textwrap.dedent(raw)
