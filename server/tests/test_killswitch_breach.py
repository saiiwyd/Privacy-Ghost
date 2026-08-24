"""Tests for the Have I Been Pwned breach lookup — unit + route flow.

The HIBP key is a backend-only secret; tests assert the route refuses to run
without it and that the key never appears in the audit feed.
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
from privacy_ghost.killswitch.audit import AuditLog
from privacy_ghost.killswitch.audited_client import AuditedClient
from privacy_ghost.killswitch.breach import BreachLookupError, check_breaches
from privacy_ghost.killswitch.providers import GOOGLE
from privacy_ghost.settings import Settings

ROOT = Path(__file__).resolve().parents[2]
CATALOG = ROOT / "shared" / "catalog" / "catalog.yaml"
SCHEMA = ROOT / "shared" / "catalog" / "schema.json"

FAKE_TOKEN = "ya29.FAKE-ACCESS-TOKEN"
HIBP_PREFIX = "https://haveibeenpwned.com/api/v3/breachedaccount/"
_ADOBE = {"Name": "Adobe", "Domain": "adobe.com", "BreachDate": "2013-10-04", "PwnCount": 152445165}


def _handler(request: httpx.Request) -> httpx.Response:
    url = str(request.url)
    if url == GOOGLE.token_endpoint:
        return httpx.Response(200, json={
            "access_token": FAKE_TOKEN, "scope": "openid email",
            "expires_in": 3599, "token_type": "Bearer",
        })
    if url == GOOGLE.userinfo_endpoint:
        return httpx.Response(200, json={"email": "user@example.com", "name": "Test User"})
    if url.startswith(HIBP_PREFIX):
        return httpx.Response(200, json=[_ADOBE])
    return httpx.Response(404)


# ── unit ──────────────────────────────────────────────────────
def test_check_breaches_parses_results() -> None:
    log = AuditLog()
    with AuditedClient(log, transport=httpx.MockTransport(_handler)) as client:
        breaches = check_breaches(client, "user@example.com", api_key="k")
    assert len(breaches) == 1
    assert breaches[0].name == "Adobe"
    assert breaches[0].pwn_count == 152445165
    assert log.entries()[0].purpose == "breach.hibp"


def test_check_breaches_404_means_no_breaches() -> None:
    log = AuditLog()
    transport = httpx.MockTransport(lambda r: httpx.Response(404))
    with AuditedClient(log, transport=transport) as client:
        assert check_breaches(client, "clean@example.com", api_key="k") == []


def test_check_breaches_errors_on_bad_key_and_missing_key() -> None:
    log = AuditLog()
    transport = httpx.MockTransport(lambda r: httpx.Response(401))
    with AuditedClient(log, transport=transport) as client:
        with pytest.raises(BreachLookupError):
            check_breaches(client, "user@example.com", api_key="bad")
        with pytest.raises(BreachLookupError):
            check_breaches(client, "user@example.com", api_key="")  # no key


# ── route flow ────────────────────────────────────────────────
def _build_client(tmp_path: Path, *, hibp_key: str) -> TestClient:
    api_module._settings = None
    api_module._catalog = None
    api_module._mailer = None
    api_module._session_factory = None
    settings = Settings(
        mode="dev",
        database_url="sqlite:///" + str(tmp_path / "test.db"),
        catalog_path=CATALOG, catalog_schema_path=SCHEMA, dryrun_dir=tmp_path / "outbox",
        ks_google_client_id="cid", ks_google_client_secret="sec",
        ks_allowed_providers="google", ks_hibp_api_key=hibp_key,
    )
    app = create_app(settings)
    ks_routes.set_test_transport(httpx.MockTransport(_handler))
    return TestClient(app)


@pytest.fixture()
def client(tmp_path: Path) -> TestClient:
    return _build_client(tmp_path, hibp_key="test-hibp-key")


def _login(client: TestClient) -> str:
    r = client.get("/api/v1/auth/login", params={"provider": "google"}, follow_redirects=False)
    state = parse_qs(urlsplit(r.headers["location"]).query)["state"][0]
    r2 = client.get("/api/v1/auth/callback", params={"state": state, "code": "c"}, follow_redirects=False)
    assert r2.status_code == 302
    return client.cookies.get("ks_csrf")


def test_breach_route_returns_breaches(client: TestClient) -> None:
    csrf = _login(client)
    r = client.post("/api/v1/breach", headers={"X-KS-CSRF": csrf})
    assert r.status_code == 200, r.text
    body = r.json()
    assert body["count"] == 1
    assert body["breaches"][0]["name"] == "Adobe"
    # the HIBP key must never surface in the audit feed
    assert "test-hibp-key" not in client.get("/api/v1/audit").text


def test_breach_requires_csrf(client: TestClient) -> None:
    _login(client)
    assert client.post("/api/v1/breach").status_code == 403


def test_breach_503_without_key(tmp_path: Path) -> None:
    client = _build_client(tmp_path, hibp_key="")
    csrf = _login(client)
    r = client.post("/api/v1/breach", headers={"X-KS-CSRF": csrf})
    assert r.status_code == 503
