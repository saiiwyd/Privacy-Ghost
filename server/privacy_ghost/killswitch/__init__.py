"""Killswitch — the stateless OAuth-Janitor layer.

Transparency: This subpackage maps a user's digital footprint and acts as a
privacy panic button (revoke app access, automate erasure requests). It is
built on a zero-knowledge / stateless contract:

  * User OAuth access tokens and scan results live ONLY in server RAM
    (see ``session.EphemeralSessionStore``) and are never written to disk or
    the database.
  * Every outbound call the backend makes is recorded in a per-session,
    redacted ``audit.AuditLog`` the client can stream in real time.
  * A ``self-destruct`` route revokes Killswitch's own token (RFC 7009) and
    flushes the session, so the backend can no longer act for the user.

This foundation implements authentication + token management only. Inbox
scanning, bulk revocation, deletion-email wiring, and breach lookups are
separate, later modules (scan.py, revoke.py, deletion.py, breach.py).
"""

from __future__ import annotations

__all__ = ["routes", "session", "oauth", "providers", "audit", "audited_client"]
