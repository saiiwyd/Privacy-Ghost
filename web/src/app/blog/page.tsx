import type { Metadata } from 'next';
import Link from 'next/link';
import WordReveal from '@/components/site/WordReveal';
import { blogPosts } from '@/lib/content';

export const metadata: Metadata = {
  title: 'Field Notes — Privacy Ghost',
  description: 'Essays, tutorials, and field notes from inside the Privacy Ghost project.',
};

export default function BlogPage() {
  return (
    <>
      <section className="hero hero-compact">
        <div className="hero-grain" />
        <div className="hero-inner">
          <div>
            <span className="eyebrow">Journal</span>
            <h1 className="hero-display" style={{ marginTop: 14 }}>
              <WordReveal text="Field" italicWords={["Field"]} stagger={70} /><br />
              <WordReveal text="notes." stagger={70} delay={140} />
            </h1>
          </div>
          <div className="hero-side">
            <p className="lede">
              Engineering essays, deletion walkthroughs, and the occasional
              opinion. Written by the team and by the operators in the
              field.
            </p>
          </div>
        </div>
      </section>

      <section className="section container">
        <div className="blog-grid">
          {blogPosts.map((p) => (
            <Link key={p.slug} href={`/blog/${p.slug}`} className="blog-card">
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
    </>
  );
}
