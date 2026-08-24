"""Tests for scan / revoke / erase — unit level + an end-to-end route flow.

All network is faked with ``httpx.MockTransport``; no real Google/SMTP calls.
"""

from __future__ import annotations

from pathlib import Path
from urllib.parse import parse_qs, urlsplit

import httpx
import pytest
from fastapi.testclient import TestClient

import privacy_ghost.api as api_module
import privacy_ghost.killswitch.routes as ks_routes
from privacy_ghost.api import create_app
from privacy_ghost.catalog import load_catalog
from privacy_ghost.killswitch.audit import AuditLog
from privacy_ghost.killswitch.audited_client import AuditedClient
from privacy_ghost.killswitch.deletion import erase_for_service
from privacy_ghost.killswitch.providers import GOOGLE
from privacy_ghost.killswitch.revoke import RevocationTarget, bulk_revoke
from privacy_ghost.killswitch.scan import derive_service, identify_from_headers, scan_inbox
from privacy_ghost.mailer import Mailer
from privacy_ghost.settings import Settings

ROOT = Path(__file__).resolve().parents[2]
CATALOG = ROOT / "shared" / "catalog" / "catalog.yaml"
SCHEMA = ROOT / "shared" / "catalog" / "schema.json"

FAKE_TOKEN = "ya29.FAKE-ACCESS-TOKEN"

_GMAIL_MESSAGES = {
    "m1": {"payload": {"headers": [
        {"name": "From", "value": "Spotify <no-reply@spotify.com>"},
        {"name": "Subject", "value": "Welcome to Spotify"},
    ]}},
    "m2": {"payload": {"headers": [
        {"name": "From", "value": "Daily News <news@example.com>"},
        {"name": "Subject", "value": "Your weekly digest"},
    ]}},
}


def _handler(request: httpx.Request) -> httpx.Response:
    url = str(request.url)
    path = request.url.path
    if url == GOOGLE.token_endpoint:
        return httpx.Response(200, json={
            "access_token": FAKE_TOKEN,
            "scope": "openid email https://www.googleapis.com/auth/gmail.metadata",
            "expires_in": 3599, "token_type": "Bearer",
        })
    if url == GOOGLE.userinfo_endpoint:
        return httpx.Response(200, json={"email": "user@example.com", "name": "Test User"})
    if url == GOOGLE.revocation_endpoint:
        return httpx.Response(200)
    if path.endswith("/users/me/messages"):
        return httpx.Response(200, json={"messages": [{"id": "m1"}, {"id": "m2"}]})
    if "/users/me/messages/" in path:
        mid = path.rsplit("/", 1)[-1]
        return httpx.Response(200, json=_GMAIL_MESSAGES.get(mid, {"payload": {"headers": []}}))
    return httpx.Response(404)


# ── unit: scan parsing ────────────────────────────────────────
def test_identify_from_headers_matches_registration_mail() -> None:
    app = identify_from_headers("Spotify <no-reply@spotify.com>", "Welcome to Spotify")
    assert app is not None
    assert app.service == "spotify"
    assert app.sender_domain == "spotify.com"
    assert app.matched_keyword == "welcome to"
    # non-registration subject → no match
    assert identify_from_headers("News <news@example.com>", "Your weekly digest") is None


def test_derive_service_strips_noise_subdomains() -> None:
    assert derive_service("noreply.spotify.com") == "spotify"
    assert derive_service("mail.notion.so") == "notion"
    assert derive_service("figma.com") == "figma"


def test_scan_inbox_via_mock_transport_records_each_call() -> None:
    log = AuditLog()
    with AuditedClient(log, transport=httpx.MockTransport(_handler)) as client:
        apps = scan_inbox(client, FAKE_TOKEN, max_messages=10)
    assert {a.service for a in apps} == {"spotify"}  # m2 excluded (no keyword)
    assert len(log) == 3  # 1 list + 2 message fetches


# ── unit: bulk revoke ─────────────────────────────────────────
def test_bulk_revoke_captures_success_and_bad_target() -> None:
    log = AuditLog()
    targets = [
        RevocationTarget("ok", "tok1", GOOGLE.revocation_endpoint),
        RevocationTarget("bad", "tok2", ""),  # no endpoint → ValueError captured
    ]
    with AuditedClient(log, transport=httpx.MockTransport(lambda r: httpx.Response(200))) as client:
        results = bulk_revoke(client, targets, audit=log)
    by_label = {r.label: r for r in results}
    assert by_label["ok"].revoked is True
    assert by_label["bad"].revoked is False
    assert by_label["bad"].detail == "ValueError"


# ── unit: erase assembly (dry-run) ────────────────────────────
def test_erase_for_service_dry_run_binds_identity(tmp_path: Path) -> None:
    settings = Settings(mode="dev", catalog_path=CATALOG, catalog_schema_path=SCHEMA,
                        mail_from="ops@privacy-ghost.local", dryrun_dir=tmp_path / "outbox")
    catalog = load_catalog(CATALOG, SCHEMA)
    out = erase_for_service(
        catalog=catalog, mailer=Mailer(settings), settings=settings,
        service_slug="spotify", full_name="Test User", primary_email="user@example.com",
    )
    assert out["mode"] == "dry_run"
    assert "Test User" in out["preview"]   # bound to the supplied identity
    assert out["recipient"]


def test_erase_for_service_rejects_in_account_only(tmp_path: Path) -> None:
    settings = Settings(mode="dev", catalog_path=CATALOG, catalog_schema_path=SCHEMA,
                        dryrun_dir=tmp_path / "outbox")
    catalog = load_catalog(CATALOG, SCHEMA)
    with pytest.raises(ValueError, match="in_account_only"):
        erase_for_service(catalog=catalog, mailer=Mailer(settings), settings=settings,
                          service_slug="quora", full_name="X", primary_email="x@y.co")


# ── end-to-end route flow ─────────────────────────────────────
@pytest.fixture()
def client(tmp_path: Path) -> TestClient:
    api_module._settings = None
    api_module._catalog = None
    api_module._mailer = None
    api_module._session_factory = None

    settings = Settings(
        mode="dev",
        database_url="sqlite:///" + str(tmp_path / "test.db"),
        catalog_path=CATALOG, catalog_schema_path=SCHEMA,
        dryrun_dir=tmp_path / "outbox",
        ks_google_client_id="test-client-id.apps.googleusercontent.com",
        ks_google_client_secret="test-secret",
        ks_oauth_redirect_base="http://localhost:8000",
        ks_allowed_providers="google",
    )
    app = create_app(settings)
    ks_routes.set_test_transport(httpx.MockTransport(_handler))
    return TestClient(app)


def _login(client: TestClient) -> str:
    """Drive login → callback; return the CSRF token."""
    r = client.get("/api/v1/auth/login", params={"provider": "google"}, follow_redirects=False)
    state = parse_qs(urlsplit(r.headers["location"]).query)["state"][0]
    r2 = client.get("/api/v1/auth/callback", params={"state": state, "code": "fake-code"}, follow_redirects=False)
    assert r2.status_code == 302, r2.text
    # the session bound the OAuth-verified email
    assert client.get("/api/v1/session").json()["email"] == "user@example.com"
    return client.cookies.get("ks_csrf")


def test_scan_revoke_erase_flow_with_human_audit(client: TestClient) -> None:
    csrf = _login(client)

    # scan
    r_scan = client.post("/api/v1/scan/mail", headers={"X-KS-CSRF": csrf})
    assert r_scan.status_code == 200, r_scan.text
    services = {a["service"] for a in r_scan.json()["identified_apps"]}
    assert "spotify" in services

    # revoke (one external target + the session's own token)
    r_rev = client.post("/api/v1/janitor/revoke", headers={"X-KS-CSRF": csrf}, json={
        "targets": [{"label": "figma", "token": "tok-figma", "revocation_endpoint": GOOGLE.revocation_endpoint}],
        "include_self": True,
    })
    assert r_rev.status_code == 200, r_rev.text
    assert r_rev.json()["revoked"] == 2
    assert r_rev.json()["total"] == 2

    # erase (dry-run preview, bound to the OAuth-verified identity)
    r_erase = client.post("/api/v1/janitor/erase", headers={"X-KS-CSRF": csrf}, json={"service_slug": "spotify"})
    assert r_erase.status_code == 200, r_erase.text
    assert r_erase.json()["mode"] == "dry_run"
    assert "Test User" in r_erase.json()["preview"]

    # the live terminal feed carries human-readable narration
    texts = [e["text"] for e in client.get("/api/v1/audit").json()["entries"]]
    assert any("Scanning inbox metadata" in t for t in texts)
    assert any("Revoking target OAuth token" in t for t in texts)
    assert any("erasure request" in t.lower() for t in texts)
    assert FAKE_TOKEN not in client.get("/api/v1/audit").text


def test_janitor_actions_require_csrf(client: TestClient) -> None:
    _login(client)
    assert client.post("/api/v1/scan/mail").status_code == 403
    assert client.post("/api/v1/janitor/revoke", json={"targets": []}).status_code == 403
    assert client.post("/api/v1/janitor/erase", json={"service_slug": "spotify"}).status_code == 403


def test_erase_requires_verified_email(client: TestClient) -> None:
    csrf = _login(client)
    # simulate a session that never got an email (email scope absent)
    sid = client.cookies.get("ks_session")
    ks_routes._get_store().get(sid).email = ""
    r = client.post("/api/v1/janitor/erase", headers={"X-KS-CSRF": csrf}, json={"service_slug": "spotify"})
    assert r.status_code == 409


def test_erase_unknown_service_is_422(client: TestClient) -> None:
    csrf = _login(client)
    r = client.post("/api/v1/janitor/erase", headers={"X-KS-CSRF": csrf}, json={"service_slug": "nope"})
    assert r.status_code == 422
