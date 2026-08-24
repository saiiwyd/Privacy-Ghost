"""Bulk RFC 7009 OAuth token revocation.

Transparency: This revokes OAuth tokens via each target's RFC 7009 revocation
endpoint. It can only revoke tokens Killswitch is given or already holds (its
own session token, or tokens the client explicitly passes). It CANNOT silently
sever a third-party app's access from the user's Google account — that is a
Google security-settings action the user performs themselves; we surface it as
guidance rather than pretending to do it.
"""

from __future__ import annotations

from dataclasses import asdict, dataclass

import httpx

from .audited_client import AuditedClient
from .oauth import revoke_token_at


@dataclass(frozen=True)
class RevocationTarget:
    label: str                 # human label, e.g. "killswitch-self" or "figma"
    token: str
    revocation_endpoint: str


@dataclass(frozen=True)
class RevocationResult:
    label: str
    revoked: bool
    detail: str | None = None

    def as_dict(self) -> dict:
        return asdict(self)


def bulk_revoke(
    client: AuditedClient,
    targets: list[RevocationTarget],
    *,
    audit=None,
) -> list[RevocationResult]:
    """Revoke each target, capturing per-target failures (never aborts the batch)."""
    results: list[RevocationResult] = []
    for target in targets:
        if audit is not None:
            audit.note(f"Revoking target OAuth token: {target.label}", purpose="janitor.revoke")
        try:
            ok = revoke_token_at(target.revocation_endpoint, token=target.token, client=client)
            results.append(RevocationResult(target.label, ok))
        except (httpx.HTTPError, ValueError) as exc:
            results.append(RevocationResult(target.label, False, type(exc).__name__))
    return results
