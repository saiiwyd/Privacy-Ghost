'use client';

/**
 * Animated preview of the Killswitch live audit terminal — the human-readable
 * narration the real /api/v1/audit/stream feed emits. Lines stream in with a
 * blinking caret and loop. Decorative only; respects prefers-reduced-motion.
 */

import { useEffect, useState } from 'react';

const lines: { k: 'p' | 'm' | 'ok'; t: string }[] = [
  { k: 'p', t: '› Exchanging authorization code for access token' },
  { k: 'm', t: '  POST oauth2.googleapis.com/token → 200' },
  { k: 'p', t: '› Scanning inbox metadata (headers only)' },
  { k: 'm', t: '  GET gmail.googleapis.com/v1/users/me/messages → 200' },
  { k: 'ok', t: '› Scan complete: 7 apps identified' },
  { k: 'p', t: '› Revoking target OAuth token: figma' },
  { k: 'm', t: '  POST oauth2.googleapis.com/revoke → 200' },
  { k: 'p', t: '› Self-destruct: revoking our own access token' },
  { k: 'ok', t: '› destroyed · session flushed' },
];

const cls = (k: 'p' | 'm' | 'ok') => (k === 'm' ? 't-meta' : k === 'ok' ? 't-ok' : 't-prompt');

export default function AuditTerminalMock() {
  // n counts up past the line total, holds, then resets — giving a loop with
  // a short pause on the final frame.
  const [n, setN] = useState(0);

  useEffect(() => {
    const reduce = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
    if (reduce) {
      setN(lines.length);
      return;
    }
    const id = window.setInterval(() => {
      setN((prev) => (prev > lines.length + 2 ? 0 : prev + 1));
    }, 680);
    return () => window.clearInterval(id);
  }, []);

  const visible = Math.min(n, lines.length);
  const shown = lines.slice(0, visible);

  return (
    <div className="ks-term" role="img" aria-label="Live audit terminal preview">
      <div className="ks-term-bar" aria-hidden="true">
        <span className="ks-term-dot" />
        <span className="ks-term-dot" />
        <span className="ks-term-dot" />
      </div>
      <div className="ks-term-body" style={{ minHeight: `${lines.length * 1.95}em` }}>
        {shown.map((l, i) => (
          <div key={i} className={cls(l.k)}>
            {l.t}
            {i === shown.length - 1 ? <span className="ks-caret" /> : null}
          </div>
        ))}
        {shown.length === 0 ? <span className="ks-caret" /> : null}
      </div>
    </div>
  );
}
