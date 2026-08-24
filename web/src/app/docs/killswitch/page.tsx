import type { Metadata } from 'next';
import Link from 'next/link';
import WordReveal from '@/components/site/WordReveal';
import AuditTerminalMock from '@/components/site/AuditTerminalMock';

export const metadata: Metadata = {
  title: 'Killswitch — documentation | Privacy Ghost',
  description:
    'How Killswitch works: the stateless OAuth janitor that maps your digital footprint, revokes app access, files GDPR/CCPA erasure requests, and audits breaches — with nothing persisted.',
};

/* ── reference list (single source of truth; superscripts link here) ── */
const references: { title: string; src: string; href: string }[] = [
  { title: 'GDPR Article 17 — Right to erasure (“right to be forgotten”)', src: 'Regulation (EU) 2016/679', href: 'https://gdpr-info.eu/art-17-gdpr/' },
  { title: 'CCPA §1798.105 — Consumers’ right to delete personal information', src: 'Cal. Civ. Code', href: 'https://leginfo.legislature.ca.gov/faces/codes_displaySection.xhtml?lawCode=CIV&sectionNum=1798.105' },
  { title: 'RFC 6749 — The OAuth 2.0 Authorization Framework', src: 'IETF', href: 'https://datatracker.ietf.org/doc/html/rfc6749' },
  { title: 'RFC 7636 — Proof Key for Code Exchange (PKCE)', src: 'IETF', href: 'https://datatracker.ietf.org/doc/html/rfc7636' },
  { title: 'RFC 7009 — OAuth 2.0 Token Revocation', src: 'IETF', href: 'https://datatracker.ietf.org/doc/html/rfc7009' },
  { title: 'Gmail API — restricted scopes (gmail.metadata: headers, no bodies)', src: 'Google', href: 'https://developers.google.com/gmail/api/auth/scopes' },
  { title: 'OpenID Connect Core — UserInfo endpoint', src: 'OpenID Foundation', href: 'https://openid.net/specs/openid-connect-core-1_0.html#UserInfo' },
  { title: 'Have I Been Pwned — API v3 (breachedaccount)', src: 'Troy Hunt', href: 'https://haveibeenpwned.com/API/v3' },
  { title: 'OWASP — Cross-Site Request Forgery Prevention Cheat Sheet', src: 'OWASP', href: 'https://cheatsheetseries.owasp.org/cheatsheets/Cross-Site_Request_Forgery_Prevention_Cheat_Sheet.html' },
  { title: 'Privacy Ghost — Threat Model (zero-knowledge commitments)', src: 'docs/THREAT_MODEL.md', href: 'https://github.com' },
];

function Ref({ n }: { n: number | number[] }) {
  const ns = Array.isArray(n) ? n : [n];
  return (
    <sup className="ref">
      {ns.map((x, i) => (
        <span key={x}>
          {i > 0 ? ' ' : ''}
          <a href={`#ref-${x}`} aria-label={`Reference ${x}`}>[{x}]</a>
        </span>
      ))}
    </sup>
  );
}

const toc = [
  { id: 'overview', label: 'Overview' },
  { id: 'capabilities', label: 'Capabilities' },
  { id: 'architecture', label: 'Zero-knowledge architecture' },
  { id: 'security', label: 'Security model' },
  { id: 'api', label: 'API reference' },
  { id: 'running', label: 'Running it' },
  { id: 'references', label: 'References' },
];

const capabilities = [
  {
    idx: '01',
    title: 'Footprint scan',
    body: 'Reads only message headers (From, Subject) via the Gmail metadata scope — never bodies or attachments — and maps which apps you hold accounts with by matching registration-signal subjects.',
    endpoint: 'POST /api/v1/scan/mail',
    refs: [3, 6],
  },
  {
    idx: '02',
    title: 'Token revocation',
    body: 'Severs OAuth grants through each provider’s standard RFC 7009 revocation endpoint. Bulk targets plus a one-click “revoke our own token”.',
    endpoint: 'POST /api/v1/janitor/revoke',
    refs: [5],
  },
  {
    idx: '03',
    title: 'Data erasure',
    body: 'Assembles a GDPR Article 17 / CCPA §1798.105 erasure request bound to your verified email and sends it over authenticated SMTP — or returns a dry-run preview.',
    endpoint: 'POST /api/v1/janitor/erase',
    refs: [1, 2],
  },
  {
    idx: '04',
    title: 'Breach audit',
    body: 'Checks your verified email against Have I Been Pwned. The API key stays on the server; the browser only ever sees the result.',
    endpoint: 'POST /api/v1/breach',
    refs: [8],
  },
  {
    idx: '05',
    title: 'Self-destruct',
    body: 'Revokes Killswitch’s own access token and flushes the in-memory session, so the backend can no longer act for you — on command.',
    endpoint: 'POST /api/v1/auth/self-destruct',
    refs: [5],
  },
];

const apiRows = [
  ['GET', '/api/v1/auth/login', 'Begin OAuth (Authorization Code + PKCE); 302 to provider consent'],
  ['GET', '/api/v1/auth/callback', 'Exchange code → fetch identity → in-RAM session → httpOnly cookie'],
  ['GET', '/api/v1/session', 'Non-secret session status + CSRF token (never the access token)'],
  ['POST', '/api/v1/scan/mail', 'Inbox-metadata footprint scan → identified apps'],
  ['POST', '/api/v1/janitor/revoke', 'Bulk RFC 7009 token revocation'],
  ['POST', '/api/v1/janitor/erase', 'Formulate / send a GDPR-CCPA erasure request'],
  ['POST', '/api/v1/breach', 'Have I Been Pwned lookup for the verified email'],
  ['POST', '/api/v1/auth/self-destruct', 'Revoke our own token + flush the session'],
  ['GET', '/api/v1/audit', 'Transparency feed (poll); tokens + query strings stripped'],
  ['GET', '/api/v1/audit/stream', 'Server-Sent Events — the live terminal'],
];

export default function KillswitchDocsPage() {
  return (
    <>
      {/* ── hero ── */}
      <section className="hero hero-compact">
        <div className="hero-grain" />
        <div className="hero-inner">
          <div>
            <span className="eyebrow">Documentation · Flagship</span>
            <h1 className="hero-display" style={{ marginTop: 14 }}>
              <WordReveal text="Killswitch." italicWords={['Killswitch.']} stagger={70} />
            </h1>
            <div style={{ display: 'flex', gap: 12, flexWrap: 'wrap', marginTop: 26 }}>
              <Link href="/killswitch" className="btn btn-accent">
                Launch Killswitch
                <svg width="12" height="12" viewBox="0 0 12 12" aria-hidden="true">
                  <path d="M2 6h7m-2.5-2.5L9 6 6.5 8.5" stroke="currentColor" strokeWidth="1.4" strokeLinecap="round" strokeLinejoin="round" fill="none" />
                </svg>
              </Link>
              <Link href="https://github.com" className="btn btn-outline">View source</Link>
            </div>
          </div>
          <div className="hero-side">
            <p className="lede">
              The privacy panic button. One authenticated session maps your
              digital footprint, revokes app access, files erasure requests,
              and then erases itself — with nothing stored.
            </p>
          </div>
        </div>
      </section>

      {/* ── body: sticky TOC + content ── */}
      <section className="section container">
        <div className="doc-layout">
          <aside className="doc-toc" aria-label="On this page">
            <span className="doc-toc-title">On this page</span>
            {toc.map((t) => (
              <a key={t.id} href={`#${t.id}`}>{t.label}</a>
            ))}
          </aside>

          <div className="doc-content">
            {/* overview */}
            <div className="doc-section" id="overview">
              <h2 className="doc-h2">What it <em>is</em></h2>
              <p className="doc-p">
                Killswitch is a stateless <strong>OAuth janitor</strong>. You connect an
                account once; it discovers where you have profiles, lets you revoke the
                tokens that keep apps connected, files legally-grounded deletion
                requests<Ref n={[1, 2]} />, and checks your address against known
                breaches<Ref n={8} /> — then revokes its own access on command.
              </p>
              <p className="doc-p">
                The defining constraint is in the name of its threat model: <em>who watches
                the watcher?</em> Killswitch answers it structurally. Your OAuth access
                token lives only in server RAM for the life of the session and is never
                written to a database or disk. No refresh token is ever requested. Every
                outbound call the backend makes is narrated into a transparency feed you
                can watch live.<Ref n={10} />
              </p>
              <div className="doc-callout">
                <p className="doc-p">
                  No secret ever reaches the browser. The OAuth client secret, the Have I
                  Been Pwned key, and your access token all stay server-side; the browser
                  holds only an httpOnly session-id cookie.
                </p>
              </div>
            </div>

            {/* capabilities */}
            <div className="doc-section" id="capabilities">
              <h2 className="doc-h2">Five <em>capabilities</em></h2>
              <p className="doc-p">
                Each is a single backend endpoint. The browser calls our API; the API does
                the privileged work and streams back a human-readable line.
              </p>
              <div className="cap-cards">
                {capabilities.map((c) => (
                  <article key={c.idx} className="cap-card">
                    <span className="cap-card-idx">{c.idx}</span>
                    <h3 className="cap-card-title">
                      {c.title}
                      <Ref n={c.refs} />
                    </h3>
                    <p className="cap-card-body">{c.body}</p>
                    <span className="cap-card-ep">
                      <b>{c.endpoint.split(' ')[0]}</b> {c.endpoint.split(' ')[1]}
                    </span>
                  </article>
                ))}
              </div>
            </div>

            {/* architecture */}
            <div className="doc-section" id="architecture">
              <h2 className="doc-h2">Zero-knowledge <em>architecture</em></h2>
              <p className="doc-p">
                Login uses the OAuth 2.0 Authorization Code flow<Ref n={3} /> with
                PKCE<Ref n={4} />, and deliberately omits offline access — so the provider
                issues no refresh token for Killswitch to hold. The short-lived access
                token is dropped into an in-memory session keyed by an opaque id; the
                browser receives that id in a <span className="doc-code">Secure</span>,{' '}
                <span className="doc-code">httpOnly</span> cookie and nothing more.
              </p>
              <ul className="doc-ul">
                <li><b>RAM-only tokens.</b> Flushed on execution, on a short TTL, or on self-destruct. A server breach yields no stored tokens or scraped email lists.</li>
                <li><b>No refresh tokens.</b> Without offline access there is nothing long-lived to leak.<Ref n={3} /></li>
                <li><b>Metadata-only reads.</b> The Gmail scope returns headers, never message bodies or attachments.<Ref n={6} /></li>
                <li><b>Live transparency.</b> Each outbound call is recorded (method, host, path, status) with query strings and tokens stripped, and streamed over SSE.</li>
              </ul>
              <h3 className="doc-h3">The live audit terminal</h3>
              <AuditTerminalMock />
            </div>

            {/* security */}
            <div className="doc-section" id="security">
              <h2 className="doc-h2">Security <em>model</em></h2>
              <ul className="doc-ul">
                <li><b>PKCE + state.</b> Every login carries an S256 challenge and a single-use state value to defeat code interception and CSRF on the OAuth handshake.<Ref n={4} /></li>
                <li><b>CSRF on writes.</b> State-changing routes require an <span className="doc-code">X-KS-CSRF</span> header matched against a server-held token.<Ref n={9} /></li>
                <li><b>Authenticated SMTP only.</b> Erasure mail is sent over an authenticated, SPF/DKIM/DMARC-aligned connection — never a spoofed one. Without credentials it stays a dry-run preview.</li>
                <li><b>Identity binding.</b> Erasure requests are bound to the email you verified at login (via the OpenID UserInfo endpoint<Ref n={7} />), so the tool cannot be aimed at someone else.</li>
                <li><b>Self-destruct.</b> Revokes our own token via RFC 7009<Ref n={5} /> and flushes the session in one call.</li>
              </ul>
            </div>

            {/* api */}
            <div className="doc-section" id="api">
              <h2 className="doc-h2">API <em>reference</em></h2>
              <p className="doc-p">
                All routes are served under <span className="doc-code">/api/v1</span>. POST
                actions require the <span className="doc-code">X-KS-CSRF</span> header.
              </p>
              <table className="doc-table">
                <thead>
                  <tr><th style={{ width: 64 }}>Method</th><th>Path</th><th>Purpose</th></tr>
                </thead>
                <tbody>
                  {apiRows.map(([m, p, d]) => (
                    <tr key={p}>
                      <td><span className="doc-code">{m}</span></td>
                      <td><span className="doc-code">{p}</span></td>
                      <td>{d}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>

            {/* running */}
            <div className="doc-section" id="running">
              <h2 className="doc-h2">Running <em>it</em></h2>
              <p className="doc-p">
                Two processes: the FastAPI backend and the Next.js frontend. The dashboard
                lives at <span className="doc-code">/killswitch</span>.
              </p>
              <pre className="ks-term" style={{ boxShadow: 'none' }}>
                <code className="ks-term-body">{`# backend  (from server/, after: cp .env.example .env)
uvicorn main:app --reload          # http://localhost:8000

# frontend (from the repo root)
npm run dev:web                    # http://localhost:3000`}</code>
              </pre>
              <div className="doc-callout">
                <p className="doc-p">
                  <strong>No Google app handy?</strong> Set{' '}
                  <span className="doc-code">PG_KS_DEMO=true</span> (dev only) and click{' '}
                  <em>Try the demo</em> on the dashboard to run the entire flow with fixture
                  data — scan, revoke, and breach are simulated and erasure stays a dry-run.
                  It can never run in production.
                </p>
              </div>
              <h3 className="doc-h3">Configuration</h3>
              <p className="doc-p">
                Put the application’s own credentials in <span className="doc-code">server/.env</span>{' '}
                (gitignored). Register the redirect URI{' '}
                <span className="doc-code">http://localhost:8000/api/v1/auth/callback</span>,
                enable the Gmail API with the <span className="doc-code">gmail.metadata</span>{' '}
                scope<Ref n={6} />, and add yourself as a test user. Without credentials the
                auth routes return <span className="doc-code">503 not configured</span>;
                without a Have I Been Pwned key, <span className="doc-code">/breach</span>{' '}
                returns 503.
              </p>
            </div>

            {/* references */}
            <div className="doc-section" id="references">
              <h2 className="doc-h2">References</h2>
              <ol className="ref-list">
                {references.map((r, i) => (
                  <li key={r.href} id={`ref-${i + 1}`}>
                    <a href={r.href} target="_blank" rel="noreferrer">{r.title}</a>
                    {' '}
                    <span className="ref-src">— {r.src}</span>
                  </li>
                ))}
              </ol>
            </div>
          </div>
        </div>
      </section>

      {/* ── CTA ── */}
      <section className="cta-banner">
        <h2 className="cta-banner-headline">
          <WordReveal text="Pull the switch." italicWords={['switch.']} stagger={70} />
        </h2>
        <p className="cta-banner-sub">
          Connect once, see your footprint, revoke and erase — then watch the
          session erase itself.
        </p>
        <Link href="/killswitch" className="btn btn-accent">Launch Killswitch</Link>
      </section>
    </>
  );
}
