"""Runtime configuration. Pure env-driven; no side effects on import."""

from __future__ import annotations

from pathlib import Path
from typing import Literal

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


Mode = Literal["dev", "prod"]
VerificationGate = Literal["strict", "pilot", "off"]


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_prefix="PG_",
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    mode: Mode = "dev"

    database_url: str = "sqlite:///./privacy_ghost.db"

    catalog_path: Path = Path("../shared/catalog/catalog.yaml")
    catalog_schema_path: Path = Path("../shared/catalog/schema.json")

    smtp_host: str = ""
    smtp_port: int = 587
    smtp_username: str = ""
    smtp_password: str = ""
    mail_from: str = "requests@privacy-ghost.local"

    dryrun_dir: Path = Path("./dryrun_outbox")

    verification_gate: VerificationGate = "strict"

    # ── Killswitch (stateless OAuth Janitor) ──────────────────
    # The app's OWN OAuth client credentials. These are the application's
    # credentials, not user data — safe to hold server-side. User access
    # tokens are NEVER stored here or anywhere on disk; see killswitch.session.
    ks_google_client_id: str = ""
    ks_google_client_secret: str = ""
    # Public base URL the provider redirects back to; the callback path
    # (/killswitch/auth/callback) is appended to form the full redirect_uri.
    ks_oauth_redirect_base: str = "http://localhost:8000"
    # How long an in-memory session lives before it is swept (seconds).
    ks_session_ttl_seconds: int = 900
    # Comma-separated provider allowlist. Parsed via `allowed_providers`.
    ks_allowed_providers: str = "google"
    # Have I Been Pwned API key — backend-only secret, never sent to the
    # frontend. Sent only from the server to HIBP. Blank = breach route 503s.
    ks_hibp_api_key: str = ""
    # The SPA origin the OAuth callback redirects back to, and the only browser
    # origin CORS trusts with credentials (cookies) in dev.
    ks_frontend_url: str = "http://localhost:3000"
    # Dev-only demo mode: a simulated login + fixtures so the full flow runs
    # without real Google/HIBP credentials. Gated behind `demo_enabled` so it
    # can NEVER activate in production, regardless of this flag.
    ks_demo: bool = False

    @property
    def is_dry_run(self) -> bool:
        """In dev mode, *always* dry-run. In prod, dry-run only if SMTP missing."""
        if self.mode == "dev":
            return True
        return not (self.smtp_host and self.smtp_username and self.smtp_password)

    @property
    def allowed_providers(self) -> tuple[str, ...]:
        """OAuth providers the Killswitch layer will accept, lower-cased."""
        return tuple(
            p.strip().lower()
            for p in self.ks_allowed_providers.split(",")
            if p.strip()
        )

    @property
    def ks_redirect_uri(self) -> str:
        """Full OAuth redirect URI the callback route is served at."""
        return self.ks_oauth_redirect_base.rstrip("/") + "/api/v1/auth/callback"

    @property
    def demo_enabled(self) -> bool:
        """Demo mode is only ever available in dev — never in prod."""
        return self.mode == "dev" and self.ks_demo

    @property
    def cookie_secure(self) -> bool:
        """Set the Secure flag on the session cookie in prod (https) only.

        In dev we serve over http://localhost, where a Secure cookie would
        never be sent back by the browser — so dev keeps it off.
        """
        return self.mode == "prod"


# Convenience singleton used by api.py and the CLI. Tests construct their own.
def get_settings() -> Settings:
    return Settings()
