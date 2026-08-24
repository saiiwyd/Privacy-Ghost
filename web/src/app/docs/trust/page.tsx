import type { Metadata } from 'next';
import Link from 'next/link';
import WordReveal from '@/components/site/WordReveal';

export const metadata: Metadata = {
  title: 'Trust center — Privacy Ghost',
  description:
    'Threat model, signing keys, audit cadence, and how to verify a release before you run it.',
};

const facts = [
  { k: 'Codebase', v: 'MIT licensed, public GitHub' },
  { k: 'Catalog license', v: 'CC BY-SA 4.0' },
  { k: 'Audit cadence', v: 'Quarterly external review' },
  { k: 'Threat model', v: 'Published in docs/THREAT_MODEL.md' },
  { k: 'Release signing', v: 'minisign + sigstore' },
  { k: 'Dependency policy', v: 'No new dep without a justification PR' },
  { k: 'Phone-home count', v: '0' },
  { k: 'Telemetry default', v: 'Off, with no toggle in the app' },
];

export default function TrustCenterPage() {
  return (
    <>
      <section className="hero hero-compact">
        <div className="hero-grain" />
        <div className="hero-inner">
          <div>
            <span className="eyebrow">Trust center</span>
            <h1 className="hero-display" style={{ marginTop: 14 }}>
              <WordReveal text="Trust" italicWords={["Trust"]} stagger={70} /><br />
              <WordReveal text="center." stagger={70} delay={140} />
            </h1>
          </div>
          <div className="hero-side">
            <p className="lede">
              Where to find the threat model, the signing keys, and the
              audit reports. If a claim in the marketing disagrees with
              what is here, what is here wins.
            </p>
          </div>
        </div>
      </section>

      <section className="section container">
        <div className="section-head">
          <span className="eyebrow">Quick facts</span>
          <h2 className="headline">
            <WordReveal text="The short list." italicWords={["list."]} stagger={55} />
          </h2>
        </div>

        <div style={{ borderTop: '1px solid var(--hair)' }}>
          {facts.map((f) => (
            <div
              key={f.k}
              style={{
                display: 'grid',
                gridTemplateColumns: '220px 1fr',
                gap: 24,
                padding: '18px 12px',
                borderBottom: '1px solid var(--hair)',
              }}
            >
              <span className="evidence-tight">{f.k}</span>
              <span className="body-prose" style={{ fontSize: 16 }}>{f.v}</span>
            </div>
          ))}
        </div>
      </section>

      <section className="section container hairline-top">
        <div className="about-row">
          <div>
            <span className="eyebrow">Verify a release</span>
            <h2 className="heading" style={{ marginTop: 18, marginBottom: 18 }}>
              Don&apos;t trust the binary. Trust the signature.
            </h2>
            <p className="body-prose">
              Every release is signed by two keys: an automation key held
              by our CI, and a human key held by the lead maintainer. The
              public halves are below and also published on the project
              README.
            </p>
          </div>
          <div>
            <pre style={{
              fontFamily: 'var(--mono)',
              fontSize: 13,
              lineHeight: 1.7,
              background: 'var(--bg-elevated)',
              border: '1px solid var(--hair)',
              borderRadius: 6,
              padding: 22,
              color: 'var(--fg-soft)',
              overflowX: 'auto',
            }}>{`# verify
$ minisign -V -p privacy-ghost.pub \\
    -m privacy-ghost-0.1.0.tar.gz

Signature and comment signature verified
Trusted comment: pg-release@0.1.0 built 2026-04-12`}</pre>
          </div>
        </div>
      </section>

      <section className="cta-banner">
        <h2 className="cta-banner-headline">
          <WordReveal text="Read the source." italicWords={["source."]} stagger={70} />
        </h2>
        <p className="cta-banner-sub">
          The threat model is in the repo. The catalog is in the repo. The
          agent is in the repo. Nothing important lives anywhere else.
        </p>
        <Link href="https://github.com" className="btn btn-accent">Open on GitHub</Link>
      </section>
    </>
  );
}
