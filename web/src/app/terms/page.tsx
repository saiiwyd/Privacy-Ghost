import type { Metadata } from 'next';
import WordReveal from '@/components/site/WordReveal';

export const metadata: Metadata = {
  title: 'Terms of use — Privacy Ghost',
  description: 'The plain-English terms covering the website, the agent, and the Pro plan.',
};

export default function TermsPage() {
  return (
    <>
      <section className="post-hero container">
        <div className="post-meta">
          <span>Effective: 2026-01-15</span>
          <span>Version 1.0</span>
        </div>
        <h1 className="headline">
          <WordReveal text="Terms of use." italicWords={["use."]} stagger={50} />
        </h1>
        <p className="lede" style={{ marginTop: 24, maxWidth: 720 }}>
          These terms cover the privacyghost.dev website, the
          downloadable agent, and the Pro and Family plans.
        </p>
      </section>

      <article className="post-content">
        <h2>The agent</h2>
        <p>
          The Privacy Ghost agent is licensed under MIT. You can read it,
          fork it, run it on as many machines as you like, and ship a
          derivative as long as the MIT notice travels with it.
        </p>

        <h2>The catalog</h2>
        <p>
          The broker catalog is published under CC BY-SA 4.0. You can
          reuse it; the share-alike clause applies. We refresh the
          catalog quarterly. Entries that fall below the verification
          gate are clearly marked.
        </p>

        <h2>Acceptable use</h2>
        <p>
          Privacy Ghost is for you to file deletion requests for your
          own data, the data of someone who has explicitly authorized
          you to act on their behalf, or the data of someone for whom
          you are a legally recognized representative (e.g. a guardian).
          Using the agent to harass a third party, or to file deletion
          requests for data that is not yours, is a violation of these
          terms and most likely of applicable law.
        </p>

        <h2>Pro and Family plans</h2>
        <p>
          Subscriptions are monthly or yearly, billed in advance, and
          cancellable at any time from your account portal or by writing
          to us. We do not charge cancellation fees. Refunds within 30
          days are governed by the refund policy.
        </p>

        <h2>Warranty and limits</h2>
        <p>
          The agent is provided &quot;as is&quot;. We make no warranty
          that any particular broker will honor your request, that any
          particular jurisdiction&apos;s law will protect you, or that
          the audit will identify every device on your network. We are
          not a substitute for legal counsel.
        </p>

        <h2>Governing law</h2>
        <p>
          These terms are governed by the law of Portugal. Disputes are
          resolved by the courts of Lisbon, except where consumer
          protection law in your jurisdiction gives you a different
          forum.
        </p>

        <h2>Contact</h2>
        <p>
          Questions about these terms:{' '}
          <a href="mailto:hello@privacyghost.dev">hello@privacyghost.dev</a>.
        </p>
      </article>
    </>
  );
}
