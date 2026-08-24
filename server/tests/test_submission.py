"""Submission assembly tests — pure functions, no I/O."""

from __future__ import annotations

import pytest

from privacy_ghost.catalog import ServiceEntry
from privacy_ghost.submission import (
    UserRequestInput,
    assemble,
    assemble_probe,
)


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


def _user(**overrides) -> UserRequestInput:
    base = dict(
        full_name="Alex Doe",
        primary_email="alex@example.com",
        account_identifiers=("alexdoe",),
        pseudonym_id="abc123",
    )
    base.update(overrides)
    return UserRequestInput(**base)


def test_user_input_validates_email() -> None:
    with pytest.raises(ValueError):
        UserRequestInput(full_name="x", primary_email="not-an-email")


def test_user_input_requires_name() -> None:
    with pytest.raises(ValueError):
        UserRequestInput(full_name="   ", primary_email="a@b.co")


def test_assemble_basic_email_submission() -> None:
    s = assemble(_entry(), _user())
    assert s.recipient == "privacy@example.com"
    assert s.is_web_form is False
    assert "GDPR Article 17" in s.subject
    assert "Alex Doe" in s.body
    assert "alexdoe" in s.body
    assert s.correlation_id in s.body
    assert len(s.correlation_id) >= 16


def test_assemble_with_web_form_contact_flags_it() -> None:
    entry = _entry(privacy_contact="https://example.com/privacy-request")
    s = assemble(entry, _user())
    assert s.is_web_form is True
    assert s.recipient.startswith("https://")


def test_assemble_refuses_in_account_only() -> None:
    entry = _entry(deletion_mechanism="in_account_only", privacy_contact="")
    with pytest.raises(ValueError, match="in_account_only"):
        assemble(entry, _user())


def test_assemble_includes_no_identifiers_gracefully() -> None:
    s = assemble(_entry(), _user(account_identifiers=()))
    assert "<none provided>" in s.body


def test_assemble_correlation_ids_are_unique() -> None:
    a = assemble(_entry(), _user())
    b = assemble(_entry(), _user())
    assert a.correlation_id != b.correlation_id


def test_probe_builds_for_email_contact() -> None:
    p = assemble_probe(_entry(), mail_from="ops@privacy-ghost.local")
    assert p.recipient == "privacy@example.com"
    assert "verification probe" in p.body
    assert "Example" in p.body


def test_probe_refuses_empty_contact() -> None:
    entry = _entry(deletion_mechanism="in_account_only", privacy_contact="")
    with pytest.raises(ValueError, match="privacy_contact"):
        assemble_probe(entry, mail_from="ops@privacy-ghost.local")
