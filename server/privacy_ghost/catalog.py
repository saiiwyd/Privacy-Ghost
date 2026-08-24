"""Catalog loader + validator.

Loads ``shared/catalog/catalog.yaml`` and validates every entry against
``shared/catalog/schema.json``. No DB. No network. No side effects.

The catalog is loaded once on startup and re-loadable from the CLI. The
in-memory representation is a tuple of frozen Pydantic models so callers
cannot mutate it.
"""

from __future__ import annotations

import json
from datetime import date
from pathlib import Path
from typing import Iterable, Literal

import yaml
from jsonschema import Draft7Validator
from pydantic import BaseModel, ConfigDict


Category = Literal[
    "social", "saas", "commerce", "streaming",
    "communication", "finance", "dating", "gaming",
]
DeletionMechanism = Literal["email_gdpr_ccpa", "in_account_only", "both", "web_form"]
VerificationStatus = Literal[
    "unverified", "contact_verified", "pilot_passed",
    "launch_ready", "launch_blocked",
]
IdentityProof = Literal[
    "email_ownership", "government_id", "account_username",
    "last_login_or_payment", "notarized_affidavit",
]
EvidenceReturned = Literal["email_confirmation", "in_app_notice", "none"]


class ServiceEntry(BaseModel):
    """A single supported service. Immutable."""
    model_config = ConfigDict(frozen=True, extra="forbid")

    slug: str
    name: str
    category: Category
    homepage: str
    privacy_policy_url: str
    deletion_mechanism: DeletionMechanism
    privacy_contact: str
    identity_proof_required: tuple[IdentityProof, ...]
    response_sla_days: int
    evidence_returned: EvidenceReturned
    verification_status: VerificationStatus
    verified_at: date | None = None
    verified_by: str | None = None
    notes: str = ""


class Catalog(BaseModel):
    """Top-level catalog document."""
    model_config = ConfigDict(frozen=True, extra="forbid")

    version: str
    updated_at: date | None = None
    entries: tuple[ServiceEntry, ...]

    # ── lookup helpers ────────────────────────────────────────
    def by_slug(self, slug: str) -> ServiceEntry | None:
        for e in self.entries:
            if e.slug == slug:
                return e
        return None

    def with_status(self, *statuses: VerificationStatus) -> tuple[ServiceEntry, ...]:
        wanted = set(statuses)
        return tuple(e for e in self.entries if e.verification_status in wanted)


class CatalogError(Exception):
    """Raised when the catalog file is missing, malformed, or schema-invalid."""


def load_catalog(
    catalog_path: Path,
    schema_path: Path,
) -> Catalog:
    """Load + schema-validate + parse the catalog. Raises CatalogError on any issue."""
    if not catalog_path.exists():
        raise CatalogError(f"Catalog file not found: {catalog_path}")
    if not schema_path.exists():
        raise CatalogError(f"Schema file not found: {schema_path}")

    raw_yaml = yaml.safe_load(catalog_path.read_text(encoding="utf-8"))
    raw_schema = json.loads(schema_path.read_text(encoding="utf-8"))

    validator = Draft7Validator(raw_schema)
    errors = sorted(validator.iter_errors(raw_yaml), key=lambda e: e.path)
    if errors:
        # Surface every violation so a single load run shows the full picture.
        msg_lines = [f"Catalog failed schema validation ({len(errors)} errors):"]
        for err in errors:
            loc = "/".join(str(p) for p in err.absolute_path) or "<root>"
            msg_lines.append(f"  - {loc}: {err.message}")
        raise CatalogError("\n".join(msg_lines))

    try:
        return Catalog(**raw_yaml)
    except Exception as exc:  # pydantic ValidationError or anything weird
        raise CatalogError(f"Catalog failed Pydantic validation: {exc}") from exc


def slugs(catalog: Catalog) -> Iterable[str]:
    return (e.slug for e in catalog.entries)
