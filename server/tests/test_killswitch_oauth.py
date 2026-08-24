"""OAuth/PKCE unit tests + an end-to-end auth → session → self-destruct flow.

Network is faked with ``httpx.MockTransport`` injected into the Killswitch
layer, so no real provider calls are made.
"""

from __future__ import annotations

import base64
import hashlib
import json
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
from privacy_ghost.killswitch.oauth import (
    build_authorization_url,
    exchange_code_for_tokens,
    generate_pkce_pair,
    revoke_token,
)
from privacy_ghost.killswitch.providers import GOOGLE, MICROSOFT
from privacy_ghost.settings import Settings

ROOT = Path(__file__).resolve().parents[2]

FAKE_TOKEN = "ya29.FAKE-ACCESS-TOKEN"


# ── pure OAuth helpers ────────────────────────────────────────
def test_pkce_pair_is_s256_verifiable() -> None:
    verifier, challenge = generate_pkce_pair()
    assert 43 <= len(verifier) <= 128
    expected = (
        base64.urlsafe_b64encode(hashlib.sha256(verifier.encode("ascii")).digest())
        .rstrip(b"=")
        .decode("ascii")
    )
    assert challenge == expected


def test_authorization_url_uses_pkce_and_no_offline_access() -> None:
    auth = build_authorization_url(GOOGLE, client_id="cid", redirect_uri="https://app/cb")
    params = parse_qs(urlsplit(auth.url).query)
    assert auth.url.startswith(GOOGLE.authorization_endpoint)
    assert params["code_challenge_method"] == ["S256"]
    assert "code_challenge" in params
    assert params["response_type"] == ["code"]
    # zero-knowledge posture: no refresh token requested
    assert "access_type" not in params
    assert params["scope"][0].split() == list(GOOGLE.default_scopes)
    assert auth.state and auth.code_verifier


def test_exchange_code_for_tokens_via_mock_transport() -> None:
    log = AuditLog()

    def handler(request: httpx.Request) -> httpx.Response:
        assert str(request.url) == GOOGLE.token_endpoint
        return httpx.Response(
            200,
            json={
                "access_token": FAKE_TOKEN,
                "scope": "openid email",
                "expires_in": 3599,
                "token_type": "Bearer",
            },
        )

    with AuditedClient(log, transport=httpx.MockTransport(handler)) as client:
        result = exchange_code_for_tokens(
            GOOGLE,
            code="auth-code",
            code_verifier="verifier",
            client_id="cid",
            client_secret="secret",
            redirect_uri="https://app/cb",
            client=client,
        )
    assert result.access_token == FAKE_TOKEN
    assert "openid" in result.scopes
    assert log.entries()[0].purpose == "oauth.token_exchange"


def test_revoke_token_true_on_2xx_and_errors_without_endpoint() -> None:
    log = AuditLog()
    with AuditedClient(log, transport=httpx.MockTransport(lambda r: httpx.Response(200))) as client:
        assert revoke_token(GOOGLE, token=FAKE_TOKEN, client=client) is True
    # provider with no revocation endpoint configured → ValueError
    with AuditedClient(log, transport=httpx.MockTransport(lambda r: httpx.Response(200))) as client:
        with pytest.raises(ValueError):
            revoke_token(MICROSOFT, token=FAKE_TOKEN, client=client)


# ── end-to-end route flow ─────────────────────────────────────
def _mock_handler(request: httpx.Request) -> httpx.Response:
    url = str(request.url)
    if url == GOOGLE.token_endpoint:
        return httpx.Response(
            200,
            json={
                "access_token": FAKE_TOKEN,
                "scope": "openid email https://www.googleapis.com/auth/gmail.metadata",
                "expires_in": 3599,
                "token_type": "Bearer",
            },
        )
    if url == GOOGLE.revocation_endpoint:
        return httpx.Response(200)
    if url == GOOGLE.userinfo_endpoint:
        return httpx.Response(200, json={"email": "user@example.com", "name": "Test User"})
    return httpx.Response(404)


@pytest.fixture()
def client(tmp_path: Path) -> TestClient:
    api_module._settings = None
    api_module._catalog = None
    api_module._mailer = None
    api_module._session_factory = None

    settings = Settings(
        mode="dev",
        database_url="sqlite:///" + str(tmp_path / "test.db"),
        catalog_path=ROOT / "shared" / "catalog" / "catalog.yaml",
        catalog_schema_path=ROOT / "shared" / "catalog" / "schema.json",
        ks_google_client_id="test-client-id.apps.googleusercontent.com",
        ks_google_client_secret="test-secret",
        ks_oauth_redirect_base="http://localhost:8000",
        ks_session_ttl_seconds=900,
        ks_allowed_providers="google",
    )
    app = create_app(settings)
    # Inject the faked network into the Killswitch layer (without resetting the
    # catalog/mailer wired during create_app).
    ks_routes.set_test_transport(httpx.MockTransport(_mock_handler))
    return TestClient(app)


def _do_login_and_callback(client: TestClient) -> str:
    """Drive login → callback; return the CSRF token from the cookie jar."""
    r = client.get("/api/v1/auth/login", params={"provider": "google"}, follow_redirects=False)
    assert r.status_code == 302
    location = r.headers["location"]
    assert location.startswith(GOOGLE.authorization_endpoint)
    state = parse_qs(urlsplit(location).query)["state"][0]

    r2 = client.get(
        "/api/v1/auth/callback",
        params={"state": state, "code": "fake-auth-code"},
        follow_redirects=False,
    )
    # callback redirects to the SPA dashboard with cookies set on the 302
    assert r2.status_code == 302, r2.text
    assert "/killswitch" in r2.headers["location"]
    assert FAKE_TOKEN not in r2.headers.get("location", "")  # no token in the URL
    assert client.cookies.get("ks_session")  # httpOnly handle set
    assert client.cookies.get("ks_csrf")
    return client.cookies.get("ks_csrf")


def test_login_requires_configured_known_provider(client: TestClient) -> None:
    r = client.get("/api/v1/auth/login", params={"provider": "myspace"}, follow_redirects=False)
    assert r.status_code == 400
    # declared-but-unimplemented provider is also rejected
    r2 = client.get("/api/v1/auth/login", params={"provider": "apple"}, follow_redirects=False)
    assert r2.status_code == 400


def test_callback_rejects_unknown_state(client: TestClient) -> None:
    r = client.get("/api/v1/auth/callback", params={"state": "forged", "code": "x"})
    assert r.status_code == 400


def test_full_flow_session_audit_and_self_destruct(client: TestClient) -> None:
    csrf = _do_login_and_callback(client)

    # session status leaks no token
    r_sess = client.get("/api/v1/session")
    assert r_sess.status_code == 200
    assert r_sess.json()["provider"] == "google"
    assert FAKE_TOKEN not in r_sess.text

    # the token-exchange call is visible in the transparency feed, query stripped
    r_audit = client.get("/api/v1/audit")
    assert r_audit.status_code == 200
    entries = r_audit.json()["entries"]
    assert any(e["purpose"] == "oauth.token_exchange" for e in entries)
    assert all("?" not in (e["path"] or "") for e in entries)  # query strings stripped
    assert FAKE_TOKEN not in r_audit.text

    # self-destruct needs the CSRF token
    assert client.post("/api/v1/auth/self-destruct").status_code == 403

    r_destroy = client.post("/api/v1/auth/self-destruct", headers={"X-KS-CSRF": csrf})
    assert r_destroy.status_code == 200, r_destroy.text
    assert r_destroy.json()["token_revoked"] is True

    # session is gone after self-destruct
    assert client.get("/api/v1/session").status_code == 401


def test_session_and_audit_require_a_session(client: TestClient) -> None:
    assert client.get("/api/v1/session").status_code == 401
    assert client.get("/api/v1/audit").status_code == 401
    assert client.post("/api/v1/auth/self-destruct").status_code == 401
