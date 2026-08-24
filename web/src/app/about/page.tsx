import type { Metadata } from 'next';
import Link from 'next/link';
import Image from 'next/image';
import WordReveal from '@/components/site/WordReveal';
import ScrollReveal from '@/components/site/ScrollReveal';
import DragonGlyph from '@/components/site/DragonGlyph';
import HeroLetterStack from '@/components/site/HeroLetterStack';
// (Image is still used in the codesaurus credit section further down.)

export const metadata: Metadata = {
  title: 'About — Privacy Ghost',
  description:
    'Why Privacy Ghost is built local-first, who is on the project, and what we will and won’t do with your data.',
};

const principles = [
  {
    num: '01',
    title: 'Local before remote',
    body: "If a job can be done on your machine, it is. The server exists for the few coordination tasks that genuinely need a network — never for processing your secrets.",
  },
  {
    num: '02',
    title: 'Evidence over claims',
    body: "Every broker letter, every audit, every state change leaves a signed receipt. If we ever have to prove something happened, we want the paper trail to do the talking.",
  },
  {
    num: '03',
    title: 'Dry-run by default',
    body: "No outbound mail. No live writes. No surprises. The first time anything leaves your machine, you click through two explicit gates.",
  },
  {
    num: '04',
    title: 'Public threat model',
    body: 'The threat model is in the repo. If a piece of marketing disagrees with the threat model, the marketing is wrong and we fix it.',
  },
];

export default function AboutPage() {
  return (
    <>
      <section className="hero hero-compact">
        <div className="hero-grain" />
        <div className="hero-inner">
          <div className="hero-side" style={{ maxWidth: 'none' }}>
            <span className="eyebrow">About Privacy Ghost</span>
            <h1 className="hero-display" style={{ marginTop: 4 }}>
              <WordReveal text="A privacy" stagger={70} /><br />
              <WordReveal text="tool for the" italicWords={["the"]} stagger={70} delay={120} /><br />
              <WordReveal text="citizen." italicWords={["citizen."]} stagger={70} delay={240} />
            </h1>
            <p className="lede" style={{ maxWidth: 460 }}>
              We build for the person whose name is in the broker index,
              not the analyst staring at the broker&apos;s admin panel.
            </p>
            <div className="hero-meta" style={{ marginTop: 8 }}>
              <span>Founded 2025 · MIT licensed · Built in the open</span>
            </div>
          </div>

          <div className="hero-figure">
            <HeroLetterStack />
          </div>
        </div>
      </section>

      <section className="section container">
        <div className="about-row">
          <ScrollReveal>
            <span className="eyebrow">Why this exists</span>
            <h2 className="heading" style={{ marginTop: 18 }}>
              <WordReveal
                text="A right you have to ask for isn’t much of a right."
                italicWords={["right.", "right"]}
                stagger={55}
              />
            </h2>
          </ScrollReveal>
          <ScrollReveal delay={120}>
            <p className="body-prose">
              Article 17 of the GDPR gives you the right to be deleted from a
              data broker’s files. §1798.105 of California’s CCPA gives you
              the same. Both are real. Neither is automatic. The form is
              buried, the legal language is intimidating, the broker’s reply
              window is hostile, and most people give up halfway through.
            </p>
            <p className="body-prose" style={{ marginTop: 14 }}>
              Privacy Ghost exists so the cost of exercising those rights
              drops to roughly the cost of clicking a button — without you
              having to hand a copy of your identity to a third party who
              then becomes another broker.
            </p>
          </ScrollReveal>
        </div>
      </section>

      <section className="section container hairline-top" id="principles">
        <div className="section-head">
          <span className="eyebrow">Principles</span>
          <ScrollReveal>
            <h2 className="headline">
              <WordReveal text="Four lines we won’t cross." italicWords={["cross."]} stagger={55} />
            </h2>
          </ScrollReveal>
        </div>
        <div className="pillars">
          {principles.map((p) => (
            <ScrollReveal key={p.num}>
              <article className="pillar">
                <span className="pillar-num">{p.num}</span>
                <h3 className="pillar-title">{p.title}</h3>
                <p className="pillar-body">{p.body}</p>
              </article>
            </ScrollReveal>
          ))}
        </div>
      </section>

      <section className="section container hairline-top" id="team">
        <div className="section-head">
          <span className="eyebrow">Team</span>
          <ScrollReveal>
            <h2 className="headline">
              <WordReveal text="A small bench. Mixed disciplines." italicWords={["bench."]} stagger={55} />
            </h2>
          </ScrollReveal>
        </div>
        <div className="about-row">
          <ScrollReveal>
            <p className="body-prose">
              Privacy Ghost is built by a handful of engineers, a paralegal
              who has read more deletion letters than is healthy, and a
              security auditor who reviews the catalog every quarter. We
              keep the headcount small because the surface area we accept
              responsibility for is small.
            </p>
          </ScrollReveal>
          <ScrollReveal delay={100}>
            <p className="body-prose">
              We don&apos;t take VC. The project is supported by Pro plan
              subscriptions and a small annual donation pool. If you want
              to read who has signed off on a given build, every release
              is signed and the keys live in the public Trust Center.
            </p>
            <Link href="/docs/trust" className="btn btn-outline" style={{ marginTop: 24 }}>
              Visit the trust center
            </Link>
          </ScrollReveal>
        </div>
      </section>

      <section className="container">
        <div className="builtby">
          <div className="builtby-stage" aria-hidden="false">
            <div className="builtby-glow" aria-hidden="true" />
            <DragonGlyph className="dragon dragon-1" />
            <DragonGlyph className="dragon dragon-2" flip />
            <DragonGlyph className="dragon dragon-3" flip />
            <DragonGlyph className="dragon dragon-4" />
            <DragonGlyph className="dragon dragon-5" flip />
            <Image
              src="/codesaurus-logo-clean.png"
              alt="codesaurus"
              width={560}
              height={196}
              className="builtby-logo"
              priority={false}
            />
          </div>
          <div>
            <span className="eyebrow">A codesaurus project</span>
            <h2 className="heading" style={{ marginTop: 18, marginBottom: 18 }}>
              Privacy Ghost is built by{' '}
              <em style={{ fontStyle: 'italic', color: 'var(--accent)' }}>
                codesaurus
              </em>.
            </h2>
            <p className="body-prose">
              codesaurus is the small studio that maintains the codebase,
              audits the catalog, and signs the releases. We build other
              things too, but Privacy Ghost is the one we put our name on
              when someone asks what we believe.
            </p>
            <div style={{ display: 'flex', gap: 12, marginTop: 24, flexWrap: 'wrap' }}>
              <a
                className="btn btn-outline"
                href="https://codesaurus.dev"
                target="_blank"
                rel="noopener noreferrer"
              >
                Visit codesaurus
                <svg width="12" height="12" viewBox="0 0 12 12" aria-hidden="true">
                  <path d="M2 10L10 2M10 2H5M10 2V7" stroke="currentColor" strokeWidth="1.4" strokeLinecap="round" strokeLinejoin="round" fill="none" />
                </svg>
              </a>
              <Link href="/docs/trust" className="btn btn-ghost">
                Read the trust center
              </Link>
            </div>
          </div>
        </div>
      </section>

      <section className="cta-banner">
        <h2 className="cta-banner-headline">
          <WordReveal text="Let’s talk." italicWords={["talk."]} stagger={70} />
        </h2>
        <p className="cta-banner-sub">
          If you are a journalist, a survivor advocate, or running a
          digital safety clinic — write to us first. We’ll help you get set
          up.
        </p>
        <Link href="/contact" className="btn btn-accent">
          Contact us
          <svg width="12" height="12" viewBox="0 0 12 12" aria-hidden="true">
            <path d="M2 6h7m-2.5-2.5L9 6 6.5 8.5" stroke="currentColor" strokeWidth="1.4" strokeLinecap="round" strokeLinejoin="round" fill="none" />
          </svg>
        </Link>
      </section>
    </>
  );
}
