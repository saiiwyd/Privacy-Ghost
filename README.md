# Privacy Ghost

**The zero-knowledge privacy suite for citizens**

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Tech Stack](https://img.shields.io/badge/Tech-Next.js%20%7C%20FastAPI%20%7C%20Python-blue)](#tech-stack)
[![Build Status](https://img.shields.io/badge/build-passing-brightgreen)](#)

## The Problem
In 2026, the rise of AI deepfakes and aggressive data brokers poses an unprecedented threat to individual privacy. Personal data is harvested, analyzed, and monetized without consent, leaving citizens vulnerable to surveillance, identity theft, and targeted manipulation.

## The Solution
Privacy Ghost employs a **Hybrid Architecture (Web UI + Local Payloads)**. This unique approach allows users to manage their privacy preferences through a seamless web interface while ensuring that sensitive scanning and remediation actions occur entirely locally on their devices.

## Features
* **Data Deletion:** Automatically identify and send deletion requests to known data brokers.
* **Wi-Fi Audit:** Scan local networks for unauthorized devices and vulnerabilities.
* **Zero-Knowledge Trust:** All processing happens locally; your data never leaves your device unless explicitly authorized.

## Tech Stack
| Component | Technology | Description |
| :--- | :--- | :--- |
| **Frontend** | Next.js | Modern, responsive Web UI |
| **Backend** | FastAPI | Shared API connecting Web and Agents |
| **Mobile** | Android (React Native) | On-the-go privacy protection |
| **Desktop** | Python / Nmap | Local vulnerability and network scanning |

## Installation

### Quick Start: Web & Server
1. Clone the repository and navigate to the root directory.
2. Install frontend dependencies:
   ```bash
   npm install
   ```
3. Start the backend (requires Python 3.10+):
   ```bash
   cd server
   pip install fastapi uvicorn
   uvicorn main:app --reload
   ```
4. Start the frontend:
   ```bash
   npm run dev:web
   ```

### Quick Start: Desktop Agent
1. Navigate to the desktop agent directory:
   ```bash
   cd agent-desktop
   ```
2. Install local Python requirements:
   ```bash
   pip install -r requirements.txt
   ```
3. Run the local scanner payload:
   ```bash
   python main.py
   ```

## Security & Privacy
**Your Privacy First:** Privacy Ghost is built on a zero-knowledge trust model. Our local scans and remediation scripts run entirely on-device. Network audits and vulnerability checks do not send telemetry or personal data back to any centralized server. What happens on your device, stays on your device.

The canonical security posture is defined in [`docs/THREAT_MODEL.md`](docs/THREAT_MODEL.md). Marketing copy that disagrees with the threat model is wrong.

---

## Kill Switch (v0.1) — operator runbook

The kill-switch submission engine assembles GDPR Article 17 / CCPA §1798.105 deletion requests on behalf of a verified user, sends them to a service's privacy contact, and tracks responses.

It is **dry-run by default**. No real outbound mail is sent until:

1. `PG_MODE=prod` is set in `.env`
2. SMTP credentials are configured
3. The target service entry has reached `launch_ready` per [`docs/services/CATALOG.md`](docs/services/CATALOG.md) §3

### Run the server

```bash
cd server
pip install -r requirements.txt
cp .env.example .env       # leave PG_MODE=dev for safe dry-run
uvicorn main:app --reload
```

Endpoints:

| Method & path | Description |
|---|---|
| `GET  /` | Health + current mode + dry-run flag + catalog stats |
| `GET  /catalog` | Services the queue is allowed to submit for (filtered by verification gate) |
| `GET  /catalog?include_unverified=true` | Full catalog including `unverified` entries |
| `POST /requests` | Create + send (or dry-run) a deletion request. Header: `X-User-Email: alex@example.com` |
| `GET  /requests/{correlation_id}` | Look up a submitted request by its correlation ID |

### Use the verification CLI

```bash
cd server

# Show every entry and its verification status
python verify_catalog.py list

# Only unverified entries
python verify_catalog.py list --status unverified

# Print the exact .eml that would be sent (no mail, no DB writes)
python verify_catalog.py show spotify --name "Alex Doe" --email alex@example.com --id alex_doe_123

# Dry-run a §3.1 contact-verification probe
python verify_catalog.py probe spotify

# Dry-run a pilot deletion request (writes a .eml to dryrun_outbox/)
python verify_catalog.py pilot spotify --name "Alex Doe" --email alex@example.com --id alex_doe_123
```

Live mail is **only** possible when `--live --confirm` AND `PG_MODE=prod` AND the service is at or above the configured verification gate. There are intentional speed bumps.

### Tests

```bash
cd server
python -m pytest tests/ -v
```

27 tests cover catalog loading, schema validation, submission assembly, mailer dry-run + verification-gate behavior, and end-to-end API round-trips.

### What's deliberately not built yet

- Real authentication — every endpoint trusts the `X-User-Email` header. M2 work.
- Identity verification (Persona / Stripe Identity). Required before any live `--live` send.
- Authorization-PDF generation. Required before any live send.
- Inbound email parsing for confirmations. The schema is ready; the worker isn't.
- Web-form auto-submission (Playwright). Out of scope for v0.1 — web-form entries print to operator console.
- Browser extension, Gmail/Outlook discovery scan, broker pipeline.

See [`docs/THREAT_MODEL.md`](docs/THREAT_MODEL.md) and [`docs/services/CATALOG.md`](docs/services/CATALOG.md) for the canonical roadmap and constraints.

---

## Killswitch — OAuth Janitor (auth & token-management foundation)

A second, **stateless** layer that maps a user's digital footprint and acts as a
privacy panic button. Unlike the deletion engine above (which persists
operational metadata to SQLite), this layer is **zero-persistence**: a user's
OAuth access token and any scan results live only in server RAM and are flushed
after execution, on TTL, or on self-destruct. Nothing token-related is ever
written to disk.

Implemented: OAuth auth + token management, inbox-metadata scan, bulk
revocation, and erasure-request formulation. Breach lookups (`killswitch/breach.py`,
Have I Been Pwned) are the remaining module.

### Endpoints (mounted under `/api/v1`)

| Method & path | Description |
|---|---|
| `GET  /api/v1/auth/login?provider=google` | 302 to provider consent (Authorization Code + PKCE; no offline access) |
| `GET  /api/v1/auth/callback` | Exchange code → fetch userinfo (binds the session to the verified email) → in-RAM session + httpOnly `ks_session` cookie |
| `GET  /api/v1/session` | Non-secret session status (provider, email, scopes, expiry). Never returns the token |
| `POST /api/v1/scan/mail` | Scan inbox header metadata for registration signals → identified apps (held in RAM only) |
| `POST /api/v1/janitor/revoke` | Bulk RFC 7009 revocation of supplied targets (+ `include_self` for our own token) |
| `POST /api/v1/janitor/erase` | Formulate a GDPR/CCPA erasure request bound to your verified email — authenticated send, or dry-run preview when no SMTP creds |
| `POST /api/v1/breach` | Check your verified email against Have I Been Pwned (the HIBP key stays server-side) |
| `POST /api/v1/auth/self-destruct` | Revoke Killswitch's own token (RFC 7009) and flush the session |
| `GET  /api/v1/audit` | Transparency feed — human-readable `text` + structured fields; tokens + query strings stripped |
| `GET  /api/v1/audit/stream` | The same feed as Server-Sent Events (live terminal) |

The state-changing POST routes (`scan/mail`, `janitor/revoke`, `janitor/erase`,
`auth/self-destruct`) require the double-submit `X-KS-CSRF` header.

### Dashboard + running the whole stack

```bash
# 1. Backend (from server/, after `cp .env.example .env`)
uvicorn main:app --reload                 # http://localhost:8000  (+ /docs)
# 2. Frontend (from the repo root)
npm run dev:web                           # http://localhost:3000
```

The interactive dashboard lives at **http://localhost:3000/killswitch** — Connect
Google, scan, revoke, erase, breach-check, self-destruct, and a **live audit
terminal** streaming `/api/v1/audit/stream`. The frontend holds **no secrets**:
it knows only the backend URL and an httpOnly session cookie; every key and token
stays server-side.

### Demo mode (no setup)

To try the whole flow without registering a Google app, set `PG_KS_DEMO=true` in
`server/.env` and click **Try the demo** on the dashboard. It logs in with a
simulated identity and fixture data (scan, revoke, breach), while erasure stays a
dry-run preview. Demo is **dev-only** — gated behind `PG_MODE=dev`, so it can
never activate in production.

### Configuration

Put the application's own OAuth client credentials + HIBP key in `server/.env`
(gitignored; see `.env.example`):

```
PG_KS_GOOGLE_CLIENT_ID=...
PG_KS_GOOGLE_CLIENT_SECRET=...
PG_KS_OAUTH_REDIRECT_BASE=http://localhost:8000
PG_KS_FRONTEND_URL=http://localhost:3000
PG_KS_HIBP_API_KEY=...        # backend-only; never sent to the browser
```

Google setup ([console](https://console.cloud.google.com/apis/credentials)):
OAuth client type **Web application**; authorized redirect URI
**`http://localhost:8000/api/v1/auth/callback`**; enable the Gmail API and add the
`gmail.metadata` scope; add your account as a **Test user**. Without creds the auth
routes return `503 not configured`; without an HIBP key `/breach` returns `503`.
Only Google is wired today; Microsoft and Apple are declared but not implemented.

### Security posture

- **Tokens never persisted** — held in `killswitch/session.py`'s in-memory store and flushed after use. No `access_type=offline`, so no refresh tokens are issued.
- **httpOnly session cookie** carries only an opaque session id; the access token stays server-side in RAM.
- **CSRF** — state-changing routes use a SameSite cookie plus a double-submit `X-KS-CSRF` header.
- **Transparency** — every internal step and outbound request is recorded (human message + method / host / path / status / purpose / timing only) for the client audit log; secrets and query strings are never recorded.
- **Erasure binding** — `/janitor/erase` is bound to the OAuth-verified email and sent via **authenticated** SMTP (or returned as a dry-run preview); never from an unauthenticated/spoofed connection.
- **Scan minimalism** — `/scan/mail` reads only `From`/`Subject` headers via the `gmail.metadata` scope; results live in session RAM and are never written to disk.
- **Known trade-off** — the in-memory store is single-process and is lost on restart (accepted per the chosen design; a signed/encrypted cookie is the forward path if multi-worker is needed).

