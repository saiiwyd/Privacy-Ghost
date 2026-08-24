# Privacy Ghost — Threat Model (v0.1, pragmatic)

| Field | Value |
|---|---|
| **Version** | 0.1 |
| **Status** | Draft — first cut, not yet externally reviewed |
| **Owner** | (assign before merging) |
| **Last reviewed** | 2026-05-23 |
| **Next review** | 2026-08-23 (or before any change to crypto, auth, or data flow) |
| **Audience** | Engineering, future contributors, prospective security reviewers, sophisticated users |

> **Why this document exists.** Privacy Ghost markets a zero-knowledge trust model. That promise only holds if we can show *what* we mean by it, *who* we defend against, and *how* the system is built to honor it. This document is the source of truth for those answers. It is also a hard gate: no feature ships that contradicts it without a written, dated amendment here.

---

## 1. Scope

**In scope (v0.1):**

- Privacy Ghost web app (Next.js marketing site + future authenticated app)
- Privacy Ghost backend (FastAPI server) — orchestration, account state, broker queue
- Desktop agent (Python, Mac + Windows) — local scanning + broker submission
- Mobile agent (React Native, Android first) — on-the-go scanning
- Data broker deletion pipeline
- User key material and any encrypted blobs stored server-side

**Out of scope (v0.1):**

- Threats against third-party services we depend on (Stripe, our DNS provider, package registries) — tracked separately in `docs/SUPPLY_CHAIN.md` when written
- iOS agent (deferred)
- Enterprise / B2B features (deferred)
- Active anti-fraud / abuse mitigation against users targeting the service itself (covered when paid tier launches)

---

## 2. Trust commitments

These are the **public promises** we make to users. Every commitment must be testable and engineer-defensible. If a commitment cannot be honored today, it is marked accordingly.

| # | Commitment | Status today | Plan to honor |
|---|---|---|---|
| TC-1 | Network scan results never leave the user's device unless they explicitly export or share them. | ✅ Trivially true (no scanning implemented yet); enforced architecturally going forward | Agent never opens an outbound connection containing scan payload except for explicit user-triggered export |
| TC-2 | The server cannot read any sensitive user data at rest (vault contents, scan history, broker evidence). | ❌ Not yet implemented | Client-side encryption with user-held key (libsodium `crypto_secretbox`) before any upload; server stores opaque blobs only |
| TC-3 | Account credentials cannot be replayed even if our database is fully exfiltrated. | ❌ Not yet implemented | Passkey-first auth (WebAuthn). Fallback to argon2id-hashed passwords if needed |
| TC-4 | We do not log IP addresses in identifiable form. | ❌ Not yet implemented | At ingress, truncate IPv4 to /24 and IPv6 to /48 before any structured log line; raw IPs available only to upstream CDN for DDoS, retained ≤ 7 days |
| TC-5 | The desktop agent binary you run is the one we published. | ❌ Not yet implemented | Code signing (Apple Developer ID + Windows EV cert) + per-release SHA-256 manifest published on a separate domain |
| TC-6 | Broker deletion requests we send on your behalf are auditable by you. | ❌ Not yet implemented | Per-request evidence record (timestamp, broker, form payload hash, response) stored client-encrypted; user can export full audit trail |
| TC-7 | Source code for the agent is open and reproducibly buildable. | ❌ Repo is private | Open-source the `agent-desktop/` and `agent-mobile/` directories on M2 launch; publish reproducible build instructions |
| TC-8 | We will publish a security incident report within 72 hours of confirming any breach affecting user data. | N/A | Documented in `docs/INCIDENT_RESPONSE.md` (to be written) |

**Promise hygiene rule:** if a marketing page asserts something not on this list, the marketing page is wrong. The threat model is canonical.

---

## 3. System overview & trust boundaries

```
                                 ┌─────────────────────────────────────┐
                                 │            USER'S DEVICE            │
                                 │                                     │
   ┌────────────┐                │   ┌──────────────────────────┐      │
   │            │   HTTPS (TLS)  │   │  Web UI (browser)        │      │
   │  Browser   │ ◀────────────▶ │   │  - account dashboard      │      │
   │            │                │   │  - encrypted vault UI    │      │
   └────────────┘                │   └────────────┬─────────────┘      │
                                 │                │ localhost            │
                                 │                ▼                      │
                                 │   ┌──────────────────────────┐      │
                                 │   │  Desktop Agent (Python)  │      │
                                 │   │  - nmap scans            │      │
                                 │   │  - broker submissions    │      │
                                 │   │  - local key material    │      │
                                 │   └──────────────────────────┘      │
                                 └─────────────────────────────────────┘
                                                  ▲
                                                  │ HTTPS (TLS), E2EE payloads
                                                  ▼
                                 ┌─────────────────────────────────────┐
                                 │         PRIVACY GHOST SERVER        │
                                 │                                     │
                                 │   ┌──────────────────────────┐      │
                                 │   │  FastAPI                 │      │
                                 │   │  - account auth          │      │
                                 │   │  - opaque blob storage    │      │
                                 │   │  - broker job queue       │      │
                                 │   └──────────────────────────┘      │
                                 │                                     │
                                 │   ┌──────────────────────────┐      │
                                 │   │  Postgres (managed)       │      │
                                 │   │  - users, sessions        │      │
                                 │   │  - encrypted blobs        │      │
                                 │   └──────────────────────────┘      │
                                 └─────────────────────────────────────┘
                                                  │
                                                  ▼
                                  ┌─────────────────────────────┐
                                  │      DATA BROKERS (200+)    │
                                  │  - opt-out forms             │
                                  │  - confirmation emails        │
                                  └─────────────────────────────┘
```

**Trust boundaries (T marks each):**

- **T1: Browser ↔ User's OS** — we trust the browser sandbox and the user's OS. Out of scope to defend against a compromised OS.
- **T2: Browser ↔ Desktop Agent (localhost)** — agent listens on `127.0.0.1` only. Origin-restricted via per-install random token; never accepts requests from arbitrary local processes.
- **T3: Desktop Agent ↔ Server** — TLS 1.3 only. Payloads of user data are E2EE *above* the transport layer.
- **T4: Server ↔ Database** — same security zone; not a trust boundary for our threat model.
- **T5: Server ↔ Data brokers** — fully untrusted. Brokers see only the data the user explicitly chose to submit.

---

## 4. Adversary model

We rank adversaries by **capability**, not by intent.

### Tier 0 — Curious neighbor / casual attacker
- Observes Wi-Fi traffic, knows basic tools.
- **Defense:** TLS everywhere, no plaintext over the network.

### Tier 1 — Targeted online attacker (most users' actual threat)
- Knows your email, may attempt account takeover, credential stuffing, phishing.
- Can buy data about you from brokers (which is the entire reason you're using us).
- **Defense:** Passkey-first auth, server-side rate limiting + bot detection, no email-only password reset (passkey or recovery key only), brand domain rigorously protected (DMARC p=reject).

### Tier 2 — Sophisticated criminal
- Has phishing infrastructure, can compromise SaaS supply chains, will attempt malware delivery posing as our installer.
- **Defense:** Signed binaries, published hash manifests on a separate domain, prominent install verification instructions, hardware-key 2FA available for any account that adds it.

### Tier 3 — Hostile data broker / aggrieved third party
- Recognizes that *we are an attack on their business* and will try to identify, block, or poison our submission pipeline.
- May submit malicious data into our pipeline; may impersonate brokers in confirmation emails.
- **Defense:** Per-broker submission accounts, evidence chain that's reproducible, confirmation-link verification (don't blindly trust "you've been removed" emails), allowlist of confirmation sender domains.

### Tier 4 — Privacy Ghost insider (malicious employee or contractor)
- This is the adversary every privacy product must take seriously, because users do.
- **Defense:** Zero-knowledge encryption ensures even a fully-compromised server sees only opaque blobs. Production access via short-lived JIT credentials, audit-logged. No employee can read user vault contents — period.

### Tier 5 — Privacy Ghost compromised infrastructure
- An attacker who breaches our server completely. Database dump, source code, signing keys.
- **Defense (for user data):** Same as Tier 4 — the zero-knowledge design means a server breach doesn't expose vault contents. Auth secrets are derived per-session and cannot decrypt anything stored.
- **Defense (for signing):** Code signing keys live on hardware tokens, never in CI. Releases are signed manually with the token plugged in.

### Tier 6 — Nation-state targeting a specific user
- **Out of scope** for v0.1. Documented honestly on the marketing site: "Privacy Ghost is designed to defeat commercial surveillance and casual targeted attacks. It is not designed to defeat a determined nation-state attacker, and no consumer-grade product can credibly make that claim."

---

## 5. Assets

What we protect, ranked by impact-if-compromised:

| Asset | Where it lives | If exposed → |
|---|---|---|
| **A1: User vault contents** (data broker evidence, personal info submitted for opt-outs, scan history) | Client device + opaque blobs on server | Catastrophic — defeats the entire product premise |
| **A2: User auth credentials** (passkey public key, session tokens) | Server (public key only), user device (private key in OS keystore) | High — account takeover risk |
| **A3: Code signing private keys** | Hardware token, single physical custody | Catastrophic — attacker can ship malicious agent updates to everyone |
| **A4: Production database encryption key** | Cloud KMS | High — at-rest encryption defeated, but vault contents still safe (E2EE) |
| **A5: Broker submission accounts** (the email accounts we use to receive confirmations) | Mail provider | Medium — broker pipeline disrupted |
| **A6: User email addresses + billing identifiers** | Server | Medium — phishing target list; cannot be E2EE because we need it for billing and account recovery |
| **A7: Source code** (server) | Private GitHub | Low — should be assumed public; security cannot rest on code secrecy |
| **A8: Source code** (agent) | GitHub | None — will be open source |

---

## 6. Top 10 threats

Each threat: description, severity (likelihood × impact), mitigation, status.

### T1. Server-side database breach exposes user vault contents
- **Likelihood:** Medium (SaaS DBs get breached)
- **Impact:** Catastrophic
- **Mitigation:** Vault contents are encrypted client-side with a key derived from the user's passkey + a server-stored salt. Server never sees plaintext. A full DB dump yields opaque ciphertext.
- **Status:** ❌ Not implemented. **GATING for first paid release.**

### T2. Malicious installer impersonating Privacy Ghost
- **Likelihood:** High once we have any brand recognition
- **Impact:** Catastrophic per affected user (root-level malware)
- **Mitigation:** Apple Developer ID + Windows EV code signing. SHA-256 manifest on a separate apex domain (e.g., `releases.privacy-ghost.org`) with DNSSEC. README install instructions show users how to verify hash.
- **Status:** ❌ Not implemented. **GATING for any public release.**

### T3. Localhost agent endpoint accessible to other local processes
- **Likelihood:** Medium (any malware on the same machine can hit `127.0.0.1`)
- **Impact:** High (can read scan results, potentially trigger actions)
- **Mitigation:** Agent generates a per-install random 256-bit token at first run, stored in OS keychain. Browser receives this token only via the agent's signed install flow. Every request to the agent must present the token. Origin header must match the Privacy Ghost domain or `localhost` with the matching token.
- **Status:** ❌ Not implemented. **GATING before agent ships.**

### T4. Phishing site impersonating the Privacy Ghost dashboard
- **Likelihood:** High once we have customers
- **Impact:** Medium (passkey resistant to phishing by design, but recovery flows could be abused)
- **Mitigation:** Passkey auth eliminates credential phishing. DMARC p=reject + BIMI on the primary domain. Brand-protect typo squats. Never send links in transactional email — only render destination URLs the user can manually paste.
- **Status:** ❌ Not implemented.

### T5. Insider reads user vault contents
- **Likelihood:** Low (small team) but rises with hiring
- **Impact:** Catastrophic (existential brand event)
- **Mitigation:** Same as T1 — vault is opaque to anyone with server access, including us. Production access is JIT-issued, audit-logged, and limited to non-vault tables. No employee or contractor receives standing read access to any column containing user-submitted text.
- **Status:** ❌ Not implemented.

### T6. Broker pipeline poisoning (hostile broker submits fake "removal confirmed" messages)
- **Likelihood:** Medium (we are the broker industry's enemy)
- **Impact:** Medium (false reassurance, undermines product value)
- **Mitigation:** Confirmation messages must be verified against the broker's known sender domain. Each broker submission tracks a one-time correlation ID that the broker echoes back; reject any "confirmation" missing the ID. Re-verify removal at +30, +60, +90 days by re-scanning the broker's public surface.
- **Status:** ❌ Not implemented.

### T7. Supply chain attack via npm or PyPI dependency
- **Likelihood:** Medium-High (industry trend)
- **Impact:** High (any dependency in the agent has agent privileges)
- **Mitigation:** `npm ci` only, locked. `pip-audit` and `npm audit` in CI, blocking on high+ severity. Lockfile diffs reviewed manually on PRs. Pin transitive deps where feasible. Sigstore verification for critical deps once available. No `postinstall` scripts allowed without explicit review.
- **Status:** ⚠️ Partial — lockfile exists, no audit gating in CI yet.

### T8. Account recovery becomes the weakest link
- **Likelihood:** High (every passkey product hits this)
- **Impact:** High (defeats T1 mitigation if recovery exposes vault)
- **Mitigation:** Recovery is via a one-time printed/saved recovery key generated client-side at signup. Lose the recovery key and the passkey → the vault is gone. **This is by design and documented prominently.** No "email me a reset link" option. Optional "social recovery" via N-of-M trusted contacts deferred until M5+.
- **Status:** ❌ Not implemented.

### T9. Side-channel leak from agent activity (DNS, traffic patterns)
- **Likelihood:** Medium
- **Impact:** Low-Medium (an observer learns *that* you use Privacy Ghost, not *what* you scanned)
- **Mitigation:** Document honestly that traffic-pattern privacy is out of scope for v0.1. Don't use product-identifying DNS names from the agent (no `agent-telemetry.privacy-ghost.org`); route everything through the main domain. Constant-time padding deferred.
- **Status:** ⚠️ Will be documented; full mitigation deferred.

### T10. Legal compulsion to backdoor or hand over user data
- **Likelihood:** Low for a small operation, rises with scale
- **Impact:** Catastrophic for trust if not handled
- **Mitigation:** Architecturally, we cannot decrypt vault contents — a court order to "produce user data" yields opaque blobs. Warrant canary published quarterly. Jurisdiction choice (entity domicile) is part of long-term planning; document current jurisdiction transparently.
- **Status:** ⚠️ Architecturally mitigated by T1, but warrant canary not yet published.

---

## 7. Crypto stack — decisions

| Concern | Choice | Rationale | Alternative considered |
|---|---|---|---|
| Symmetric encryption (vault blobs) | **libsodium `crypto_secretbox`** (XSalsa20-Poly1305) | Misuse-resistant, well-audited, available everywhere | AES-GCM (rejected: nonce reuse footguns) |
| Asymmetric (key exchange when needed) | **X25519** | Standard, fast, side-channel resistant | NIST P-256 (rejected: provenance, complexity) |
| Password hashing (if passwords are used at all) | **argon2id**, memory=64MiB, t=3, parallelism=1 | OWASP recommendation 2025 | scrypt (acceptable fallback) |
| Key derivation from passkey | **HKDF-SHA-256** | Standard | Argon2 (overkill for KDF over high-entropy input) |
| Random | **OS CSPRNG only** (`secrets` in Python, `crypto.getRandomValues` in browser, `crypto/rand` everywhere else) | No `Math.random()` ever | n/a |
| TLS | **TLS 1.3 only**, no 1.2 fallback after M3 | Forward secrecy, AEAD-only | TLS 1.2 (rejected by M3) |

**Single-implementation rule:** every crypto operation in the codebase routes through a wrapper in `shared/crypto/`. No direct calls to library primitives outside that module. This is the only way to keep the threat model and the code in sync.

---

## 8. Server visibility table — what we CAN and CANNOT see

This is the table that goes on the public site, eventually.

| Data | Server visibility | Why |
|---|---|---|
| Email address | Plaintext | Required for billing receipts and account recovery emails |
| Billing token (Stripe customer ID) | Plaintext | Required for payment |
| Account creation timestamp | Plaintext | Needed for ops |
| Vault contents (data submitted for broker opt-outs, scan history, broker evidence) | **Opaque ciphertext only** | E2EE — client encrypts before upload |
| Scan results | **Never uploaded** | Stay on the user's device unless explicitly exported |
| IP address (raw) | Truncated at ingress (/24 IPv4, /48 IPv6), CDN may see raw for ≤7d | Anti-abuse minimum |
| Passkey public key | Plaintext | Required for WebAuthn |
| Passkey private key | **Never received by server** | Lives in user's OS keystore |
| Recovery key | **Never received by server** | Lives only on the user's printed/saved copy |
| Last login timestamp | Plaintext | Needed for security review (suspicious activity) |
| Broker submission job state ("queued", "submitted", "confirmed", "failed") | Plaintext (state only) | Needed for the queue worker |
| Broker submission payload | **Opaque ciphertext** | Decrypted only inside the agent at submission time |

---

## 9. Known unknowns / open decisions

These need answers before M2. Each becomes its own ADR.

| # | Decision | Tentative direction | Deadline |
|---|---|---|---|
| OQ-1 | Where does the user's encryption key live? Derived from passkey, separately stored, or hybrid? | Passkey + a server-stored salt; key derived per-session | Before any vault code ships |
| OQ-2 | Are we self-hosting auth or using a vendor (Clerk, Stytch, WorkOS)? | Self-hosted on top of `webauthn` lib — vendor lock-in is unacceptable for a privacy product | M2 |
| OQ-3 | What's our hosting strategy? Bare VPS, managed platform (Fly/Render), or hyperscaler? | Likely Fly.io or Hetzner; jurisdiction matters | M3 |
| OQ-4 | Mobile platform first — Android or iOS? | Android (lower bar; iOS app review is hostile to network-scan apps) | Already decided |
| OQ-5 | How do we handle data subject access requests for our own users? | DSAR endpoint that returns exactly what we know (mostly: email, billing ID, opaque blobs we can't decrypt) | M4 |
| OQ-6 | License model for the agent? | AGPLv3 or MPL 2.0 — needs lawyer | Before open-sourcing in M2 |
| OQ-7 | Bug bounty platform — HackerOne, self-hosted, or none until M6? | Self-hosted disclosure (security.txt + dedicated mailbox) at M1; HackerOne at M6 if budget allows | M1 |

---

## 10. Review cadence

- **Quarterly review** — full read-through, all "status" markers re-verified against the code
- **Triggered review** — any of these forces an immediate re-read and amendment:
  - Adding a new third-party service that handles user data
  - Changing any crypto primitive or key flow
  - Adding a new data type the server stores
  - Hiring, contracting, or granting any new human access to production
  - Any incident, near-miss, or external security finding

Each change to this document is a commit with a reviewer signature. No silent edits.

---

## 11. Change log

| Date | Author | Change |
|---|---|---|
| 2026-05-23 | (initial author) | Created v0.1 from greenfield audit |

---

## Appendix A — What this document is not

- **Not a security policy.** That's `docs/SECURITY_POLICY.md` (to be written, M1).
- **Not an incident response plan.** That's `docs/INCIDENT_RESPONSE.md` (to be written, M1).
- **Not a guarantee.** This is the threat model the engineering team commits to defend against. It is not a promise that no attack will ever succeed.
- **Not a marketing document.** Marketing copy that contradicts this document is to be corrected, not the other way around.

## Appendix B — References

- Signal's published model: https://signal.org/blog/
- 1Password security design: https://1passwordstatic.com/files/security/1password-white-paper.pdf
- Bitwarden security whitepaper
- OWASP Threat Modeling
- IETF RFC 9580 (OpenPGP — modern crypto reference for E2EE rationale)
- NIST SP 800-63B (digital identity guidelines)
