"""SQLAlchemy ORM. SQLite-friendly; same schema works on Postgres later.

Important: we deliberately do NOT store the user's submitted personal data
(name, identifiers, body of the outbound mail) in plaintext columns. M2's
encrypted vault will hold those. For v0.1 the schema records only operational
state — what was sent, when, to whom, the correlation ID, and whether it
came back.

Once the vault exists, ``user_input_blob`` will hold opaque ciphertext that
only the user's client can decrypt.
"""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Optional

from sqlalchemy import (
    DateTime,
    Enum,
    ForeignKey,
    LargeBinary,
    String,
    Text,
    UniqueConstraint,
    func,
)
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship


class Base(DeclarativeBase):
    pass


def _now() -> datetime:
    return datetime.now(timezone.utc)


class User(Base):
    """Minimal stub. Replaced by real (passkey-backed) auth in M2."""
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(primary_key=True)
    email: Mapped[str] = mapped_column(String(254), unique=True, index=True)
    pseudonym_id: Mapped[str] = mapped_column(String(32), unique=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_now)

    requests: Mapped[list["DeletionRequest"]] = relationship(back_populates="user")


class DeletionRequest(Base):
    """One row per (user, service) submission attempt.

    State machine:
        queued → sent → acknowledged → confirmed
                              ↘ failed
                              ↘ awaiting_user (web_form / in_account_only)
    """
    __tablename__ = "deletion_requests"
    __table_args__ = (
        UniqueConstraint("user_id", "service_slug", "correlation_id",
                         name="uq_request_correlation"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), index=True)
    service_slug: Mapped[str] = mapped_column(String(64), index=True)
    correlation_id: Mapped[str] = mapped_column(String(32), unique=True, index=True)

    status: Mapped[str] = mapped_column(
        Enum(
            "queued", "sent", "acknowledged", "confirmed",
            "failed", "awaiting_user",
            name="request_status",
        ),
        default="queued",
        index=True,
    )

    # See header note — this is reserved for client-side ciphertext in M2.
    user_input_blob: Mapped[Optional[bytes]] = mapped_column(LargeBinary, nullable=True)

    # Operational metadata — safe to store in plaintext.
    recipient: Mapped[str] = mapped_column(String(512))
    subject: Mapped[str] = mapped_column(String(512))
    dry_run: Mapped[bool] = mapped_column(default=True)
    artifact_path: Mapped[Optional[str]] = mapped_column(String(1024), nullable=True)
    smtp_response: Mapped[Optional[str]] = mapped_column(String(512), nullable=True)

    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_now)
    sent_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    last_status_change_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=_now, onupdate=func.now()
    )

    user: Mapped["User"] = relationship(back_populates="requests")
    evidence: Mapped[list["Evidence"]] = relationship(back_populates="request")


class Evidence(Base):
    """Anything we received back about a request — confirmations, bounces, etc."""
    __tablename__ = "evidence"

    id: Mapped[int] = mapped_column(primary_key=True)
    request_id: Mapped[int] = mapped_column(ForeignKey("deletion_requests.id"), index=True)
    kind: Mapped[str] = mapped_column(
        Enum(
            "outbound_eml",
            "inbound_email",
            "screenshot",
            "operator_note",
            "auto_recheck",
            name="evidence_kind",
        ),
    )
    blob_path: Mapped[Optional[str]] = mapped_column(String(1024), nullable=True)
    summary: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_now)

    request: Mapped["DeletionRequest"] = relationship(back_populates="evidence")
