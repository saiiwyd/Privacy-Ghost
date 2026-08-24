import type { Metadata } from 'next';
import Link from 'next/link';
import { notFound } from 'next/navigation';
import WordReveal from '@/components/site/WordReveal';
import { caseStudies, findCase } from '@/lib/content';

type Params = { slug: string };

export async function generateStaticParams(): Promise<Params[]> {
  return caseStudies.map((c) => ({ slug: c.slug }));
}

export async function generateMetadata({ params }: { params: Promise<Params> }): Promise<Metadata> {
  const { slug } = await params;
  const c = findCase(slug);
  if (!c) return { title: 'Case not found — Privacy Ghost' };
  return { title: `${c.title} — Privacy Ghost`, description: c.blurb };
}

export default async function CasePage({ params }: { params: Promise<Params> }) {
  const { slug } = await params;
  const c = findCase(slug);
  if (!c) notFound();

  return (
    <>
      <section className="post-hero container">
        <div className="post-meta">
          <span>{c.when}</span>
          <span>{c.kind}</span>
        </div>
        <h1 className="headline">
          <WordReveal text={c.title} stagger={50} italicWords={c.title.split(' ').slice(-1)} />
        </h1>
        <p className="lede" style={{ marginTop: 24, maxWidth: 720 }}>{c.blurb}</p>
      </section>

      <article className="post-content">
        {c.body.split('\n\n').map((block, i) => {
          if (block.startsWith('## ')) return <h2 key={i}>{block.slice(3)}</h2>;
          if (block.startsWith('### ')) return <h3 key={i}>{block.slice(4)}</h3>;
          return <p key={i}>{block}</p>;
        })}
      </article>

      <section className="container section-tight">
        <div style={{ display: 'flex', gap: 12, justifyContent: 'space-between', flexWrap: 'wrap', borderTop: '1px solid var(--hair)', paddingTop: 32 }}>
          <Link href="/cases" className="btn btn-outline">← All cases</Link>
          <Link href="/contact" className="btn btn-accent">Share your case</Link>
        </div>
      </section>
    </>
  );
}
