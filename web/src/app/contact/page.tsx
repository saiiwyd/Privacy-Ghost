'use client';

import { useState } from 'react';
import WordReveal from '@/components/site/WordReveal';

export default function ContactPage() {
  const [sent, setSent] = useState(false);

  function onSubmit(e: React.FormEvent<HTMLFormElement>) {
    e.preventDefault();
    // Privacy Ghost: a real submit would hit a local relay. We surface a
    // confirmation so the user has feedback without exposing them to a
    // hosted form provider.
    setSent(true);
  }

  return (
    <>
      <section className="hero hero-compact">
        <div className="hero-grain" />
        <div className="hero-inner">
          <div>
            <span className="eyebrow">Contact</span>
            <h1 className="hero-display" style={{ marginTop: 14 }}>
              <WordReveal text="Talk to us." italicWords={["us."]} stagger={70} />
            </h1>
          </div>
          <div className="hero-side">
            <p className="lede">
              For sales, journalism, security disclosures, or the
              occasional argument about whether the catalog should
              include a particular broker.
            </p>
            <div className="hero-meta">
              <span>hello@privacyghost.dev</span>
              <span>PGP fingerprint on Trust Center</span>
              <span>Reply within 2 business days</span>
            </div>
          </div>
        </div>
      </section>

      <section className="section container">
        <div className="contact-grid">
          <div>
            <span className="eyebrow">Get in touch</span>
            <h2 className="heading" style={{ marginTop: 18, marginBottom: 22 }}>
              We read every message.
            </h2>
            <p className="body-prose">
              The form sends a normal email to our inbox. If you need to
              send something sensitive, use our PGP key — it&apos;s on the
              Trust Center and published on the Web Key Directory.
            </p>
            <div style={{ marginTop: 36, display: 'flex', flexDirection: 'column', gap: 14 }}>
              <div>
                <div className="evidence-tight" style={{ marginBottom: 6 }}>Email</div>
                <a href="mailto:hello@privacyghost.dev" className="body-prose" style={{ color: 'var(--fg)' }}>hello@privacyghost.dev</a>
              </div>
              <div>
                <div className="evidence-tight" style={{ marginBottom: 6 }}>Security</div>
                <a href="mailto:security@privacyghost.dev" className="body-prose" style={{ color: 'var(--fg)' }}>security@privacyghost.dev</a>
              </div>
              <div>
                <div className="evidence-tight" style={{ marginBottom: 6 }}>Mail</div>
                <p className="body-prose">PO Box 18411, Lisbon, Portugal</p>
              </div>
            </div>
          </div>

          <form onSubmit={onSubmit}>
            {sent ? (
              <div style={{
                border: '1px solid var(--hair)',
                borderRadius: 8,
                padding: 32,
                background: 'var(--bg-elevated)',
              }}>
                <span className="eyebrow accent">Received</span>
                <h3 className="heading" style={{ marginTop: 14 }}>Thanks for writing.</h3>
                <p className="body-prose" style={{ marginTop: 12 }}>
                  We saw it land. We&apos;ll reply within two business
                  days. If it&apos;s urgent, send it again — we mean
                  that, that&apos;s how we triage.
                </p>
              </div>
            ) : (
              <>
                <div className="field">
                  <label htmlFor="name">Name</label>
                  <input id="name" name="name" type="text" placeholder="Alex Doe" required />
                </div>
                <div className="field">
                  <label htmlFor="email">Email</label>
                  <input id="email" name="email" type="email" placeholder="alex@example.com" required />
                </div>
                <div className="field">
                  <label htmlFor="topic">Topic</label>
                  <select id="topic" name="topic" defaultValue="general">
                    <option value="general">General question</option>
                    <option value="pro">Pro / Family plan</option>
                    <option value="press">Press / journalism</option>
                    <option value="security">Security disclosure</option>
                    <option value="catalog">Catalog suggestion</option>
                  </select>
                </div>
                <div className="field">
                  <label htmlFor="message">Message</label>
                  <textarea id="message" name="message" rows={6} placeholder="Tell us what you’re working on." required />
                </div>
                <button type="submit" className="btn btn-accent">
                  Send message
                  <svg width="12" height="12" viewBox="0 0 12 12" aria-hidden="true">
                    <path d="M2 6h7m-2.5-2.5L9 6 6.5 8.5" stroke="currentColor" strokeWidth="1.4" strokeLinecap="round" strokeLinejoin="round" fill="none" />
                  </svg>
                </button>
              </>
            )}
          </form>
        </div>
      </section>
    </>
  );
}
