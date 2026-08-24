"""HTTP client that records every outbound call into an AuditLog.

Transparency: All network calls the Killswitch backend makes on a user's
behalf go through this wrapper, so each one shows up in the user's audit feed.
The wrapper forwards whatever the upstream API needs (Authorization headers,
form bodies) to the destination server, but it hands the AuditLog only safe
metadata — method, host, path, status, purpose, and timing. Tokens, bodies,
and query strings are never passed to the log (see ``audit.AuditLog``).
"""

from __future__ import annotations

import time
from types import TracebackType
from typing import Any

import httpx

from .audit import AuditLog


class AuditedClient:
    """A thin, auditing wrapper over ``httpx.Client``.

    Pass an explicit ``transport`` (e.g. ``httpx.MockTransport``) to make the
    client testable without real network access.
    """

    def __init__(
        self,
        audit: AuditLog,
        *,
        transport: httpx.BaseTransport | None = None,
        timeout: float = 30.0,
    ) -> None:
        self._audit = audit
        self._client = httpx.Client(transport=transport, timeout=timeout)

    def request(self, method: str, url: str, *, purpose: str, **kwargs: Any) -> httpx.Response:
        start = time.monotonic()
        status: int | None = None
        error: str | None = None
        try:
            response = self._client.request(method, url, **kwargs)
            status = response.status_code
            return response
        except httpx.HTTPError as exc:
            error = type(exc).__name__
            raise
        finally:
            self._audit.record(
                method=method,
                url=url,
                status=status,
                purpose=purpose,
                duration_ms=int((time.monotonic() - start) * 1000),
                error=error,
            )

    def get(self, url: str, *, purpose: str, **kwargs: Any) -> httpx.Response:
        return self.request("GET", url, purpose=purpose, **kwargs)

    def post(self, url: str, *, purpose: str, **kwargs: Any) -> httpx.Response:
        return self.request("POST", url, purpose=purpose, **kwargs)

    def close(self) -> None:
        self._client.close()

    def __enter__(self) -> "AuditedClient":
        return self

    def __exit__(
        self,
        exc_type: type[BaseException] | None,
        exc: BaseException | None,
        tb: TracebackType | None,
    ) -> None:
        self.close()
