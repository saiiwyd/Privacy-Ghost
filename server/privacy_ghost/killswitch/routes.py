"""FastAPI routes for the Killswitch stateless OAuth-Janitor layer (``/api/v1``).

Transparency: These routes implement the login → consent → callback handshake,
expose non-secret session status, scan inbox metadata, revoke tokens, formulate
erasure requests, stream the live audit feed, and provide the application
self-destruct. The browser receives ONLY an opaque session id in an httpOnly
cookie; the OAuth access token never leaves server RAM. Every outbound call and
every internal step is narrated into the session's audit log.

State management mirrors the rest of the app (module-level singletons set by
``init_killswitch`` at app-creation time). The store is per-process and in
memory by design — see ``session.EphemeralSessionStore``.
"""

from __future__ import annotations

import json
import secrets
import time

import httpx
from fastapi import APIRouter, Cookie, Header, HTTPException
from fastapi.responses import JSONResponse, RedirectResponse, Response, StreamingResponse
from pydantic import BaseModel, Field

from ..catalog import Catalog
from ..mailer import Mailer, MailerError
from ..settings import Settings
from .audit import AuditEntry, AuditLog
from .audited_client import AuditedClient
from .breach import BreachLookupError, check_breaches
from .deletion import erase_for_service
from .demo import (
    DEMO_EMAIL,
    DEMO_NAME,
    DEMO_PROVIDER,
    DEMO_SCOPES,
    demo_breaches,
    demo_scan_results,
)
from .oauth import (
    build_authorization_url,
    exchange_code_for_tokens,
    fetch_userinfo,
    revoke_token_at,
)
from .providers import get_provider
from .revoke import RevocationTarget, bulk_revoke
from .scan import scan_inbox
from .session import EphemeralSessionStore, Session

SESSION_COOKIE = "ks_session"
CSRF_COOKIE = "ks_csrf"
CSRF_HEADER = "X-KS-CSRF"

router = APIRouter(prefix="/api/v1", tags=["killswitch"])


# ── module-level singletons (set by init_killswitch) ──────────
_store: EphemeralSessionStore | None = None
_settings_obj: Settings | None = None
_transport: httpx.BaseTransport | None = None
_catalog_obj: Catalog | None = None
_mailer_obj: Mailer | None = None


def init_killswitch(
    settings: Settings,
    *,
    transport: httpx.BaseTransport | None = None,
    catalog: Catalog | None = None,
    mailer: Mailer | None = None,
) -> None:
    """Wire up the Killswitch layer for an app instance (called by create_app)."""
    global _store, _settings_obj, _transport, _catalog_obj, _mailer_obj
    _settings_obj = settings
    _store = EphemeralSessionStore(ttl_seconds=settings.ks_session_ttl_seconds)
    _transport = transport
    _catalog_obj = catalog
    _mailer_obj = mailer


def set_test_transport(transport: httpx.BaseTransport | None) -> None:
    """Inject a faked transport (e.g. httpx.MockTransport) without resetting state.

    Test seam only — production never calls this.
    """
    global _transport
    _transport = transport


def _get_store() -> EphemeralSessionStore:
    assert _store is not None, "Killswitch not initialized"
    return _store


def _settings() -> Settings:
    assert _settings_obj is not None, "Killswitch not initialized"
    return _settings_obj


def _client(audit: AuditLog) -> AuditedClient:
    return AuditedClient(audit, transport=_transport)


def _require_session(ks_session: str | None) -> Session:
    session = _get_store().get(ks_session)
    if session is None:
        raise HTTPException(401, "No active session")
    return session


def _require_csrf(session: Session, token: str | None) -> None:
    if not token or not secrets.compare_digest(token, session.csrf_token):
        raise HTTPException(403, "Missing or invalid CSRF token")


def _provider_credentials(settings: Settings, provider_name: str) -> tuple[str, str]:
    if provider_name == "google":
        return settings.ks_google_client_id, settings.ks_google_client_secret
    return "", ""


def _set_session_cookies(response: Response, session: Session, settings: Settings) -> None:
    max_age = settings.ks_session_ttl_seconds
    response.set_cookie(
        SESSION_COOKIE, session.session_id,
        max_age=max_age, httponly=True, secure=settings.cookie_secure,
        samesite="lax", path="/api/v1",
    )
    response.set_cookie(
        CSRF_COOKIE, session.csrf_token,
        max_age=max_age, httponly=False, secure=settings.cookie_secure,
        samesite="lax", path="/api/v1",
    )


def _clear_session_cookies(response: Response, settings: Settings) -> None:
    response.delete_cookie(SESSION_COOKIE, path="/api/v1")
    response.delete_cookie(CSRF_COOKIE, path="/api/v1")


def _humanize(entry: AuditEntry) -> dict:
    """Audit entry as a dict plus a ready-to-print ``text`` line for the terminal."""
    return {**entry.as_dict(), "text": entry.human()}


# ── auth handshake ────────────────────────────────────────────
@router.get("/auth/login", summary="Begin OAuth login: redirect to provider consent")
def auth_login(provider: str = "google") -> RedirectResponse:
    settings = _settings()
    store = _get_store()
    name = provider.lower()

    if name not in settings.allowed_providers:
        raise HTTPException(400, f"Provider not allowed: {provider}")
    prov = get_provider(name)
    if prov is None or not prov.implemented:
        raise HTTPException(400, f"Provider not supported yet: {provider}")

    client_id, _ = _provider_credentials(settings, name)
    if not client_id:
        raise HTTPException(
            503,
            f"{name} OAuth is not configured. Set PG_KS_{name.upper()}_CLIENT_ID "
            f"(and _CLIENT_SECRET) in the environment.",
        )

    auth = build_authorization_url(prov, client_id=client_id, redirect_uri=settings.ks_redirect_uri)
    store.stash_pending(
        state=auth.state, provider=name,
        code_verifier=auth.code_verifier, redirect_uri=settings.ks_redirect_uri,
    )
    return RedirectResponse(auth.url, status_code=302)


@router.get("/config", summary="Public client config — no session required")
def get_config() -> dict:
    """Lets the SPA know which providers are wired and whether demo is available."""
    s = _settings()
    providers = [
        name for name in s.allowed_providers
        if (prov := get_provider(name)) is not None and prov.implemented
    ]
    return {"demo_enabled": s.demo_enabled, "providers": providers}


@router.get("/auth/demo", summary="Dev-only demo login (simulated identity, no real Google account)")
def auth_demo() -> Response:
    settings = _settings()
    store = _get_store()
    if not settings.demo_enabled:
        raise HTTPException(404, "Not found")  # hidden unless explicitly enabled in dev

    audit = AuditLog()
    audit.note("Demo session created — simulated identity, no real Google account", purpose="auth.demo")
    session = store.create(
        provider=DEMO_PROVIDER,
        access_token="demo-" + secrets.token_urlsafe(8),
        scopes=DEMO_SCOPES,
        token_endpoint="",
        revocation_endpoint="",
        email=DEMO_EMAIL,
        name=DEMO_NAME,
        audit=audit,
    )
    target = settings.ks_frontend_url.rstrip("/") + "/killswitch?connected=1&demo=1"
    response = RedirectResponse(target, status_code=302)
    _set_session_cookies(response, session, settings)
    return response


@router.get("/auth/callback", summary="OAuth redirect target: exchange code → in-RAM session")
def auth_callback(state: str = "", code: str = "", error: str = "") -> Response:
    settings = _settings()
    store = _get_store()

    if error:
        raise HTTPException(400, f"OAuth provider returned an error: {error}")
    pending = store.pop_pending(state)  # one-time; doubles as CSRF state check
    if pending is None:
        raise HTTPException(400, "Invalid or expired OAuth state")
    if not code:
        raise HTTPException(400, "Missing authorization code")

    prov = get_provider(pending.provider)
    assert prov is not None  # validated at login time
    client_id, client_secret = _provider_credentials(settings, pending.provider)

    audit = AuditLog()
    email, name = "", ""
    with _client(audit) as client:
        audit.note("Exchanging authorization code for access token", purpose="oauth.token_exchange")
        try:
            tokens = exchange_code_for_tokens(
                prov, code=code, code_verifier=pending.code_verifier,
                client_id=client_id, client_secret=client_secret,
                redirect_uri=pending.redirect_uri, client=client,
            )
        except httpx.HTTPError as exc:
            raise HTTPException(502, f"Token exchange failed: {type(exc).__name__}") from exc
        except (KeyError, ValueError) as exc:
            raise HTTPException(502, f"Malformed token response: {type(exc).__name__}") from exc

        # Bind the session to the verified identity (email scope) so later
        # actions act for the user who actually logged in. Best-effort.
        try:
            info = fetch_userinfo(prov, token=tokens.access_token, client=client)
            email, name = info.get("email", ""), info.get("name", "")
        except httpx.HTTPError:
            pass

    session = store.create(
        provider=pending.provider, access_token=tokens.access_token,
        scopes=tokens.scopes or prov.default_scopes,
        token_endpoint=prov.token_endpoint, revocation_endpoint=prov.revocation_endpoint,
        email=email, name=name, audit=audit,
    )

    # Redirect back to the SPA dashboard with the session cookie set. The
    # browser keeps only an httpOnly session id — never the access token.
    target = settings.ks_frontend_url.rstrip("/") + "/killswitch?connected=1"
    response = RedirectResponse(target, status_code=302)
    _set_session_cookies(response, session, settings)
    return response


# ── session status ────────────────────────────────────────────
@router.get("/session", summary="Current session status (never returns the token)")
def get_session(ks_session: str | None = Cookie(default=None)) -> dict:
    session = _require_session(ks_session)
    # Surface the CSRF token here (not the access token) so the SPA can echo it
    # in the X-KS-CSRF header. Safe: CORS only lets our own origin read this
    # response, and it requires a valid session cookie.
    return {**session.public_view(), "csrf_token": session.csrf_token}


# ── application self-destruct ─────────────────────────────────
@router.post("/auth/self-destruct", summary="Revoke our own token (RFC 7009) and flush the session")
def self_destruct(
    ks_session: str | None = Cookie(default=None),
    x_ks_csrf: str | None = Header(default=None, alias=CSRF_HEADER),
) -> Response:
    settings = _settings()
    store = _get_store()
    session = _require_session(ks_session)
    _require_csrf(session, x_ks_csrf)

    if session.provider == DEMO_PROVIDER:
        session.audit.note("Self-destruct: flushing demo session", purpose="auth.self_destruct")
        store.flush(session.session_id)
        response = JSONResponse({"status": "destroyed", "token_revoked": True, "detail": "demo session"})
        _clear_session_cookies(response, settings)
        return response

    revoked, detail = False, None
    if session.revocation_endpoint:
        session.audit.note("Self-destruct: revoking Killswitch's own access token", purpose="auth.self_destruct")
        try:
            with _client(session.audit) as client:
                revoked = revoke_token_at(session.revocation_endpoint, token=session.access_token, client=client)
        except (httpx.HTTPError, ValueError) as exc:
            detail = type(exc).__name__
    else:
        detail = "provider has no revocation endpoint"

    # Flush regardless of revoke outcome — always drop our copy of the token.
    store.flush(session.session_id)
    response = JSONResponse({"status": "destroyed", "token_revoked": revoked, "detail": detail})
    _clear_session_cookies(response, settings)
    return response


# ── footprint scan ────────────────────────────────────────────
@router.post("/scan/mail", summary="Scan inbox header metadata → identified apps")
def scan_mail(
    ks_session: str | None = Cookie(default=None),
    x_ks_csrf: str | None = Header(default=None, alias=CSRF_HEADER),
) -> dict:
    session = _require_session(ks_session)
    _require_csrf(session, x_ks_csrf)

    session.audit.note("Scanning inbox metadata (headers only)", purpose="scan.mail")
    if session.provider == DEMO_PROVIDER:
        session.audit.note("  (demo) reading fixture inbox — no real Gmail call", purpose="scan.mail")
        session.scan_results = demo_scan_results()
        session.audit.note(f"Scan complete: {len(session.scan_results)} apps identified", purpose="scan.mail")
        return {"identified_apps": session.scan_results, "count": len(session.scan_results)}

    with _client(session.audit) as client:
        try:
            apps = scan_inbox(client, session.access_token)
        except httpx.HTTPError as exc:
            session.audit.note(f"Inbox scan failed: {type(exc).__name__}", purpose="scan.mail")
            raise HTTPException(502, f"Gmail scan failed: {type(exc).__name__}") from exc

    session.scan_results = [a.as_dict() for a in apps]  # RAM only
    session.audit.note(f"Scan complete: {len(apps)} apps identified", purpose="scan.mail")
    return {"identified_apps": session.scan_results, "count": len(apps)}


# ── token revocation ──────────────────────────────────────────
class RevokeItem(BaseModel):
    label: str = Field(min_length=1, max_length=120)
    token: str = Field(min_length=1)
    revocation_endpoint: str = Field(min_length=1)


class RevokeRequest(BaseModel):
    targets: list[RevokeItem] = Field(default_factory=list, max_length=50)
    include_self: bool = False  # also revoke this session's own token


@router.post("/janitor/revoke", summary="Bulk RFC 7009 token revocation")
def janitor_revoke(
    payload: RevokeRequest,
    ks_session: str | None = Cookie(default=None),
    x_ks_csrf: str | None = Header(default=None, alias=CSRF_HEADER),
) -> dict:
    session = _require_session(ks_session)
    _require_csrf(session, x_ks_csrf)

    if session.provider == DEMO_PROVIDER:
        labels = [i.label for i in payload.targets]
        if payload.include_self:
            labels.append("killswitch-self")
        results = []
        for label in labels:
            session.audit.note(f"Revoking target OAuth token: {label}", purpose="janitor.revoke")
            results.append({"label": label, "revoked": True, "detail": None})
        return {"results": results, "revoked": len(results), "total": len(results)}

    targets = [RevocationTarget(i.label, i.token, i.revocation_endpoint) for i in payload.targets]
    if payload.include_self and session.revocation_endpoint:
        targets.append(RevocationTarget("killswitch-self", session.access_token, session.revocation_endpoint))

    with _client(session.audit) as client:
        results = bulk_revoke(client, targets, audit=session.audit)

    return {
        "results": [r.as_dict() for r in results],
        "revoked": sum(1 for r in results if r.revoked),
        "total": len(results),
    }


# ── data-erasure request ──────────────────────────────────────
class EraseRequest(BaseModel):
    service_slug: str = Field(min_length=1, max_length=64)
    account_identifiers: list[str] = Field(default_factory=list, max_length=10)


@router.post("/janitor/erase", summary="Formulate (and, when live, send) a GDPR/CCPA erasure request")
def janitor_erase(
    payload: EraseRequest,
    ks_session: str | None = Cookie(default=None),
    x_ks_csrf: str | None = Header(default=None, alias=CSRF_HEADER),
) -> dict:
    session = _require_session(ks_session)
    _require_csrf(session, x_ks_csrf)

    if _catalog_obj is None or _mailer_obj is None:
        raise HTTPException(503, "deletion engine is not wired")
    if not session.email:
        raise HTTPException(
            409,
            "session has no verified email (the 'email' scope is required) — "
            "refusing to send an erasure request not bound to your identity.",
        )

    session.audit.note(f"Formulating data-erasure request for {payload.service_slug}", purpose="janitor.erase")
    try:
        out = erase_for_service(
            catalog=_catalog_obj, mailer=_mailer_obj, settings=_settings(),
            service_slug=payload.service_slug,
            full_name=session.name or session.email,
            primary_email=session.email,
            identifiers=tuple(payload.account_identifiers),
        )
    except ValueError as exc:
        raise HTTPException(422, str(exc)) from exc
    except MailerError as exc:
        raise HTTPException(502, str(exc)) from exc

    session.audit.note(f"Erasure request {out['mode']} → {out['recipient']}", purpose="janitor.erase")
    return out


# ── breach audit ──────────────────────────────────────────────
@router.post("/breach", summary="Check the verified email against Have I Been Pwned")
def breach_check(
    ks_session: str | None = Cookie(default=None),
    x_ks_csrf: str | None = Header(default=None, alias=CSRF_HEADER),
) -> dict:
    session = _require_session(ks_session)
    _require_csrf(session, x_ks_csrf)
    settings = _settings()

    if session.provider == DEMO_PROVIDER:
        session.audit.note(f"Checking {session.email} against Have I Been Pwned", purpose="breach.hibp")
        breaches = demo_breaches()
        session.audit.note(f"Breach check complete: {len(breaches)} breach(es)", purpose="breach.hibp")
        return {"email": session.email, "breaches": breaches, "count": len(breaches)}

    if not settings.ks_hibp_api_key:
        raise HTTPException(503, "HIBP is not configured (set PG_KS_HIBP_API_KEY)")
    if not session.email:
        raise HTTPException(409, "session has no verified email to check")

    session.audit.note(f"Checking {session.email} against Have I Been Pwned", purpose="breach.hibp")
    with _client(session.audit) as client:
        try:
            breaches = check_breaches(client, session.email, api_key=settings.ks_hibp_api_key)
        except BreachLookupError as exc:
            raise HTTPException(502, str(exc)) from exc
        except httpx.HTTPError as exc:
            raise HTTPException(502, f"HIBP lookup failed: {type(exc).__name__}") from exc

    session.audit.note(f"Breach check complete: {len(breaches)} breach(es)", purpose="breach.hibp")
    return {"email": session.email, "breaches": [b.as_dict() for b in breaches], "count": len(breaches)}


# ── transparency feed ─────────────────────────────────────────
@router.get("/audit", summary="Audit log of every step + outbound call this session made")
def get_audit(ks_session: str | None = Cookie(default=None), after: int = -1) -> dict:
    session = _require_session(ks_session)
    entries = session.audit.entries_since(after)
    return {"entries": [_humanize(e) for e in entries], "count": len(entries)}


@router.get("/audit/stream", summary="Server-Sent Events stream of the live audit log")
def stream_audit(ks_session: str | None = Cookie(default=None)) -> StreamingResponse:
    store = _get_store()
    if store.get(ks_session) is None:
        raise HTTPException(401, "No active session")
    session_id = ks_session

    def event_stream():
        cursor = -1
        for _ in range(600):  # bounded so a dropped client can't pin a thread
            current = store.get(session_id)
            if current is None:
                yield "event: closed\ndata: {}\n\n"
                return
            for entry in current.audit.entries_since(cursor):
                cursor = entry.seq
                yield f"data: {json.dumps(_humanize(entry))}\n\n"
            time.sleep(1.0)

    return StreamingResponse(event_stream(), media_type="text/event-stream")
