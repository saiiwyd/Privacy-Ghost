"""Mailer tests — dry-run mode + verification gate enforcement."""

from __future__ import annotations

from pathlib import Path

import pytest

from privacy_ghost.catalog import ServiceEntry
from privacy_ghost.mailer import Mailer, MailerError, VerificationGateError
from privacy_ghost.settings import Settings
from privacy_ghost.submission import UserRequestInput, assemble


def _settings(tmp_path: Path, **overrides) -> Settings:
    base = dict(
        mode="dev",
        database_url="sqlite:///:memory:",
        catalog_path=Path("../shared/catalog/catalog.yaml"),
        catalog_schema_path=Path("../shared/catalog/schema.json"),
        smtp_host="",
        smtp_port=587,
        smtp_username="",
        smtp_password="",
        mail_from="ops@privacy-ghost.local",
        dryrun_dir=tmp_path / "outbox",
        verification_gate="strict",
    )
    base.update(overrides)
    return Settings(**base)


def _entry(**overrides) -> ServiceEntry:
    base = dict(
        slug="example",
        name="Example",
        category="saas",
        homepage="https://example.com",
        privacy_policy_url="https://example.com/privacy",
        deletion_mechanism="email_gdpr_ccpa",
        privacy_contact="privacy@example.com",
        identity_proof_required=("email_ownership",),
        response_sla_days=30,
        evidence_returned="email_confirmation",
        verification_status="unverified",
    )
    base.update(overrides)
    return ServiceEntry(**base)


def _user() -> UserRequestInput:
    return UserRequestInput(
        full_name="Alex Doe",
        primary_email="alex@example.com",
        account_identifiers=("alexdoe",),
        pseudonym_id="abc123",
    )


def test_dryrun_writes_eml_file(tmp_path: Path) -> None:
    s = _settings(tmp_path)
    mailer = Mailer(s)
    submission = assemble(_entry(), _user())

    result = mailer.send(submission, _entry())
    assert result.dry_run is True
    assert result.artifact_path is not None
    assert result.artifact_path.exists()
    raw = result.artifact_path.read_bytes()
    # Must contain the correlation ID header — the integrity anchor
    assert submission.correlation_id.encode() in raw
    assert b"From: ops@privacy-ghost.local" in raw
    assert b"To: privacy@example.com" in raw


def test_dryrun_bypasses_verification_gate_safely(tmp_path: Path) -> None:
    """Dry-run mode never sends mail; the gate isn't relevant."""
    s = _settings(tmp_path, verification_gate="strict")
    mailer = Mailer(s)
    # entry is `unverified` — strictest gate
    submission = assemble(_entry(), _user())
    result = mailer.send(submission, _entry())
    assert result.dry_run is True


def test_live_strict_gate_refuses_unverified(tmp_path: Path) -> None:
    """Force live mode + strict gate + unverified entry → must refuse."""
    s = _settings(
        tmp_path,
        mode="prod",
        smtp_host="smtp.example.com",
        smtp_username="u",
        smtp_password="p",
        verification_gate="strict",
    )
    mailer = Mailer(s)
    submission = assemble(_entry(), _user())
    with pytest.raises(VerificationGateError):
        mailer.send(submission, _entry())


def test_live_send_to_web_form_refuses(tmp_path: Path) -> None:
    """We never auto-submit web forms over SMTP — that's a manual paste job."""
    s = _settings(
        tmp_path,
        mode="prod",
        smtp_host="smtp.example.com",
        smtp_username="u",
        smtp_password="p",
        verification_gate="off",   # disable the other guard for this test
    )
    mailer = Mailer(s)
    entry = _entry(privacy_contact="https://example.com/privacy-form")
    submission = assemble(entry, _user())
    with pytest.raises(MailerError, match="web form"):
        mailer.send(submission, entry)


def test_pilot_gate_allows_pilot_passed(tmp_path: Path) -> None:
    """In pilot mode the gate must allow pilot_passed entries."""
    s = _settings(
        tmp_path,
        mode="prod",
        smtp_host="smtp.example.com",
        smtp_username="u",
        smtp_password="p",
        verification_gate="pilot",
    )
    mailer = Mailer(s)
    entry = _entry(verification_status="pilot_passed")
    submission = assemble(entry, _user())
    # We don't have real SMTP — but we should pass the gate check and then
    # fail at the network layer. So we expect MailerError NOT
    # VerificationGateError.
    with pytest.raises(Exception) as info:
        mailer.send(submission, entry)
    assert not isinstance(info.value, VerificationGateError)
