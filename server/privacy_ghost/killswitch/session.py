"""In-memory, zero-persistence session store for the Killswitch layer.

Transparency: This module holds a user's live OAuth access token, a per-session
audit log, and any in-progress scan results in server RAM ONLY, keyed by an
opaque random session id. Nothing here is ever written to disk or the database.
Sessions self-expire after a TTL and are destroyed ("flushed") after execution
or when the user triggers self-destruct. Once flushed, the token and all
derived data are dropped and become unrecoverable to the backend.

This is the concrete realization of the "who watches the watcher" guarantee:
the backend cannot retain, replay, or hand over a token it no longer holds.

NOTE on memory hygiene: dropping the only reference to a token lets CPython
reclaim it, but CPython does not guarantee secure zeroing of the underlying
string buffer. This matches the threat model (we defend against persistence and
exfiltration of stored secrets, not against a live-RAM forensic attacker).
"""

from __future__ import annotations

import secrets
import threading
from dataclasses import dataclass, field
from datetime import datetime, timedelta, timezone

from .audit import AuditLog


def _now() -> datetime:
    return datetime.now(timezone.utc)


@dataclass
class Session:
    """One authenticated user session. Lives in RAM only."""

    session_id: str
    provider: str
    access_token: str
    scopes: tuple[str, ...]
    token_endpoint: str
    revocation_endpoint: str
    csrf_token: str
    created_at: datetime
    expires_at: datetime
    # The OAuth-verified identity (from userinfo). Binds later actions
    # (e.g. erasure requests) to the user who actually logged in.
    email: str = ""
    name: str = ""
    audit: AuditLog = field(default_factory=AuditLog)
    # Transient digital-footprint map from a scan; RAM only, never persisted.
    scan_results: list[dict] = field(default_factory=list)

    def is_expired(self, *, at: datetime | None = None) -> bool:
        return (at or _now()) >= self.expires_at

    def public_view(self) -> dict:
        """Safe projection for API responses.

        NEVER includes ``access_token`` or ``csrf_token`` — only non-secret
        session metadata the client is allowed to see.
        """
        return {
            "provider": self.provider,
            "email": self.email,
            "scopes": list(self.scopes),
            "created_at": self.created_at.isoformat(),
            "expires_at": self.expires_at.isoformat(),
            "scan_count": len(self.scan_results),
        }


@dataclass
class PendingAuth:
    """A login in flight: the CSRF ``state`` + PKCE verifier between the
    redirect to the provider and the callback. Holds no token."""

    state: str
    provider: str
    code_verifier: str
    redirect_uri: str
    expires_at: datetime


class EphemeralSessionStore:
    """Thread-safe, in-memory store for sessions and in-flight logins.

    No method ever serializes state to disk. Expired entries are evicted
    lazily on access and can be swept proactively via ``sweep_expired``.
    """

    def __init__(self, ttl_seconds: int = 900, *, pending_ttl_seconds: int = 300) -> None:
        self._ttl = ttl_seconds
        self._pending_ttl = pending_ttl_seconds
        self._sessions: dict[str, Session] = {}
        self._pending: dict[str, PendingAuth] = {}
        self._lock = threading.Lock()

    # ── authenticated sessions ────────────────────────────────
    def create(
        self,
        *,
        provider: str,
        access_token: str,
        scopes: tuple[str, ...],
        token_endpoint: str,
        revocation_endpoint: str,
        email: str = "",
        name: str = "",
        audit: AuditLog | None = None,
        ttl_seconds: int | None = None,
    ) -> Session:
        ttl = self._ttl if ttl_seconds is None else ttl_seconds
        now = _now()
        session = Session(
            session_id=secrets.token_urlsafe(32),
            provider=provider,
            access_token=access_token,
            scopes=tuple(scopes),
            token_endpoint=token_endpoint,
            revocation_endpoint=revocation_endpoint,
            csrf_token=secrets.token_urlsafe(24),
            created_at=now,
            expires_at=now + timedelta(seconds=ttl),
            email=email,
            name=name,
            audit=audit or AuditLog(),
        )
        with self._lock:
            self._sessions[session.session_id] = session
        return session

    def get(self, session_id: str | None) -> Session | None:
        if not session_id:
            return None
        with self._lock:
            session = self._sessions.get(session_id)
            if session is None:
                return None
            if session.is_expired():
                del self._sessions[session_id]  # lazy eviction
                return None
            return session

    def touch(self, session_id: str, *, ttl_seconds: int | None = None) -> None:
        """Slide a session's expiry forward (used on activity)."""
        ttl = self._ttl if ttl_seconds is None else ttl_seconds
        with self._lock:
            session = self._sessions.get(session_id)
            if session is not None:
                session.expires_at = _now() + timedelta(seconds=ttl)

    def flush(self, session_id: str) -> bool:
        """Destroy one session. Returns True if a session was removed."""
        with self._lock:
            return self._sessions.pop(session_id, None) is not None

    def flush_all(self) -> int:
        """Destroy every session (e.g. on shutdown). Returns the count removed."""
        with self._lock:
            count = len(self._sessions)
            self._sessions.clear()
            return count

    def sweep_expired(self) -> int:
        """Proactively evict expired sessions + pending logins. Returns count removed."""
        now = _now()
        with self._lock:
            dead_sessions = [k for k, v in self._sessions.items() if v.is_expired(at=now)]
            for k in dead_sessions:
                del self._sessions[k]
            dead_pending = [k for k, v in self._pending.items() if now >= v.expires_at]
            for k in dead_pending:
                del self._pending[k]
            return len(dead_sessions) + len(dead_pending)

    def __len__(self) -> int:
        with self._lock:
            return len(self._sessions)

    # ── in-flight logins (PKCE state) ─────────────────────────
    def stash_pending(
        self,
        *,
        state: str,
        provider: str,
        code_verifier: str,
        redirect_uri: str,
    ) -> None:
        entry = PendingAuth(
            state=state,
            provider=provider,
            code_verifier=code_verifier,
            redirect_uri=redirect_uri,
            expires_at=_now() + timedelta(seconds=self._pending_ttl),
        )
        with self._lock:
            self._pending[state] = entry

    def pop_pending(self, state: str | None) -> PendingAuth | None:
        """One-time retrieval of an in-flight login by its ``state``.

        Removes the entry (single use) and returns None if it is missing or
        expired — which doubles as CSRF ``state`` validation in the callback.
        """
        if not state:
            return None
        with self._lock:
            entry = self._pending.pop(state, None)
        if entry is None or _now() >= entry.expires_at:
            return None
        return entry
