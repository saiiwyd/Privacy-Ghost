"""Per-session transparency audit log.

Transparency: This module records a structured entry for two kinds of events:

  * ``note(...)`` — a human-readable internal step ("Scanning inbox metadata",
    "Revoking target OAuth token", "Formulating data-erasure request"), so the
    frontend can render a live terminal of what the backend is doing.
  * ``record(...)`` — one entry per outbound HTTP request (OAuth token
    exchange, Gmail metadata read, RFC 7009 revoke), with the query string
    stripped.

By construction it can only ever hold safe metadata: a human message, an HTTP
method, host, path (query removed), status, a purpose label, and timing. The
API accepts no headers, bodies, query strings, or tokens, so it is structurally
impossible to log a secret. The log lives in RAM inside the owning session and
is destroyed when the session is flushed; nothing is written to disk.
"""

from __future__ import annotations

import threading
from collections import deque
from dataclasses import asdict, dataclass
from datetime import datetime, timezone
from urllib.parse import urlsplit


@dataclass(frozen=True)
class AuditEntry:
    """One recorded event. Carries no secret material."""

    seq: int                    # monotonic per-log sequence number (stream resume)
    ts: str                     # ISO-8601 UTC timestamp
    purpose: str                # e.g. "oauth.token_exchange", "scan.mail"
    message: str | None = None  # human-readable narration, if any
    method: str | None = None   # HTTP verb, for outbound-call entries
    host: str | None = None
    path: str | None = None     # path only — query string discarded
    status: int | None = None   # HTTP status, or None
    duration_ms: int | None = None
    error: str | None = None    # exception class name, if the call failed

    def as_dict(self) -> dict:
        return asdict(self)

    def human(self) -> str:
        """A one-line human-readable rendering for the live terminal."""
        if self.message:
            return self.message
        target = f"{self.host or ''}{self.path or ''}".strip()
        verb = self.method or "CALL"
        tail = f" → {self.status}" if self.status is not None else ""
        return f"{verb} {target}{tail}".strip()


def _host_and_path(url: str) -> tuple[str, str]:
    """Split a URL into (host, path), deliberately dropping the query string.

    Query strings can carry authorization codes and tokens (e.g. on revoke or
    callback URLs), so we never keep them in the transparency feed.
    """
    parts = urlsplit(url)
    return parts.netloc, (parts.path or "/")


class AuditLog:
    """Append-only, bounded, thread-safe record of events."""

    def __init__(self, maxlen: int = 500) -> None:
        self._entries: deque[AuditEntry] = deque(maxlen=maxlen)
        self._seq = 0
        self._lock = threading.Lock()

    def _append(self, **fields) -> AuditEntry:
        with self._lock:
            entry = AuditEntry(
                seq=self._seq,
                ts=datetime.now(timezone.utc).isoformat(),
                **fields,
            )
            self._seq += 1
            self._entries.append(entry)
        return entry

    def note(self, message: str, *, purpose: str) -> AuditEntry:
        """Record a human-readable internal step (no HTTP call)."""
        return self._append(purpose=purpose, message=message)

    def record(
        self,
        *,
        method: str,
        url: str,
        status: int | None,
        purpose: str,
        message: str | None = None,
        duration_ms: int | None = None,
        error: str | None = None,
    ) -> AuditEntry:
        host, path = _host_and_path(url)
        return self._append(
            purpose=purpose,
            message=message,
            method=method.upper(),
            host=host,
            path=path,
            status=status,
            duration_ms=duration_ms,
            error=error,
        )

    def entries(self) -> tuple[AuditEntry, ...]:
        """Snapshot of all retained entries, oldest first."""
        with self._lock:
            return tuple(self._entries)

    def entries_since(self, after_seq: int) -> tuple[AuditEntry, ...]:
        """Entries with ``seq`` strictly greater than ``after_seq`` (for SSE resume)."""
        with self._lock:
            return tuple(e for e in self._entries if e.seq > after_seq)

    def __len__(self) -> int:
        with self._lock:
            return len(self._entries)
