import type { Metadata } from 'next';
import Link from 'next/link';
import WordReveal from '@/components/site/WordReveal';
import { caseStudies } from '@/lib/content';

export const metadata: Metadata = {
  title: 'Cases — Privacy Ghost',
  description:
    'Field reports and audits from real Privacy Ghost users. Names changed; receipts intact.',
};

export default function CasesPage() {
  return (
    <>
      <section className="hero hero-compact">
        <div className="hero-grain" />
        <div className="hero-inner">
          <div>
            <span className="eyebrow">Selected cases</span>
            <h1 className="hero-display" style={{ marginTop: 14 }}>
              <WordReveal text="Cases." italicWords={["Cases."]} stagger={70} /><br />
              <WordReveal text="Receipts kept." stagger={70} delay={140} />
            </h1>
          </div>
          <div className="hero-side">
            <p className="lede">
              Real Privacy Ghost runs in the wild. Names changed where the
              subject requested it; everything else is the actual paper
              trail.
            </p>
          </div>
        </div>
      </section>

      <section className="section container">
        <div className="works">
          {caseStudies.map((c, i) => (
            <Link key={c.slug} href={`/cases/${c.slug}`} className="work">
              <div className={`work-cover ${i % 2 === 0 ? 'work-cover-a' : 'work-cover-b'}`}>
                <div className="work-cover-grid" />
                <span className="work-cover-corner">{c.kind}</span>
                <span className="work-cover-glyph">
                  {c.kind === 'Audit' ? '⌘ scan' : '14/14'}
                </span>
              </div>
              <div className="work-body-wrap">
                <div className="work-meta">
                  <span>{c.when}</span>
                  <span>{c.kind}</span>
                </div>
                <h3 className="work-title">{c.title}</h3>
                <p className="work-body">{c.blurb}</p>
                <span className="work-link">
                  Read the case
                  <svg width="14" height="14" viewBox="0 0 14 14" aria-hidden="true">
                    <path d="M3 7h8m-3-3l3 3-3 3" stroke="currentColor" strokeWidth="1.4" strokeLinecap="round" strokeLinejoin="round" fill="none" />
                  </svg>
                </span>
              </div>
            </Link>
          ))}
        </div>
      </section>

      <section className="cta-banner">
        <h2 className="cta-banner-headline">
          <WordReveal text="Got a case to share?" italicWords={["share?"]} stagger={70} />
        </h2>
        <p className="cta-banner-sub">
          If Privacy Ghost helped you cut a tail, defend a source, or pass an
          audit — write to us. Anonymized accounts are welcome.
        </p>
        <Link href="/contact" className="btn btn-accent">Tell us about it</Link>
      </section>
    </>
  );
}
