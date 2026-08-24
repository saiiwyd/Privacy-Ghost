"""FastAPI routes.

Thin layer. Reads the catalog, persists requests, hands assembly off to
submission.py and sending off to mailer.py. No business logic lives here.

Auth is a TODO for M2 — every endpoint that mutates accepts an
``X-User-Email`` header and either looks up or creates the user row.
This is explicitly insecure and is documented as such in the README.
"""

from __future__ import annotations

import secrets
from typing import Annotated

from fastapi import Depends, FastAPI, Header, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, ConfigDict, EmailStr, Field
from sqlalchemy.orm import Session

from . import __version__
from .catalog import Catalog, CatalogError, ServiceEntry, load_catalog
from .db import (
    create_engine_for,
    init_schema,
    make_session_factory,
    yield_session,
)
from .killswitch.routes import init_killswitch, router as killswitch_router
from .mailer import Mailer, MailerError, VerificationGateError
from .models import DeletionRequest, Evidence, User
from .settings import Settings, get_settings
from .submission import UserRequestInput, assemble


# ── lifespan-managed singletons ───────────────────────────────
_settings: Settings | None = None
_catalog: Catalog | None = None
_mailer: Mailer | None = None
_session_factory = None


def _get_settings() -> Settings:
    assert _settings is not None, "App not initialized"
    return _settings


def _get_catalog() -> Catalog:
    assert _catalog is not None, "App not initialized"
    return _catalog


def _get_mailer() -> Mailer:
    assert _mailer is not None, "App not initialized"
    return _mailer


def _session() -> Session:
    assert _session_factory is not None, "App not initialized"
    yield from yield_session(_session_factory)


# ── DTOs ──────────────────────────────────────────────────────
class ServiceEntryOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    slug: str
    name: str
    category: str
    deletion_mechanism: str
    response_sla_days: int
    verification_status: str


class CreateDeletionRequest(BaseModel):
    service_slug: str
    full_name: str = Field(min_length=1, max_length=200)
    account_identifiers: list[str] = Field(default_factory=list, max_length=10)


class DeletionRequestOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    service_slug: str
    correlation_id: str
    status: str
    dry_run: bool
    recipient: str
    subject: str
    artifact_path: str | None
    smtp_response: str | None
    created_at: str
    sent_at: str | None
    last_status_change_at: str


# ── app factory ───────────────────────────────────────────────
def create_app(settings: Settings | None = None) -> FastAPI:
    global _settings, _catalog, _mailer, _session_factory

    _settings = settings or get_settings()

    try:
        _catalog = load_catalog(
            catalog_path=_settings.catalog_path,
            schema_path=_settings.catalog_schema_path,
        )
    except CatalogError as exc:
        # Fail loudly at startup — the catalog is required.
        raise RuntimeError(f"Cannot start: {exc}") from exc

    engine = create_engine_for(_settings)
    init_schema(engine)
    _session_factory = make_session_factory(engine)
    _mailer = Mailer(_settings)

    app = FastAPI(
        title="Privacy Ghost API",
        version=__version__,
        description=(
            "Kill Switch v0.1 — submission engine for verified consumer "
            "deletion requests under GDPR Article 17 and CCPA §1798.105. "
            "All endpoints are stub-authed via X-User-Email until M2."
        ),
    )

    # CORS — cookie-based Killswitch auth is cross-origin (SPA :3000 → API
    # :8000), so we must name explicit origins and allow credentials. A
    # wildcard "*" is not allowed together with credentials, by spec.
    frontend = _settings.ks_frontend_url.rstrip("/")
    if _settings.mode == "dev":
        allow_origins = [frontend, "http://localhost:3000", "http://127.0.0.1:3000"]
    else:
        allow_origins = [frontend]
    allow_origins = list(dict.fromkeys(allow_origins))  # de-dup, keep order

    app.add_middleware(
        CORSMiddleware,
        allow_origins=allow_origins,
        allow_credentials=True,  # send the httpOnly session cookie cross-origin
        allow_methods=["GET", "POST"],
        # X-KS-CSRF: double-submit CSRF token for state-changing Killswitch POSTs.
        allow_headers=["Content-Type", "X-User-Email", "X-KS-CSRF"],
        expose_headers=[],
        max_age=600,
    )

    # Mount the stateless Killswitch OAuth-Janitor layer (own in-RAM session
    # store; never touches the SQLite DB). It reuses the catalog + mailer for
    # erasure requests. Tests inject a mock transport via set_test_transport.
    init_killswitch(_settings, catalog=_catalog, mailer=_mailer)
    app.include_router(killswitch_router)

    # ── routes ────────────────────────────────────────────────
    @app.get("/", tags=["meta"])
    def read_root() -> dict:
        s = _get_settings()
        c = _get_catalog()
        return {
            "service": "Privacy Ghost API",
            "version": __version__,
            "mode": s.mode,
            "dry_run": s.is_dry_run,
            "verification_gate": s.verification_gate,
            "catalog_version": c.version,
            "catalog_entries": len(c.entries),
        }

    @app.get(
        "/catalog",
        tags=["catalog"],
        response_model=list[ServiceEntryOut],
        summary="List services the queue is currently allowed to submit for",
    )
    def list_catalog(
        include_unverified: bool = False,
    ) -> list[ServiceEntryOut]:
        c = _get_catalog()
        s = _get_settings()
        entries: tuple[ServiceEntry, ...]
        if include_unverified:
            entries = c.entries
        elif s.verification_gate == "off":
            entries = c.entries
        elif s.verification_gate == "pilot":
            entries = c.with_status("pilot_passed", "launch_ready")
        else:
            entries = c.with_status("launch_ready")
        return [ServiceEntryOut.model_validate(e) for e in entries]

    @app.post(
        "/requests",
        tags=["requests"],
        response_model=DeletionRequestOut,
        status_code=status.HTTP_201_CREATED,
        summary="Create + assemble + dispatch a deletion request (dry-run by default)",
    )
    def create_request(
        payload: CreateDeletionRequest,
        x_user_email: Annotated[EmailStr, Header(alias="X-User-Email")],
        session: Annotated[Session, Depends(_session)],
    ) -> DeletionRequestOut:
        c = _get_catalog()
        m = _get_mailer()

        entry = c.by_slug(payload.service_slug)
        if entry is None:
            raise HTTPException(404, f"Unknown service slug: {payload.service_slug}")
        if entry.deletion_mechanism == "in_account_only":
            raise HTTPException(
                422,
                f"{entry.slug} is in_account_only — submission is the user's job; "
                f"use the coach flow.",
            )

        user = _get_or_create_user(session, x_user_email)

        submission = assemble(
            entry,
            UserRequestInput(
                full_name=payload.full_name,
                primary_email=str(x_user_email),
                account_identifiers=tuple(payload.account_identifiers),
                pseudonym_id=user.pseudonym_id,
            ),
        )

        try:
            result = m.send(submission, entry)
        except VerificationGateError as exc:
            raise HTTPException(409, str(exc)) from exc
        except MailerError as exc:
            raise HTTPException(502, str(exc)) from exc

        row = DeletionRequest(
            user_id=user.id,
            service_slug=entry.slug,
            correlation_id=submission.correlation_id,
            status="sent" if not result.dry_run else "queued",
            recipient=submission.recipient,
            subject=submission.subject,
            dry_run=result.dry_run,
            artifact_path=str(result.artifact_path) if result.artifact_path else None,
            smtp_response=result.smtp_response,
        )
        session.add(row)
        session.flush()
        if result.artifact_path:
            session.add(
                Evidence(
                    request_id=row.id,
                    kind="outbound_eml",
                    blob_path=str(result.artifact_path),
                    summary=f"Dry-run .eml dumped for {entry.slug}",
                )
            )
        session.flush()
        return _to_dto(row)

    @app.get(
        "/requests/{correlation_id}",
        tags=["requests"],
        response_model=DeletionRequestOut,
    )
    def get_request(
        correlation_id: str,
        session: Annotated[Session, Depends(_session)],
    ) -> DeletionRequestOut:
        row = (
            session.query(DeletionRequest)
            .filter(DeletionRequest.correlation_id == correlation_id)
            .one_or_none()
        )
        if row is None:
            raise HTTPException(404, "Unknown correlation_id")
        return _to_dto(row)

    return app


# ── helpers ───────────────────────────────────────────────────
def _get_or_create_user(session: Session, email: str) -> User:
    user = session.query(User).filter(User.email == email).one_or_none()
    if user is not None:
        return user
    user = User(
        email=str(email),
        pseudonym_id=secrets.token_urlsafe(12),
    )
    session.add(user)
    session.flush()
    return user


def _to_dto(row: DeletionRequest) -> DeletionRequestOut:
    return DeletionRequestOut(
        id=row.id,
        service_slug=row.service_slug,
        correlation_id=row.correlation_id,
        status=row.status,
        dry_run=row.dry_run,
        recipient=row.recipient,
        subject=row.subject,
        artifact_path=row.artifact_path,
        smtp_response=row.smtp_response,
        created_at=row.created_at.isoformat(),
        sent_at=row.sent_at.isoformat() if row.sent_at else None,
        last_status_change_at=row.last_status_change_at.isoformat(),
    )
