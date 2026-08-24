"""Unit tests for the in-memory session store — TTL, flush, no token leakage."""

from __future__ import annotations

from privacy_ghost.killswitch.session import EphemeralSessionStore


def _create(store: EphemeralSessionStore, *, token: str = "tok", ttl: int | None = None):
    return store.create(
        provider="google",
        access_token=token,
        scopes=("openid", "email"),
        token_endpoint="https://oauth2.googleapis.com/token",
        revocation_endpoint="https://oauth2.googleapis.com/revoke",
        ttl_seconds=ttl,
    )


def test_create_get_flush_round_trip() -> None:
    store = EphemeralSessionStore(ttl_seconds=900)
    session = _create(store)
    assert len(store) == 1
    assert store.get(session.session_id) is session
    assert store.flush(session.session_id) is True
    assert store.get(session.session_id) is None
    assert len(store) == 0
    # flushing an unknown id is a no-op
    assert store.flush("nope") is False


def test_expired_session_is_lazily_evicted() -> None:
    store = EphemeralSessionStore(ttl_seconds=0)  # expires immediately
    session = _create(store)
    assert store.get(session.session_id) is None
    assert len(store) == 0


def test_sweep_expired_removes_dead_sessions_and_pending() -> None:
    store = EphemeralSessionStore(ttl_seconds=0, pending_ttl_seconds=0)
    _create(store)
    store.stash_pending(state="s", provider="google", code_verifier="v", redirect_uri="u")
    removed = store.sweep_expired()
    assert removed == 2
    assert len(store) == 0


def test_flush_all() -> None:
    store = EphemeralSessionStore(ttl_seconds=900)
    _create(store, token="a")
    _create(store, token="b")
    assert store.flush_all() == 2
    assert len(store) == 0


def test_public_view_never_exposes_secrets() -> None:
    store = EphemeralSessionStore(ttl_seconds=900)
    session = _create(store, token="SUPER-SECRET-TOKEN")
    view = session.public_view()
    blob = str(view)
    assert "SUPER-SECRET-TOKEN" not in blob
    assert "access_token" not in view
    assert "csrf_token" not in view
    assert view["provider"] == "google"
    assert view["scopes"] == ["openid", "email"]


def test_touch_extends_expiry() -> None:
    store = EphemeralSessionStore(ttl_seconds=900)
    session = _create(store)
    original = session.expires_at
    store.touch(session.session_id, ttl_seconds=3600)
    assert store.get(session.session_id).expires_at > original


def test_pending_state_is_single_use() -> None:
    store = EphemeralSessionStore(ttl_seconds=900)
    store.stash_pending(state="abc", provider="google", code_verifier="ver", redirect_uri="https://app/cb")
    pending = store.pop_pending("abc")
    assert pending is not None
    assert pending.code_verifier == "ver"
    assert pending.provider == "google"
    # consumed → second pop returns None (single use, doubles as CSRF check)
    assert store.pop_pending("abc") is None
    assert store.pop_pending("unknown-state") is None
    assert store.pop_pending(None) is None
