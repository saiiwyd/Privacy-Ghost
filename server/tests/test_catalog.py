"""Catalog loader & schema-validation tests."""

from __future__ import annotations

import json
from pathlib import Path

import pytest
import yaml

from privacy_ghost.catalog import CatalogError, load_catalog


ROOT = Path(__file__).resolve().parents[2]
CATALOG = ROOT / "shared" / "catalog" / "catalog.yaml"
SCHEMA = ROOT / "shared" / "catalog" / "schema.json"


def test_loads_real_catalog() -> None:
    c = load_catalog(CATALOG, SCHEMA)
    assert c.version
    assert len(c.entries) == 25
    # Sanity — slugs are unique
    slugs = [e.slug for e in c.entries]
    assert len(set(slugs)) == len(slugs)


def test_every_entry_is_currently_unverified() -> None:
    """v0.1 invariant: nothing has been verified yet, so no entry is launch_ready.

    When this test starts failing it means a real pilot completed — at that
    point, rewrite the assertion to enforce the catalog-quality SLA
    (e.g. 'at least N launch_ready entries before public exposure').
    """
    c = load_catalog(CATALOG, SCHEMA)
    for e in c.entries:
        assert e.verification_status == "unverified", (
            f"{e.slug} is no longer unverified — update this test."
        )


def test_by_slug_and_with_status_lookup() -> None:
    c = load_catalog(CATALOG, SCHEMA)
    assert c.by_slug("spotify") is not None
    assert c.by_slug("does-not-exist") is None
    assert c.with_status("launch_ready") == ()
    assert len(c.with_status("unverified")) == 25


def test_missing_catalog_path_raises(tmp_path: Path) -> None:
    with pytest.raises(CatalogError):
        load_catalog(tmp_path / "missing.yaml", SCHEMA)


def test_schema_violation_is_reported(tmp_path: Path) -> None:
    bad = {
        "version": "0.0.1",
        "entries": [
            {
                "slug": "BAD",                # invalid: uppercase
                "name": "x",
                "category": "invented",      # invalid enum
                "homepage": "not-a-url",
                "privacy_policy_url": "not-a-url",
                "deletion_mechanism": "email_gdpr_ccpa",
                "privacy_contact": "x@y.com",
                "identity_proof_required": [],
                "response_sla_days": 30,
                "evidence_returned": "email_confirmation",
                "verification_status": "unverified",
            }
        ],
    }
    bad_path = tmp_path / "bad.yaml"
    bad_path.write_text(yaml.safe_dump(bad), encoding="utf-8")

    with pytest.raises(CatalogError) as info:
        load_catalog(bad_path, SCHEMA)

    msg = str(info.value)
    # The error must surface the actual offending fields
    assert "slug" in msg or "category" in msg or "homepage" in msg


def test_jsonschema_file_is_valid_json() -> None:
    """Belt & braces — the schema file itself is well-formed JSON."""
    json.loads(SCHEMA.read_text(encoding="utf-8"))
