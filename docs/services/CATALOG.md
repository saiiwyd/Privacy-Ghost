# Privacy Ghost — Service Catalog (v0.1, draft)

> The set of services that **Kill Switch v0.1** will support at launch.
> This document is the single source of truth for what counts as a "supported service" and the metadata required to send a deletion request on behalf of a user.

| Field | Value |
|---|---|
| **Version** | 0.1 |
| **Status** | Draft — **none of the entries below are launch-verified yet** |
| **Owner** | (assign) |
| **Last reviewed** | 2026-05-23 |
| **Next review** | Before any entry is set to `verified` |
| **Parent** | `docs/THREAT_MODEL.md`, future `docs/features/0001-kill-switch.md` |

---

## 1. Why this is a separate document

The catalog has to be:

- **Auditable** — when we send a deletion request to LinkedIn citing GDPR Article 17, our outbound email is only as defensible as the metadata we relied on. If we sent to the wrong address or cited the wrong process, we expose the user and ourselves.
- **Machine-readable** — the future queue worker reads this. So the schema must be strict.
- **Version-controlled** — every entry change is a commit, reviewable, dated.
- **Honest about confidence** — every entry carries a `verification_status` that gates whether the queue is allowed to use it.

For those reasons it lives in its own file (eventually `catalog.yaml` for the worker, this markdown as the human source of truth).

---

## 2. Entry schema

Every entry in §5 below conforms to this schema. The future `catalog.yaml` will mirror it 1:1.

```yaml
slug:                   # url-safe identifier, e.g. "linkedin"
name:                   # canonical name, e.g. "LinkedIn"
category:               # one of: social | saas | commerce | streaming | communication | finance | dating | gaming
homepage:               # https://example.com
privacy_policy_url:     # https://example.com/privacy
deletion_mechanism:     # one of:
                        #   email_gdpr_ccpa  (we send a templated legal request)
                        #   in_account_only  (only the user can delete; we coach them)
                        #   both             (either path works)
                        #   web_form         (privacy portal form — requires Playwright)
privacy_contact:        # the email or URL we actually send to
identity_proof_required: # what the company will ask the user to provide:
                        #   - email_ownership
                        #   - government_id
                        #   - account_username
                        #   - last_login_or_payment
                        #   - notarized_affidavit  (rare, real)
response_sla_days:      # company's stated commitment, in days. Default 30 (GDPR) / 45 (CCPA)
evidence_returned:      # what the company sends back when complete:
                        #   - email_confirmation
                        #   - in_app_notice
                        #   - none  (silent deletion — we must re-verify)
verification_status:    # one of:
                        #   unverified         — taken from public sources, not tested
                        #   contact_verified   — privacy contact reachable, no test deletion run
                        #   pilot_passed       — one real deletion completed end-to-end
                        #   launch_ready       — three deletions completed, SLA met, evidence captured
                        #   launch_blocked     — known issue (changed process, broker-style behavior)
verified_at:            # ISO date of last verification
verified_by:            # initials / handle of verifier
notes:                  # known quirks, references, gotchas
```

---

## 3. Verification protocol (gate to launch)

An entry **cannot** be served to a real user until it reaches `launch_ready`. The process:

1. **`unverified` → `contact_verified`**
   Confirm the privacy contact still exists and accepts mail by sending a one-line non-action email (e.g., "Can you confirm this is the correct contact for privacy requests under GDPR Article 17?"). Capture the auto-reply or human response.

2. **`contact_verified` → `pilot_passed`**
   Run a *single* end-to-end deletion using a Privacy Ghost-controlled test account we created on the service for this purpose. Capture: sent request, ack response, final confirmation, time-to-completion.

3. **`pilot_passed` → `launch_ready`**
   Repeat (2) two more times across at least two weeks. SLA must be ≤ company-stated `response_sla_days` for all three pilots. Evidence collection must be reproducible. If any of the three fails, the entry stays at `pilot_passed` and a `notes` row is added describing the failure.

4. **Any → `launch_blocked`**
   If any pilot reveals: identity demands not in the schema, multi-step verification not described in their policy, geographic restrictions that conflict with our user base, or the contact bouncing — set to `launch_blocked` with a written reason.

**No entry skips steps.** No exceptions.

---

## 4. Categories used in this draft

For v0.1 we deliberately cover services that are:
- Common (most adults have one)
- Well-known to publish a privacy contact
- Mostly subject to GDPR or CCPA (or both — they apply to anyone serving EU / CA residents)
- Where deletion is a *real* product action (not an analytics tracker we're trying to opt out of)

Note: **data brokers are excluded from this catalog.** Brokers are a separate pipeline with different legal mechanics — they go in `docs/brokers/CATALOG.md` (to be written).

---

## 5. The first 25 — Kill Switch v0.1 target set

> ⚠️ **Every entry below is `unverified`.** The privacy contacts and processes are starting points based on public privacy policies as I understand them. Each one must complete §3's verification protocol before being exposed to a real user. Treat the entries as a *research target list*, not a launch list.

### Social platforms (6)

| # | Slug | Name | Deletion mechanism | Privacy contact (starting point) | Status |
|---|---|---|---|---|---|
| 1 | `linkedin` | LinkedIn | `both` — account settings + GDPR email | `dpo@linkedin.com` (or LinkedIn Privacy Web Form) | unverified |
| 2 | `reddit` | Reddit | `email_gdpr_ccpa` | Reddit Privacy Web Form (`reddit.com/personal-data-request`) | unverified |
| 3 | `pinterest` | Pinterest | `email_gdpr_ccpa` | `privacy-rights@pinterest.com` | unverified |
| 4 | `tumblr` | Tumblr | `both` | `privacy@automattic.com` | unverified |
| 5 | `quora` | Quora | `in_account_only` | n/a — account settings → delete | unverified |
| 6 | `x_twitter` | X (Twitter) | `email_gdpr_ccpa` | X Privacy Web Form | unverified |

### Communication / messaging (4)

| # | Slug | Name | Deletion mechanism | Privacy contact (starting point) | Status |
|---|---|---|---|---|---|
| 7 | `discord` | Discord | `email_gdpr_ccpa` | Discord Privacy Request Form | unverified |
| 8 | `slack` | Slack | `email_gdpr_ccpa` | `privacy@salesforce.com` (Slack is Salesforce) | unverified |
| 9 | `zoom` | Zoom | `email_gdpr_ccpa` | `privacy@zoom.us` | unverified |
| 10 | `snapchat` | Snapchat | `email_gdpr_ccpa` | Snap Privacy Request Form | unverified |

### Streaming / media (3)

| # | Slug | Name | Deletion mechanism | Privacy contact (starting point) | Status |
|---|---|---|---|---|---|
| 11 | `spotify` | Spotify | `email_gdpr_ccpa` | Spotify Account Closure Form | unverified |
| 12 | `netflix` | Netflix | `in_account_only` | n/a — account settings → cancel + delete | unverified |
| 13 | `youtube` | YouTube (Google) | `in_account_only` | n/a — Google Takeout + delete | unverified |

### SaaS / productivity (5)

| # | Slug | Name | Deletion mechanism | Privacy contact (starting point) | Status |
|---|---|---|---|---|---|
| 14 | `notion` | Notion | `email_gdpr_ccpa` | `privacy@makenotion.com` | unverified |
| 15 | `figma` | Figma | `email_gdpr_ccpa` | `privacy@figma.com` | unverified |
| 16 | `canva` | Canva | `email_gdpr_ccpa` | `privacy@canva.com` | unverified |
| 17 | `dropbox` | Dropbox | `email_gdpr_ccpa` | `privacy@dropbox.com` | unverified |
| 18 | `evernote` | Evernote | `email_gdpr_ccpa` | `privacy@evernote.com` | unverified |

### Commerce (4)

| # | Slug | Name | Deletion mechanism | Privacy contact (starting point) | Status |
|---|---|---|---|---|---|
| 19 | `ebay` | eBay | `email_gdpr_ccpa` | eBay Customer Service Privacy Form | unverified |
| 20 | `etsy` | Etsy | `email_gdpr_ccpa` | `privacy@etsy.com` | unverified |
| 21 | `airbnb` | Airbnb | `email_gdpr_ccpa` | Airbnb Privacy Web Form | unverified |
| 22 | `uber` | Uber | `email_gdpr_ccpa` | Uber Privacy Web Form | unverified |

### Dating / lifestyle (2)

| # | Slug | Name | Deletion mechanism | Privacy contact (starting point) | Status |
|---|---|---|---|---|---|
| 23 | `tinder` | Tinder | `email_gdpr_ccpa` | `privacy@gotinder.com` | unverified |
| 24 | `bumble` | Bumble | `email_gdpr_ccpa` | `feedback@team.bumble.com` (privacy queries) | unverified |

### Gaming (1)

| # | Slug | Name | Deletion mechanism | Privacy contact (starting point) | Status |
|---|---|---|---|---|---|
| 25 | `steam` | Steam (Valve) | `email_gdpr_ccpa` | Steam Support Privacy Request | unverified |

---

## 6. Deliberately deferred (not in v0.1)

These are common asks and we should explain *why* they're not v1, to set expectations:

| Service | Why deferred |
|---|---|
| **Google / Apple / Microsoft accounts** | These are identity providers — deleting them cascades and breaks everything else. We refuse to handle these in v1 to protect users from foot-guns. Coach the user to do it themselves with our checklist. |
| **Financial accounts** (banks, brokerages) | Account closure has legal/regulatory complications we are not prepared to handle. Out of scope. |
| **Email providers** (Gmail, Outlook, ProtonMail) | Same identity-provider risk. Coach only. |
| **Government services** | Legally fraught and varies by jurisdiction. Out of scope. |
| **Data brokers** (Spokeo, Whitepages, BeenVerified, etc.) | Separate pipeline (`docs/brokers/CATALOG.md`). Different legal mechanics. |
| **Adtech profile services** (Acxiom, Experian) | Separate pipeline. |
| **Healthcare / HIPAA-covered services** | Distinct legal regime. Out of scope. |
| **Apple / Google in-app subscriptions** | Have to be cancelled via the OS subscription manager, not the service. We'll redirect the user. |

---

## 7. Per-entry: what we actually send

For every `email_gdpr_ccpa` entry, the outbound message template is:

```
To:      <privacy_contact>
From:    requests@privacyghost.<tld>     # dedicated mailbox, SPF/DKIM/DMARC aligned
Subject: GDPR Article 17 / CCPA §1798.105 Verified Consumer Request — <user pseudonym ID>

To the Privacy Officer of <Service Name>,

I am writing as an Authorized Agent for <User Full Name>, who is a
data subject under GDPR Article 17 and/or a Consumer under the
California Consumer Privacy Act (Cal. Civ. Code §1798.105).

The data subject hereby requests deletion of all personal information
your organization holds about them, in accordance with the rights
granted under the applicable law(s).

Attached:
  1. Signed authorization (PDF) granting Privacy Ghost authority to
     act on the data subject's behalf
  2. Verified identity proof (Persona / Stripe Identity attestation)
  3. Account identifiers the data subject recalls: <email, username, last4>

Please confirm receipt within 10 business days and complete deletion
within <response_sla_days> days as required under the applicable law.
Send confirmation of completion to this email address; we will not
follow links in your response.

Correlation ID: <opaque-token-per-request>

Sincerely,
Privacy Ghost (acting as Authorized Agent for <User>)
```

Per-entry overrides go in the `notes` field — for example, "Spotify prefers their web form; email is a fallback."

---

## 8. What this catalog does *not* commit to

- **No automated form submission.** Entries marked `web_form` are out of scope for v0.1 — they require Playwright infra we won't have.
- **No login-as-user actions.** We never store or use the user's password for the service we're deleting. Ever.
- **No silent re-submission.** If a service fails to respond within SLA, we surface that to the user with options (escalate to DPA complaint, manual follow-up); we don't auto-resubmit.
- **No "we got it deleted" claim without evidence.** A service with `evidence_returned: none` means we mark it "submitted, evidence not provided" — never "deleted ✓" unless we have proof.

---

## 9. Open questions

| # | Question | Owner | Deadline |
|---|---|---|---|
| OQ-C1 | Do we register as an Authorized Agent in California, or rely on the per-request written authorization? | Legal advisor | Before first real submission |
| OQ-C2 | What's our mailbox provider for `requests@`? Must support SPF/DKIM/DMARC, programmatic send, and reliable inbound. | Founder | M2 |
| OQ-C3 | Identity verification vendor — Persona, Stripe Identity, or self-hosted? Cost vs. UX. | Founder | M2 |
| OQ-C4 | How do we handle services that don't operate in our user's jurisdiction (EU user, US-only service)? | Legal advisor | M3 |
| OQ-C5 | Catalog versioning — do users see which version of an entry was used when their request was filed? | Product | M3 |
| OQ-C6 | When a `pilot_passed` entry's process changes mid-flight, do we hold all in-flight requests? | Operations | M3 |

---

## 10. How this evolves

- Every catalog change is a PR — diffable, dated, reviewable.
- A weekly script (future) audits every `launch_ready` entry by re-sending the §3.1 contact-verification probe. Failures auto-flip the status to `unverified` and pause the queue for that service.
- New services proposed via issue, scored on: coverage (how many users likely have it), difficulty, legal complexity. Added only after passing §3.

---

## 11. Change log

| Date | Author | Change |
|---|---|---|
| 2026-05-23 | (initial author) | Created v0.1 with 25 unverified target entries |
