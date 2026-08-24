import type { Metadata } from 'next';
import Link from 'next/link';
import { notFound } from 'next/navigation';
import WordReveal from '@/components/site/WordReveal';
import { blogPosts, findPost } from '@/lib/content';

type Params = { slug: string };

export async function generateStaticParams(): Promise<Params[]> {
  return blogPosts.map((p) => ({ slug: p.slug }));
}

export async function generateMetadata({ params }: { params: Promise<Params> }): Promise<Metadata> {
  const { slug } = await params;
  const p = findPost(slug);
  if (!p) return { title: 'Post not found — Privacy Ghost' };
  return { title: `${p.title} — Privacy Ghost`, description: p.blurb };
}

function renderBlock(block: string, i: number) {
  if (block.startsWith('## ')) return <h2 key={i}>{block.slice(3)}</h2>;
  if (block.startsWith('### ')) return <h3 key={i}>{block.slice(4)}</h3>;
  if (block.startsWith('```')) {
    const code = block.replace(/```[\s\S]*?\n/, '').replace(/```$/, '');
    return (
      <pre key={i}><code>{code}</code></pre>
    );
  }
  if (/^- /m.test(block)) {
    return (
      <ul key={i}>
        {block.split('\n').filter((l) => l.startsWith('- ')).map((l, j) => (
          <li key={j}>{l.slice(2)}</li>
        ))}
      </ul>
    );
  }
  if (/^\d+\.\s/.test(block)) {
    return (
      <ol key={i}>
        {block.split('\n').filter((l) => /^\d+\.\s/.test(l)).map((l, j) => (
          <li key={j}>{l.replace(/^\d+\.\s/, '')}</li>
        ))}
      </ol>
    );
  }
  return <p key={i}>{block}</p>;
}

export default async function BlogPostPage({ params }: { params: Promise<Params> }) {
  const { slug } = await params;
  const p = findPost(slug);
  if (!p) notFound();

  return (
    <>
      <section className="post-hero container">
        <div className="post-meta">
          <span>{p.when}</span>
          <span>{p.kind}</span>
        </div>
        <h1 className="headline">
          <WordReveal text={p.title} stagger={50} italicWords={p.title.split(' ').slice(-1)} />
        </h1>
        <p className="lede" style={{ marginTop: 24, maxWidth: 720 }}>{p.blurb}</p>
      </section>

      <article className="post-content">
        {p.body.split('\n\n').map(renderBlock)}
      </article>

      <section className="container section-tight">
        <div style={{ display: 'flex', gap: 12, justifyContent: 'space-between', flexWrap: 'wrap', borderTop: '1px solid var(--hair)', paddingTop: 32 }}>
          <Link href="/blog" className="btn btn-outline">← All field notes</Link>
          <Link href="/#download" className="btn btn-accent">Get Privacy Ghost</Link>
        </div>
      </section>
    </>
  );
}
