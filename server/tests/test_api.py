"""End-to-end API tests against the FastAPI app, with in-memory SQLite."""

from __future__ import annotations

from pathlib import Path

import pytest
from fastapi.testclient import TestClient

import privacy_ghost.api as api_module
from privacy_ghost.api import create_app
from privacy_ghost.settings import Settings


ROOT = Path(__file__).resolve().parents[2]


@pytest.fixture()
def client(tmp_path: Path) -> TestClient:
    # Reset module-level singletons between tests
    api_module._settings = None
    api_module._catalog = None
    api_module._mailer = None
    api_module._session_factory = None

    settings = Settings(
        mode="dev",
        database_url="sqlite:///" + str(tmp_path / "test.db"),
        catalog_path=ROOT / "shared" / "catalog" / "catalog.yaml",
        catalog_schema_path=ROOT / "shared" / "catalog" / "schema.json",
        smtp_host="",
        smtp_port=587,
        smtp_username="",
        smtp_password="",
        mail_from="ops@privacy-ghost.local",
        dryrun_dir=tmp_path / "outbox",
        verification_gate="strict",
    )
    app = create_app(settings)
    return TestClient(app)


def test_root_reports_dry_run_in_dev(client: TestClient) -> None:
    r = client.get("/")
    r.raise_for_status()
    body = r.json()
    assert body["mode"] == "dev"
    assert body["dry_run"] is True
    assert body["catalog_entries"] == 25


def test_catalog_default_is_empty_under_strict_gate(client: TestClient) -> None:
    """Strict gate + zero launch_ready entries → endpoint returns empty list."""
    r = client.get("/catalog")
    r.raise_for_status()
    assert r.json() == []


def test_catalog_include_unverified_returns_all(client: TestClient) -> None:
    r = client.get("/catalog", params={"include_unverified": "true"})
    r.raise_for_status()
    body = r.json()
    assert len(body) == 25
    slugs = {e["slug"] for e in body}
    assert {"spotify", "linkedin", "discord"} <= slugs


def test_create_request_dryrun_succeeds_for_email_entry(client: TestClient) -> None:
    r = client.post(
        "/requests",
        json={
            "service_slug": "spotify",
            "full_name": "Alex Doe",
            "account_identifiers": ["alex@example.com"],
        },
        headers={"X-User-Email": "alex@example.com"},
    )
    assert r.status_code == 201, r.text
    body = r.json()
    assert body["service_slug"] == "spotify"
    assert body["dry_run"] is True
    assert body["status"] == "queued"
    assert body["correlation_id"]
    assert body["artifact_path"] is not None


def test_create_request_for_in_account_service_is_rejected(client: TestClient) -> None:
    r = client.post(
        "/requests",
        json={
            "service_slug": "quora",
            "full_name": "Alex Doe",
        },
        headers={"X-User-Email": "alex@example.com"},
    )
    assert r.status_code == 422
    assert "in_account_only" in r.text


def test_get_request_round_trip(client: TestClient) -> None:
    r = client.post(
        "/requests",
        json={"service_slug": "spotify", "full_name": "Alex"},
        headers={"X-User-Email": "alex@example.com"},
    )
    correlation = r.json()["correlation_id"]

    r2 = client.get(f"/requests/{correlation}")
    r2.raise_for_status()
    assert r2.json()["correlation_id"] == correlation


def test_unknown_slug_404s(client: TestClient) -> None:
    r = client.post(
        "/requests",
        json={"service_slug": "does-not-exist", "full_name": "Alex"},
        headers={"X-User-Email": "alex@example.com"},
    )
    assert r.status_code == 404
