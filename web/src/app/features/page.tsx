import type { Metadata } from 'next';
import Link from 'next/link';
import WordReveal from '@/components/site/WordReveal';
import ScrollReveal from '@/components/site/ScrollReveal';

export const metadata: Metadata = {
  title: 'Features — Privacy Ghost',
  description:
    'A deep dive on the three things Privacy Ghost does: local Wi-Fi audit, GDPR/CCPA broker deletion, and a reversible kill switch.',
};

const features = [
  {
    id: 'scan',
    label: 'Feature 01',
    title: 'Local Wi-Fi audit',
    blurb:
      'A guided scan of the network you are currently sitting on. Identifies devices, flags open ports, checks for default credentials on routers and NAS units, and writes a plain-English report.',
    bullets: [
      'Runs entirely on your machine (Nmap under the hood).',
      'Does not push the result anywhere — yours to keep, share, or destroy.',
      'Includes a recurring-scan mode for the paranoid (and the careful).',
      'Recognizes consumer router vendors and warns on known firmware issues.',
    ],
    code:
      '$ pg scan --network home\n  ✓ 14 devices online\n  ⚠ 1 unrecognized device at 10.0.0.42\n  ⚠ NAS-01: default admin credentials detected\n  ✓ Router firmware up to date (Asus, 3.0.0.6.102_38362)',
  },
  {
    id: 'broker',
    label: 'Feature 02',
    title: 'GDPR / CCPA broker deletion',
    blurb:
      'Assembles a legally-grounded deletion letter for every broker in the catalog, sends it from your own email, and tracks every response — including the rejections you can appeal.',
    bullets: [
      'GDPR Article 17 and CCPA §1798.105 letter templates, jurisdiction-aware.',
      '25 verified broker contacts in the public catalog (and counting).',
      'Verification-gate workflow before any live mail leaves your machine.',
      'Receipt ledger you can export to PDF for legal or insurance records.',
    ],
    code:
      '$ pg delete --broker spotify\n  → drafting Article 17 letter ...\n  → verifying contact: privacy@spotify.com ... ok\n  → DRY-RUN: .eml written to dryrun_outbox/spotify-2026-06-01.eml\n  Send live? rerun with --live --confirm',
  },
  {
    id: 'killswitch',
    label: 'Feature 03',
    title: 'Kill switch',
    blurb:
      'A single operator command that revokes outbound capability, freezes the queue, prints a chain-of-custody receipt, and rolls back any in-flight transitions.',
    bullets: [
      'One command on the CLI, one button in the UI — both audited.',
      'Reversible: rearming requires the same two-gate confirmation as a live send.',
      'Writes a signed receipt before locking the queue so you have proof.',
      'Survives a crash: the lock file lives on disk, not in memory.',
    ],
    code:
      '$ pg kill\n  ⚠ confirm kill switch? type the word HALT:\n  > HALT\n  → outbound mail revoked\n  → queue frozen (4 requests held)\n  → receipt: ks-2026-06-01-1428.json (sha256: 4a91...)',
  },
];

export default function FeaturesPage() {
  return (
    <>
      <section className="hero hero-compact">
        <div className="hero-grain" />
        <div className="hero-inner">
          <div>
            <span className="eyebrow">Features</span>
            <h1 className="hero-display" style={{ marginTop: 14 }}>
              <WordReveal text="Three jobs." stagger={70} /><br />
              <WordReveal text="Done locally." italicWords={["locally."]} stagger={70} delay={140} />
            </h1>
          </div>
          <div className="hero-side">
            <p className="lede">
              Read the network you’re on. Send the letters the law lets
              you send. Kill the whole thing in one keystroke if you need
              to. That’s the suite.
            </p>
            <Link href="/#download" className="btn btn-accent" style={{ alignSelf: 'flex-start' }}>
              Get Privacy Ghost
              <svg width="12" height="12" viewBox="0 0 12 12" aria-hidden="true">
                <path d="M6 1v8m-3-3l3 3 3-3" stroke="currentColor" strokeWidth="1.4" strokeLinecap="round" strokeLinejoin="round" fill="none" />
              </svg>
            </Link>
          </div>
        </div>
      </section>

      {features.map((f, i) => (
        <section
          key={f.id}
          id={f.id}
          className="section container hairline-top"
        >
          <div className="section-head">
            <span className="eyebrow">{f.label}</span>
            <ScrollReveal>
              <h2 className="headline">
                <WordReveal text={f.title} stagger={55} italicWords={f.title.split(' ').slice(-1)} />
              </h2>
            </ScrollReveal>
          </div>
          <div className="about-row" style={{ alignItems: 'start' }}>
            <ScrollReveal>
              <p className="body-prose">{f.blurb}</p>
              <ul className="tier-list" style={{ marginTop: 24 }}>
                {f.bullets.map((b) => <li key={b}>{b}</li>)}
              </ul>
            </ScrollReveal>
            <ScrollReveal delay={120}>
              <pre style={{
                fontFamily: 'var(--mono)',
                fontSize: 13,
                lineHeight: 1.7,
                background: 'var(--bg-elevated)',
                border: '1px solid var(--hair)',
                borderRadius: 6,
                padding: '22px 24px',
                color: 'var(--fg-soft)',
                overflowX: 'auto',
              }}>{f.code}</pre>
              <div style={{ display: 'flex', gap: 12, marginTop: 20, flexWrap: 'wrap' }}>
                <Link href={`/blog`} className="btn btn-outline">Read the walkthrough</Link>
                {i === 1 && <Link href="/cases" className="btn btn-ghost">See it in a case</Link>}
              </div>
            </ScrollReveal>
          </div>
        </section>
      ))}

      <section className="cta-banner">
        <h2 className="cta-banner-headline">
          <WordReveal text="Try the audit." italicWords={["audit."]} stagger={70} />
        </h2>
        <p className="cta-banner-sub">
          The local Wi-Fi scan is free, no account, no telemetry. Start
          there. See what your network is telling the world.
        </p>
        <Link href="/#download" className="btn btn-accent">
          Download Privacy Ghost
        </Link>
      </section>
    </>
  );
}
