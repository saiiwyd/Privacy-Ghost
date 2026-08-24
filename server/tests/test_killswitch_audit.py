"""Tests for the transparency audit log + the audited HTTP client.

The central guarantees here: every outbound call is recorded, and no secret
(token, query string, body) can ever land in an audit entry.
"""

from __future__ import annotations

import httpx
import pytest

from privacy_ghost.killswitch.audit import AuditLog
from privacy_ghost.killswitch.audited_client import AuditedClient


def test_record_strips_query_string_and_uppercases_method() -> None:
    log = AuditLog()
    log.record(
        method="post",
        url="https://oauth2.googleapis.com/token?code=AUTH-SECRET&state=xyz",
        status=200,
        purpose="oauth.token_exchange",
        duration_ms=12,
    )
    (entry,) = log.entries()
    assert entry.method == "POST"
    assert entry.host == "oauth2.googleapis.com"
    assert entry.path == "/token"          # query discarded entirely
    assert entry.seq == 0
    assert "AUTH-SECRET" not in str(entry.as_dict())
    assert "code" not in entry.path


def test_entries_since_supports_stream_resume() -> None:
    log = AuditLog()
    for _ in range(3):
        log.record(method="get", url="https://x/y", status=200, purpose="p")
    assert len(log.entries_since(-1)) == 3   # everything
    assert len(log.entries_since(0)) == 2    # after seq 0
    assert len(log.entries_since(2)) == 0


def test_audited_client_records_each_call_without_secrets() -> None:
    log = AuditLog()
    transport = httpx.MockTransport(lambda request: httpx.Response(204))
    with AuditedClient(log, transport=transport) as client:
        client.get(
            "https://api.example.com/v3/breachedaccount/me?truncateResponse=false",
            purpose="hibp.breach",
            headers={"Authorization": "Bearer SECRET-TOKEN", "hibp-api-key": "KEY"},
        )
    assert len(log) == 1
    (entry,) = log.entries()
    assert entry.status == 204
    assert entry.purpose == "hibp.breach"
    assert entry.path == "/v3/breachedaccount/me"
    blob = str(entry.as_dict())
    assert "SECRET-TOKEN" not in blob
    assert "truncateResponse" not in blob
    assert "KEY" not in blob


def test_audited_client_records_entry_even_on_transport_error() -> None:
    log = AuditLog()

    def boom(request: httpx.Request) -> httpx.Response:
        raise httpx.ConnectError("connection refused")

    transport = httpx.MockTransport(boom)
    with AuditedClient(log, transport=transport) as client:
        with pytest.raises(httpx.HTTPError):
            client.get("https://down.example.com/x", purpose="probe")

    assert len(log) == 1
    (entry,) = log.entries()
    assert entry.status is None
    assert entry.error  # exception class name recorded, not the message internals
