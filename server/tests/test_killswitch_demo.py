"""Demo mode — the full flow runs with no real Google/HIBP credentials.

Demo is dev-only; these tests also assert it is hidden when disabled.
"""

from __future__ import annotations

from pathlib import Path

import pytest
from fastapi.testclient import TestClient

import privacy_ghost.api as api_module
from privacy_ghost.api import create_app
from privacy_ghost.settings import Settings

ROOT = Path(__file__).resolve().parents[2]
CATALOG = ROOT / "shared" / "catalog" / "catalog.yaml"
SCHEMA = ROOT / "shared" / "catalog" / "schema.json"


def _build_client(tmp_path: Path, *, demo: bool) -> TestClient:
    api_module._settings = None
    api_module._catalog = None
    api_module._mailer = None
    api_module._session_factory = None
    settings = Settings(
        mode="dev",
        database_url="sqlite:///" + str(tmp_path / "test.db"),
        catalog_path=CATALOG, catalog_schema_path=SCHEMA, dryrun_dir=tmp_path / "outbox",
        ks_demo=demo,
        # deliberately NO Google creds and NO HIBP key — demo must work anyway
    )
    return TestClient(create_app(settings))


@pytest.fixture()
def client(tmp_path: Path) -> TestClient:
    return _build_client(tmp_path, demo=True)


def _demo_login(client: TestClient) -> str:
    r = client.get("/api/v1/auth/demo", follow_redirects=False)
    assert r.status_code == 302, r.text
    assert "/killswitch" in r.headers["location"]
    assert client.cookies.get("ks_session")
    return client.get("/api/v1/session").json()["csrf_token"]


def test_config_reports_demo_enabled(client: TestClient) -> None:
    cfg = client.get("/api/v1/config").json()
    assert cfg["demo_enabled"] is True
    assert "google" in cfg["providers"]


def test_demo_login_binds_simulated_identity(client: TestClient) -> None:
    _demo_login(client)
    s = client.get("/api/v1/session").json()
    assert s["provider"] == "demo"
    assert s["email"] == "alex.demo@example.com"


def test_demo_scan_returns_fixture_apps(client: TestClient) -> None:
    csrf = _demo_login(client)
    r = client.post("/api/v1/scan/mail", headers={"X-KS-CSRF": csrf})
    assert r.status_code == 200, r.text
    body = r.json()
    assert body["count"] == 7
    assert "spotify" in {a["service"] for a in body["identified_apps"]}


def test_demo_revoke_is_simulated(client: TestClient) -> None:
    csrf = _demo_login(client)
    r = client.post("/api/v1/janitor/revoke", headers={"X-KS-CSRF": csrf},
                    json={"targets": [{"label": "figma", "token": "x", "revocation_endpoint": "x"}], "include_self": True})
    assert r.status_code == 200, r.text
    assert r.json()["revoked"] == 2
    assert all(x["revoked"] for x in r.json()["results"])


def test_demo_breach_needs_no_key(client: TestClient) -> None:
    csrf = _demo_login(client)
    r = client.post("/api/v1/breach", headers={"X-KS-CSRF": csrf})
    assert r.status_code == 200, r.text
    assert r.json()["count"] == 3  # fixture breaches, no HIBP key configured


def test_demo_erase_dry_run_bound_to_demo_identity(client: TestClient) -> None:
    csrf = _demo_login(client)
    r = client.post("/api/v1/janitor/erase", headers={"X-KS-CSRF": csrf}, json={"service_slug": "spotify"})
    assert r.status_code == 200, r.text
    assert r.json()["mode"] == "dry_run"
    assert "Alex Demo" in r.json()["preview"]


def test_demo_self_destruct_flushes(client: TestClient) -> None:
    csrf = _demo_login(client)
    r = client.post("/api/v1/auth/self-destruct", headers={"X-KS-CSRF": csrf})
    assert r.status_code == 200, r.text
    assert r.json()["token_revoked"] is True
    assert client.get("/api/v1/session").status_code == 401


def test_demo_hidden_when_disabled(tmp_path: Path) -> None:
    client = _build_client(tmp_path, demo=False)
    assert client.get("/api/v1/config").json()["demo_enabled"] is False
    assert client.get("/api/v1/auth/demo", follow_redirects=False).status_code == 404
