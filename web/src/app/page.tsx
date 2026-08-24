import Link from 'next/link';
import WordReveal from '@/components/site/WordReveal';
import ScrollReveal from '@/components/site/ScrollReveal';
import FAQ from '@/components/site/FAQ';
import Marquee from '@/components/site/Marquee';
import BillingToggle from '@/components/site/BillingToggle';
import BrokerTicker from '@/components/site/BrokerTicker';
import HeroParallax from '@/components/site/HeroParallax';
import HeroLetterStack from '@/components/site/HeroLetterStack';
import AuditTerminalMock from '@/components/site/AuditTerminalMock';

const pillars = [
  {
    num: '01',
    title: 'Local Wi-Fi audit',
    body: "Scan the network you're sitting on, spot devices you don't recognize, and check for the open-port mistakes that turn a router into a doorway.",
    tags: ['On-device', 'Nmap', 'Zero telemetry'],
    icon: (
      <svg width="22" height="22" viewBox="0 0 24 24" fill="none" aria-hidden="true">
        <path d="M2 9.5a14 14 0 0 1 20 0M5.5 13a9 9 0 0 1 13 0M9 16.5a4 4 0 0 1 6 0" stroke="currentColor" strokeWidth="1.6" strokeLinecap="round" />
        <circle cx="12" cy="20" r="1.5" fill="currentColor" />
      </svg>
    ),
  },
  {
    num: '02',
    title: 'Broker deletion',
    body: 'Assemble GDPR Article 17 and CCPA §1798.105 letters, send them to a verified privacy contact, and track every response in your own ledger.',
    tags: ['GDPR', 'CCPA', '25 brokers and counting'],
    icon: (
      <svg width="22" height="22" viewBox="0 0 24 24" fill="none" aria-hidden="true">
        <path d="M3 6.5h18v12H3z" stroke="currentColor" strokeWidth="1.6" />
        <path d="M3 7l9 6 9-6M14 14l4 4M10 14l-4 4" stroke="currentColor" strokeWidth="1.6" strokeLinecap="round" strokeLinejoin="round" />
      </svg>
    ),
  },
  {
    num: '03',
    title: 'Killswitch',
    body: 'Connect an account and Killswitch maps your footprint, revokes app tokens, files erasure requests, and audits breaches — then revokes its own access. Tokens live in RAM only.',
    tags: ['OAuth janitor', 'Zero-knowledge', 'Self-destruct'],
    icon: (
      <svg width="22" height="22" viewBox="0 0 24 24" fill="none" aria-hidden="true">
        <circle cx="12" cy="12" r="9" stroke="currentColor" strokeWidth="1.6" />
        <path d="M12 4v8" stroke="currentColor" strokeWidth="1.8" strokeLinecap="round" />
      </svg>
    ),
  },
];

const cases = [
  {
    slug: 'journalist-removal',
    when: 'Mar 2026',
    kind: 'Field report',
    title: 'Removing a journalist from 14 broker indices in 31 days',
    blurb: "What happened when a target of a doxxing thread used Privacy Ghost end-to-end. Includes the timestamps, the rejection letters, and the appeals.",
    glyph: '14/14',
    cover: 'work-cover-a',
  },
  {
    slug: 'small-office-audit',
    when: 'Jan 2026',
    kind: 'Audit',
    title: 'A small office, three unlabeled printers, and a guest network',
    blurb: 'The local audit caught two devices the owner had forgotten existed, plus a default credential on a NAS. Twenty minutes of work.',
    glyph: '⌘ scan',
    cover: 'work-cover-b',
  },
];

const works = [
  { title: 'Spotify deletion letter, end-to-end', when: 'Apr 2026', kind: 'Walkthrough' },
  { title: 'Whitepages: when a broker pushes back', when: 'Feb 2026', kind: 'Field note' },
  { title: 'Reading your own router with no agents', when: 'Dec 2025', kind: 'Tutorial' },
];

const trustItems = [
  'No telemetry',
  'No account required',
  'MIT licensed',
  'Local-first',
  'Open source',
  'Reproducible builds',
  'Threat model published',
  'Operator runbook included',
];

const posts = [
  {
    href: '/blog/article-17',
    when: 'May 2026',
    kind: 'Field note',
    title: 'Article 17 isn’t a button. It’s a letter.',
    blurb: 'The legal anatomy of a deletion request, and why a generic form rarely gets one honored.',
  },
  {
    href: '/blog/local-first',
    when: 'Apr 2026',
    kind: 'Engineering',
    title: 'Why the agent lives on your machine, not ours',
    blurb: 'A short essay on what “zero-knowledge” has to actually mean before it earns the word.',
  },
  {
    href: '/blog/wifi-audit',
    when: 'Mar 2026',
    kind: 'Tutorial',
    title: 'Reading your own network for the first time',
    blurb: 'A walkthrough of the audit, plus the three findings that show up in most homes.',
  },
];

const faqs = [
  {
    q: 'Does Privacy Ghost see my data?',
    a: 'No. The scan runs on your machine; the broker letters are assembled on your machine; nothing sensitive is sent to a Privacy Ghost server. The web UI is a thin shell over a local agent — if you turn your machine off, the agent is off.',
  },
  {
    q: 'Is it actually legal to ask brokers to delete me?',
    a: 'In the EU and UK, yes — GDPR Article 17. In California, yes — CCPA §1798.105. In other US states, your rights depend on local law. Privacy Ghost only files requests where the law gives you a clear claim, and the catalog records which jurisdictions a given broker honors.',
  },
  {
    q: 'How is this different from a paid removal service?',
    a: "Paid services do this for you, charge a subscription, and become a single point of failure for your data. Privacy Ghost runs locally, costs what an indie tool costs, and never asks you to hand over a copy of your ID to a third party. The code is on GitHub if you want to read it.",
  },
  {
    q: 'What does Killswitch actually do?',
    a: 'You connect an account once. Killswitch maps where you have profiles from inbox metadata, lets you revoke the OAuth tokens that keep apps connected, files GDPR / CCPA erasure requests bound to your verified email, and checks you against Have I Been Pwned — then revokes its own access on command. Your token lives in server memory only and is never written to disk.',
  },
  {
    q: 'Do I need to be technical?',
    a: 'No. The web UI walks you through it. If you do want to read the network logs, write your own catalog entries, or extend the deletion engine — the runbook is published and the code is MIT.',
  },
];

const tiers = [
  {
    name: 'Solo',
    blurb: 'For one person who wants to be harder to find.',
    monthly: 0,
    yearly: 0,
    features: [
      'Local Wi-Fi audit',
      'Up to 25 broker letters per year',
      'Dry-run mode (always free)',
      'Public catalog access',
    ],
    cta: 'Download for free',
    flag: 'Free forever',
  },
  {
    name: 'Pro',
    blurb: 'For people who want their household covered, with proof.',
    monthly: 9,
    yearly: 86,
    features: [
      'Unlimited broker letters',
      'Verification gate for live sends',
      'Receipt ledger + PDF export',
      'Priority catalog updates',
      'Email support',
    ],
    cta: 'Start Pro',
    featured: true,
    flag: 'Most chosen',
  },
  {
    name: 'Family',
    blurb: 'Up to five identities under one operator console.',
    monthly: 19,
    yearly: 180,
    features: [
      'Everything in Pro',
      'Up to 5 identities',
      'Per-identity audit logs',
      'Shared kill switch',
      'Yearly threat-model review',
    ],
    cta: 'Cover the household',
  },
];

export default function Home() {
  return (
    <>
      {/* ─── hero ─── */}
      <HeroParallax>
        <section className="hero" id="hero">
          <div className="hero-grain" data-parallax="0.18" />
          <div className="hero-inner">
            <div>
              <h1 className="hero-display">
                <WordReveal text="Disappear" stagger={70} /><br />
                <WordReveal text="from data brokers," stagger={70} delay={140} italicWords={["data", "brokers,"]} /><br />
                <WordReveal text="on your terms." stagger={70} delay={260} italicWords={["terms."]} />
              </h1>

              <div style={{ display: 'flex', gap: 12, flexWrap: 'wrap', marginTop: 28 }}>
                <Link href="/#download" className="btn btn-accent">
                  Get Privacy Ghost
                  <svg width="12" height="12" viewBox="0 0 12 12" aria-hidden="true">
                    <path d="M6 1v8m-3-3l3 3 3-3" stroke="currentColor" strokeWidth="1.4" strokeLinecap="round" strokeLinejoin="round" fill="none" />
                  </svg>
                </Link>
                <Link href="/features" className="btn btn-outline">
                  See how it works
                </Link>
              </div>
            </div>

            <div className="hero-visual">
              <HeroLetterStack />
            </div>
          </div>

          <BrokerTicker />
        </section>
      </HeroParallax>

      {/* ─── trust strip ─── */}
      <Marquee items={trustItems} />

      {/* ─── flagship: Killswitch ─── */}
      <section className="ks-flag" id="killswitch">
        <div className="section container">
          <div className="ks-flag-inner">
            <div>
              <span className="ks-flag-badge">◆ Flagship · new</span>
              <h2 className="headline ks-flag-title">
                <WordReveal text="Killswitch." italicWords={["Killswitch."]} stagger={60} />
              </h2>
              <p className="lede ks-flag-lede">
                The privacy panic button. Connect an account once — Killswitch maps
                your digital footprint, revokes app access, files GDPR / CCPA erasure
                requests, and audits breaches. Then it erases itself. Nothing is stored.
              </p>
              <div className="ks-caps">
                {[
                  ['Footprint scan', 'Inbox metadata — headers only'],
                  ['Token revocation', 'RFC 7009, in bulk'],
                  ['Data erasure', 'GDPR Art. 17 · CCPA §1798.105'],
                  ['Breach audit', 'Have I Been Pwned'],
                  ['Self-destruct', 'Revokes its own access'],
                  ['Live audit log', 'Every call, streamed'],
                ].map(([k, v]) => (
                  <div className="ks-cap" key={k}>
                    <span className="ks-cap-dot" aria-hidden="true" />
                    <div>
                      <span className="ks-cap-k">{k}</span>
                      <span className="ks-cap-v">{v}</span>
                    </div>
                  </div>
                ))}
              </div>
              <div className="ks-flag-actions">
                <Link href="/killswitch" className="btn btn-accent">
                  Launch Killswitch
                  <svg width="12" height="12" viewBox="0 0 12 12" aria-hidden="true">
                    <path d="M2 6h7m-2.5-2.5L9 6 6.5 8.5" stroke="currentColor" strokeWidth="1.4" strokeLinecap="round" strokeLinejoin="round" fill="none" />
                  </svg>
                </Link>
                <Link href="/docs/killswitch" className="btn btn-outline">Read the docs</Link>
              </div>
            </div>
            <ScrollReveal delay={120}>
              <AuditTerminalMock />
            </ScrollReveal>
          </div>
        </div>
      </section>

      {/* ─── about ─── */}
      <section className="section container" id="about">
        <div className="section-head">
          <span className="eyebrow">About</span>
          <ScrollReveal>
            <h2 className="headline">
              <WordReveal
                text="A privacy tool built like evidence — not like a brochure."
                italicWords={["evidence", "brochure."]}
                stagger={60}
              />
            </h2>
          </ScrollReveal>
        </div>

        <div className="about-row">
          <ScrollReveal>
            <p className="body-prose">
              Privacy Ghost is an open-source suite for citizens. The bet
              behind it is simple: the privacy laws you already have are
              powerful, but using them is friction-rich, and the companies
              charging you to use them keep a copy of your data in the
              process. So we built a tool that does the work locally, leaves
              a paper trail you can hold up in a tribunal, and disappears
              when you tell it to.
            </p>
          </ScrollReveal>

          <ScrollReveal delay={120}>
            <p className="body-prose">
              The architecture is two halves. A web UI you can read and
              fork, and a local agent that does the actual work — the
              network audit, the letter assembly, the receipt ledger. We
              don&apos;t hold your data because we never see it. The threat
              model is published. The runbook is published. If the
              marketing disagrees with the threat model, the marketing is
              wrong.
            </p>
          </ScrollReveal>
        </div>
      </section>

      {/* ─── stats ─── */}
      <section className="container">
        <div className="stats">
          <div className="stat">
            <div className="stat-num">25</div>
            <div className="stat-label">Brokers in catalog</div>
          </div>
          <div className="stat">
            <div className="stat-num">0</div>
            <div className="stat-label">Bytes phoned home</div>
          </div>
          <div className="stat">
            <div className="stat-num">31d</div>
            <div className="stat-label">Median time-to-purge</div>
          </div>
          <div className="stat">
            <div className="stat-num">100%</div>
            <div className="stat-label">Auditable submissions</div>
          </div>
        </div>
      </section>

      {/* ─── pillars / services ─── */}
      <section className="section container" id="services">
        <div className="section-head">
          <span className="eyebrow">What it does</span>
          <ScrollReveal>
            <h2 className="headline">
              <WordReveal
                text="Three jobs. Done locally. In one suite."
                italicWords={["locally."]}
                stagger={55}
              />
            </h2>
          </ScrollReveal>
          <Link href="/features" className="btn btn-outline section-head-actions">See every feature</Link>
        </div>

        <div className="pillars">
          {pillars.map((p) => (
            <ScrollReveal key={p.num}>
              <article className="pillar">
                <div className="pillar-icon">{p.icon}</div>
                <span className="pillar-num">{p.num}</span>
                <h3 className="pillar-title">{p.title}</h3>
                <p className="pillar-body">{p.body}</p>
                <div className="pillar-tags">
                  {p.tags.map((t) => (
                    <span key={t} className="tag">{t}</span>
                  ))}
                </div>
              </article>
            </ScrollReveal>
          ))}
        </div>
      </section>

      {/* ─── selected cases ─── */}
      <section className="section container hairline-top" id="cases">
        <div className="section-head">
          <span className="eyebrow">Selected cases</span>
          <ScrollReveal>
            <h2 className="headline">
              <WordReveal text="Quiet wins, written down." italicWords={["wins,"]} stagger={55} />
            </h2>
          </ScrollReveal>
          <Link href="/cases" className="btn btn-outline section-head-actions">See all cases</Link>
        </div>

        <div className="works">
          {cases.map((c) => (
            <Link key={c.title} href={`/cases/${c.slug}`} className="work">
              <div className={`work-cover ${c.cover}`}>
                <div className="work-cover-grid" />
                <span className="work-cover-corner">{c.kind}</span>
                <span className="work-cover-glyph">{c.glyph}</span>
              </div>
              <div className="work-body-wrap">
                <div className="work-meta">
                  <span>{c.when}</span>
                  <span>{c.kind}</span>
                </div>
                <h3 className="work-title">{c.title}</h3>
                <p className="work-body">{c.blurb}</p>
                <span className="work-link" style={{ marginTop: 6 }}>
                  Read the case
                  <svg width="14" height="14" viewBox="0 0 14 14" aria-hidden="true">
                    <path d="M3 7h8m-3-3l3 3-3 3" stroke="currentColor" strokeWidth="1.4" strokeLinecap="round" strokeLinejoin="round" fill="none" />
                  </svg>
                </span>
              </div>
            </Link>
          ))}
        </div>

        <div className="work-list">
          {works.map((w) => (
            <Link key={w.title} href="/cases" className="work-list-row">
              <span className="work-list-title">{w.title}</span>
              <span className="work-list-meta">{w.when}</span>
              <span className="work-list-meta">{w.kind}</span>
              <span className="work-list-arrow" aria-hidden="true">↗</span>
            </Link>
          ))}
        </div>
      </section>

      {/* ─── testimonial ─── */}
      <section className="container section-tight">
        <div className="quote-block">
          <div>
            <div className="quote-mark" aria-hidden="true">“</div>
            <p className="quote-body">
              We used Privacy Ghost during a doxxing investigation. It pulled
              a clean ledger of every broker we contacted, every rejection,
              every confirmation — court-ready, no spreadsheet acrobatics.
              The fact that it runs on the analyst&apos;s machine is the
              reason we kept the chain of custody clean.
            </p>
            <div className="quote-attr">
              <span className="quote-attr-name">Pen Adekunle</span>
              <span>Senior analyst · digital safety nonprofit</span>
            </div>
          </div>
          <div style={{ display: 'flex', flexDirection: 'column', justifyContent: 'flex-end', gap: 18 }}>
            <span className="eyebrow">Why it matters</span>
            <p className="body-prose">
              Most “privacy tools” ask for an ID upload, a bank card, and a
              copy of every account you want removed. Privacy Ghost asks for
              the minimum the law actually requires — and leaves the rest
              on your disk.
            </p>
            <Link href="/contact" className="btn btn-ghost">
              Start your audit
              <svg width="12" height="12" viewBox="0 0 12 12" aria-hidden="true">
                <path d="M2 6h7m-2.5-2.5L9 6 6.5 8.5" stroke="currentColor" strokeWidth="1.4" strokeLinecap="round" strokeLinejoin="round" fill="none" />
              </svg>
            </Link>
          </div>
        </div>
      </section>

      {/* ─── pricing ─── */}
      <section className="section container" id="pricing">
        <div className="section-head">
          <span className="eyebrow">Pricing</span>
          <ScrollReveal>
            <h2 className="headline">
              <WordReveal text="Honest plans. No drip pattern." italicWords={["plans.", "pattern."]} stagger={55} />
            </h2>
          </ScrollReveal>
        </div>
        <BillingToggle tiers={tiers} />
        <p className="evidence center" style={{ marginTop: 28 }}>
          All plans run locally. Cancel anytime. Free tier doesn&apos;t expire.
        </p>
      </section>

      {/* ─── blog ─── */}
      <section className="section container hairline-top" id="blog">
        <div className="section-head">
          <span className="eyebrow">Field notes</span>
          <ScrollReveal>
            <h2 className="headline">
              <WordReveal text="Notes from the wire." italicWords={["wire."]} stagger={55} />
            </h2>
          </ScrollReveal>
          <Link href="/blog" className="btn btn-outline section-head-actions">All posts</Link>
        </div>

        <div className="blog-grid">
          {posts.map((p) => (
            <Link key={p.href} href={p.href} className="blog-card">
              <div className="blog-card-meta">
                <span>{p.when}</span>
                <span>{p.kind}</span>
              </div>
              <h3 className="blog-card-title">{p.title}</h3>
              <p className="blog-card-body">{p.blurb}</p>
            </Link>
          ))}
        </div>
      </section>

      {/* ─── FAQ ─── */}
      <section className="section container" id="faq">
        <div className="section-head">
          <span className="eyebrow">FAQ</span>
          <ScrollReveal>
            <h2 className="headline">
              <WordReveal text="Reasonable questions." italicWords={["questions."]} stagger={55} />
            </h2>
          </ScrollReveal>
        </div>
        <FAQ items={faqs} />
      </section>

      {/* ─── big CTA ─── */}
      <section className="cta-banner" id="download">
        <h2 className="cta-banner-headline">
          <WordReveal text="Take your data" italicWords={["data"]} stagger={70} />
          <br />
          <WordReveal text="back." italicWords={["back."]} stagger={70} delay={160} />
        </h2>
        <p className="cta-banner-sub">
          Download Privacy Ghost. Run the local audit. Send your first
          deletion letter today.
        </p>
        <div style={{ display: 'inline-flex', gap: 12, flexWrap: 'wrap', justifyContent: 'center' }}>
          <a href="https://github.com" className="btn btn-accent">
            Download for free
            <svg width="12" height="12" viewBox="0 0 12 12" aria-hidden="true">
              <path d="M6 1v8m-3-3l3 3 3-3" stroke="currentColor" strokeWidth="1.4" strokeLinecap="round" strokeLinejoin="round" fill="none" />
            </svg>
          </a>
          <Link href="/contact" className="btn btn-ghost">
            Talk to us first
          </Link>
        </div>
      </section>
    </>
  );
}
