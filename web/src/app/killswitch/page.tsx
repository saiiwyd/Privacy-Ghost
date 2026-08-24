'use client';

/**
 * Killswitch dashboard.
 *
 * Transparency: This page holds NO secrets. It knows only the backend's base
 * URL and talks exclusively to our own API. The OAuth client secret, the HIBP
 * key, and the user's access token all live server-side — the browser only ever
 * carries an httpOnly session-id cookie. Every privileged action below is a
 * call to the backend, which performs the third-party request and streams a
 * human-readable audit line back into the terminal.
 */

import { useCallback, useEffect, useRef, useState } from 'react';

// A URL, not a secret. Never put API keys/tokens in the frontend.
const API_BASE = process.env.NEXT_PUBLIC_API_BASE ?? 'http://localhost:8000';

interface SessionInfo {
  provider: string;
  email: string;
  scopes: string[];
  created_at: string;
  expires_at: string;
  scan_count: number;
  csrf_token: string;
}
interface IdentifiedApp { service: string; sender_domain: string; matched_keyword: string; evidence_subject: string }
interface Breach { name: string; domain: string; breach_date: string; pwn_count: number }
interface RevokeResult { label: string; revoked: boolean; detail: string | null }

async function api<T>(path: string, csrf: string, method: 'GET' | 'POST' = 'GET', body?: unknown): Promise<T> {
  const headers: Record<string, string> = {};
  if (body !== undefined) headers['Content-Type'] = 'application/json';
  if (method === 'POST') headers['X-KS-CSRF'] = csrf;
  const res = await fetch(`${API_BASE}${path}`, {
    method,
    credentials: 'include', // send the httpOnly session cookie
    headers,
    body: body !== undefined ? JSON.stringify(body) : undefined,
  });
  const text = await res.text();
  const data: unknown = text ? JSON.parse(text) : null;
  if (!res.ok) {
    const detail =
      data && typeof data === 'object' && 'detail' in data
        ? String((data as { detail: unknown }).detail)
        : `HTTP ${res.status}`;
    throw new Error(detail);
  }
  return data as T;
}

export default function KillswitchPage() {
  const [session, setSession] = useState<SessionInfo | null>(null);
  const [apps, setApps] = useState<IdentifiedApp[]>([]);
  const [breaches, setBreaches] = useState<Breach[] | null>(null);
  const [revokeResults, setRevokeResults] = useState<RevokeResult[] | null>(null);
  const [erasePreview, setErasePreview] = useState<string>('');
  const [error, setError] = useState<string>('');
  const [busy, setBusy] = useState<string>('');
  const [audit, setAudit] = useState<string[]>([]);
  const [demoAvailable, setDemoAvailable] = useState(false);
  const esRef = useRef<EventSource | null>(null);
  const termRef = useRef<HTMLDivElement | null>(null);

  const startStream = useCallback(() => {
    if (esRef.current) return;
    const es = new EventSource(`${API_BASE}/api/v1/audit/stream`, { withCredentials: true });
    es.onmessage = (ev: MessageEvent<string>) => {
      try {
        const entry = JSON.parse(ev.data) as { text?: string };
        if (entry.text) setAudit((prev) => [...prev, entry.text as string]);
      } catch {
        /* keep-alive / non-JSON frame */
      }
    };
    esRef.current = es;
  }, []);

  const loadSession = useCallback(async () => {
    try {
      const s = await api<SessionInfo>('/api/v1/session', '');
      setSession(s);
      startStream();
    } catch {
      setSession(null);
    }
  }, [startStream]);

  useEffect(() => {
    void loadSession();
    if (typeof window !== 'undefined' && window.location.search) {
      window.history.replaceState({}, '', '/killswitch'); // drop ?connected=1
    }
    return () => {
      esRef.current?.close();
      esRef.current = null;
    };
  }, [loadSession]);

  useEffect(() => {
    // Public config — is the dev-only demo login available?
    fetch(`${API_BASE}/api/v1/config`)
      .then((r) => r.json())
      .then((c: { demo_enabled?: boolean }) => setDemoAvailable(!!c.demo_enabled))
      .catch(() => setDemoAvailable(false));
  }, []);

  useEffect(() => {
    termRef.current?.scrollTo({ top: termRef.current.scrollHeight, behavior: 'smooth' });
  }, [audit]);

  const csrf = session?.csrf_token ?? '';

  function act(label: string, fn: () => Promise<void>) {
    return async () => {
      setError('');
      setBusy(label);
      try {
        await fn();
      } catch (e) {
        setError(e instanceof Error ? e.message : String(e));
      } finally {
        setBusy('');
      }
    };
  }

  const connect = () => {
    window.location.href = `${API_BASE}/api/v1/auth/login?provider=google`;
  };
  const demoLogin = () => {
    window.location.href = `${API_BASE}/api/v1/auth/demo`;
  };
  const scan = act('scan', async () => {
    const r = await api<{ identified_apps: IdentifiedApp[] }>('/api/v1/scan/mail', csrf, 'POST');
    setApps(r.identified_apps);
  });
  const revokeSelf = act('revoke', async () => {
    const r = await api<{ results: RevokeResult[] }>('/api/v1/janitor/revoke', csrf, 'POST', { include_self: true });
    setRevokeResults(r.results);
  });
  const breachCheck = act('breach', async () => {
    const r = await api<{ breaches: Breach[] }>('/api/v1/breach', csrf, 'POST');
    setBreaches(r.breaches);
  });
  const selfDestruct = act('destruct', async () => {
    await api('/api/v1/auth/self-destruct', csrf, 'POST');
    esRef.current?.close();
    esRef.current = null;
    setSession(null);
    setApps([]);
    setBreaches(null);
    setRevokeResults(null);
    setErasePreview('');
  });
  async function erase(slug: string) {
    setError('');
    setBusy(`erase:${slug}`);
    try {
      const r = await api<{ preview?: string; mode: string; recipient: string }>(
        '/api/v1/janitor/erase', csrf, 'POST', { service_slug: slug },
      );
      setErasePreview(r.preview ?? `${r.mode} → ${r.recipient}`);
    } catch (e) {
      setError(e instanceof Error ? e.message : String(e));
    } finally {
      setBusy('');
    }
  }

  // classify a live-audit line for terminal coloring
  const renderTermLine = (line: string, last: boolean) => {
    const isCall = /^(GET|POST|PUT|DELETE|PATCH)\s/.test(line);
    const isOk = /\b(complete|completed|destroyed|authenticated|identified|no breach)/i.test(line);
    const k = isCall ? 't-meta' : isOk ? 't-ok' : 't-prompt';
    const text = isCall ? `  ${line}` : `› ${line}`;
    return (
      <div className={k}>
        {text}
        {last ? <span className="ks-caret" /> : null}
      </div>
    );
  };

  return (
    <>
      <section className="container" style={{ paddingTop: 'clamp(100px, 13vh, 150px)', paddingBottom: 28 }}>
        <span className="eyebrow">Killswitch · OAuth Janitor</span>
        <h1 className="headline" style={{ marginTop: 14, marginBottom: 16 }}>
          Kill<em>switch.</em>
        </h1>
        <p className="lede" style={{ maxWidth: '60ch' }}>
          The privacy panic button. No secrets live in this page — every action calls the
          backend, which holds the keys and tokens and streams what it did into the terminal.
        </p>
      </section>

      <section className="container" style={{ paddingBottom: 'clamp(60px, 10vh, 120px)' }}>
        {error && <div className="ksapp-error ks-rise" role="alert" style={{ marginBottom: 20 }}>{error}</div>}

        {!session ? (
          <div className="ksapp-panel ks-rise" style={{ maxWidth: 540 }}>
            <div className="ksapp-panel-head">
              <span className="ksapp-panel-title" style={{ color: 'var(--fg)' }}>Connect an account</span>
            </div>
            <p className="body-prose" style={{ fontSize: 15, marginBottom: 20 }}>
              Starts the Google OAuth consent flow on the backend — Authorization Code with
              PKCE, metadata-only inbox scope. Requires Google credentials configured
              server-side, or the backend returns <code className="doc-code">503 not configured</code>.
            </p>
            <div className="ksapp-actions">
              <button onClick={connect} className="btn btn-accent">
                Connect Google
                <svg width="12" height="12" viewBox="0 0 12 12" aria-hidden="true">
                  <path d="M2 6h7m-2.5-2.5L9 6 6.5 8.5" stroke="currentColor" strokeWidth="1.4" strokeLinecap="round" strokeLinejoin="round" fill="none" />
                </svg>
              </button>
              {demoAvailable && (
                <button onClick={demoLogin} className="btn btn-outline">
                  Try the demo
                </button>
              )}
            </div>
            {demoAvailable && (
              <p className="evidence" style={{ marginTop: 14 }}>
                Demo mode: a simulated identity with fixture data — no real Google account, no mail sent.
              </p>
            )}
          </div>
        ) : (
          <div className="ksapp-grid">
            {/* ── left: status + actions + results ── */}
            <div>
              <div className="ksapp-panel ks-rise" style={{ animationDelay: '0.04s' }}>
                <div className="ksapp-panel-head">
                  <span className="ksapp-status">
                    <span className="ksapp-dot" aria-hidden="true" />
                    <span className="ksapp-panel-title" style={{ color: 'var(--fg)' }}>Connected</span>
                  </span>
                  {session.provider === 'demo' ? (
                    <span
                      className="ksapp-badge"
                      style={{ color: 'var(--warm)', borderColor: 'rgba(224,137,74,0.32)', background: 'rgba(224,137,74,0.12)' }}
                    >
                      demo
                    </span>
                  ) : (
                    <span className="ksapp-badge">{session.provider}</span>
                  )}
                </div>
                <dl className="ksapp-dl">
                  <dt>Identity</dt><dd>{session.email || '(no email scope)'}</dd>
                  <dt>Scopes</dt><dd>{session.scopes.join(', ')}</dd>
                  <dt>Expires</dt><dd>{new Date(session.expires_at).toLocaleTimeString()}</dd>
                </dl>
                <div className="ksapp-actions" style={{ marginTop: 20 }}>
                  <button className="btn btn-accent btn-sm" disabled={!!busy} onClick={scan}>
                    {busy === 'scan' ? 'Scanning…' : 'Scan inbox'}
                  </button>
                  <button className="btn btn-outline btn-sm" disabled={!!busy} onClick={revokeSelf}>
                    {busy === 'revoke' ? 'Revoking…' : 'Revoke our token'}
                  </button>
                  <button className="btn btn-outline btn-sm" disabled={!!busy} onClick={breachCheck}>
                    {busy === 'breach' ? 'Checking…' : 'Breach check'}
                  </button>
                  <button className="btn btn-danger btn-sm" disabled={!!busy} onClick={selfDestruct}>
                    Self-destruct
                  </button>
                </div>
              </div>

              {apps.length > 0 && (
                <div className="ksapp-panel ks-rise">
                  <div className="ksapp-panel-head">
                    <span className="ksapp-panel-title">Identified apps</span>
                    <span className="ksapp-badge">{apps.length}</span>
                  </div>
                  {apps.map((a) => (
                    <div className="ksapp-app" key={a.service}>
                      <div>
                        <span className="ksapp-app-name">{a.service}</span>{' '}
                        <span className="ksapp-app-sub">· {a.sender_domain}</span>
                        <span className="ksapp-app-evi">“{a.evidence_subject}”</span>
                      </div>
                      <button className="btn btn-outline btn-sm" disabled={!!busy} onClick={() => erase(a.service)}>
                        {busy === `erase:${a.service}` ? '…' : 'Erase'}
                      </button>
                    </div>
                  ))}
                </div>
              )}

              {erasePreview && (
                <div className="ksapp-panel ks-rise">
                  <div className="ksapp-panel-head">
                    <span className="ksapp-panel-title">Erasure request · dry-run preview</span>
                  </div>
                  <pre className="ks-term" style={{ boxShadow: 'none' }}>
                    <code className="ks-term-body" style={{ whiteSpace: 'pre-wrap' }}>{erasePreview}</code>
                  </pre>
                </div>
              )}

              {revokeResults && (
                <div className="ksapp-panel ks-rise">
                  <div className="ksapp-panel-head">
                    <span className="ksapp-panel-title">Revocation</span>
                    <span className="ksapp-badge">{revokeResults.filter((r) => r.revoked).length}/{revokeResults.length}</span>
                  </div>
                  {revokeResults.map((r) => (
                    <div className="ksapp-app" key={r.label}>
                      <span className="ksapp-app-name">
                        <span style={{ color: r.revoked ? 'var(--accent)' : 'var(--danger)' }}>{r.revoked ? '✓' : '✗'}</span> {r.label}
                      </span>
                      {r.detail ? <span className="ksapp-app-sub">{r.detail}</span> : null}
                    </div>
                  ))}
                </div>
              )}

              {breaches && (
                <div className="ksapp-panel ks-rise">
                  <div className="ksapp-panel-head">
                    <span className="ksapp-panel-title">Breach audit</span>
                    <span className="ksapp-badge">{breaches.length}</span>
                  </div>
                  {breaches.length === 0 ? (
                    <p className="body-prose" style={{ fontSize: 14, color: 'var(--accent)', margin: 0 }}>
                      No breaches found for this email. 🎉
                    </p>
                  ) : (
                    breaches.map((b) => (
                      <div className="ksapp-app" key={b.name}>
                        <div>
                          <span className="ksapp-app-name">{b.name}</span>
                          <span className="ksapp-app-evi">
                            {b.domain} · {b.breach_date} · {b.pwn_count.toLocaleString()} accounts
                          </span>
                        </div>
                      </div>
                    ))
                  )}
                </div>
              )}
            </div>

            {/* ── right: sticky live terminal ── */}
            <div className="ksapp-side">
              <div className="ksapp-panel ks-rise" style={{ padding: 18, animationDelay: '0.08s' }}>
                <div className="ksapp-panel-head">
                  <span className="ksapp-status">
                    <span className="ksapp-dot" aria-hidden="true" />
                    <span className="ksapp-panel-title" style={{ color: 'var(--fg)' }}>Live audit</span>
                  </span>
                  <span className="ksapp-badge">stream</span>
                </div>
                <div ref={termRef} className="ks-term ksapp-term">
                  <div className="ks-term-body">
                    {audit.length === 0 ? (
                      <span className="ksapp-empty">
                        // waiting for backend activity…<span className="ks-caret" />
                      </span>
                    ) : (
                      audit.map((line, i) => (
                        <div key={i}>{renderTermLine(line, i === audit.length - 1)}</div>
                      ))
                    )}
                  </div>
                </div>
              </div>
            </div>
          </div>
        )}
      </section>
    </>
  );
}
