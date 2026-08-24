import type { Metadata } from 'next';
import WordReveal from '@/components/site/WordReveal';

export const metadata: Metadata = {
  title: 'Refund policy — Privacy Ghost',
  description: 'Thirty days, no questions, no friction.',
};

export default function RefundPage() {
  return (
    <>
      <section className="post-hero container">
        <div className="post-meta">
          <span>Effective: 2026-01-15</span>
          <span>Version 1.0</span>
        </div>
        <h1 className="headline">
          <WordReveal text="Refund policy." italicWords={["policy."]} stagger={50} />
        </h1>
        <p className="lede" style={{ marginTop: 24, maxWidth: 720 }}>
          Thirty days. No questions. No friction. The full version of
          that promise is below.
        </p>
      </section>

      <article className="post-content">
        <h2>The promise</h2>
        <p>
          If you subscribe to Pro or Family and decide, for any reason,
          that it&apos;s not the right tool for you, you can ask for a
          refund within 30 days of your initial charge. We&apos;ll
          process it back to the same card within 5 business days.
        </p>

        <h2>How to ask</h2>
        <p>
          Write to{' '}
          <a href="mailto:hello@privacyghost.dev">hello@privacyghost.dev</a>{' '}
          with &quot;Refund&quot; in the subject line and the email you
          subscribed under in the body. You don&apos;t have to explain
          why. (We&apos;d love to know, because we use the feedback to
          improve — but it&apos;s not a condition.)
        </p>

        <h2>What we won&apos;t do</h2>
        <ul>
          <li>Send you to a retention queue.</li>
          <li>Ask you to log in to a portal to confirm.</li>
          <li>Drag the refund out across multiple invoices.</li>
          <li>Wait until the renewal date to process it.</li>
        </ul>

        <h2>After the 30 days</h2>
        <p>
          Renewals are not auto-refundable. If you forget to cancel and
          a yearly renewal goes through, write to us — we&apos;ll prorate
          the refund based on use. We are reasonable about this.
        </p>

        <h2>Contact</h2>
        <p>
          <a href="mailto:hello@privacyghost.dev">hello@privacyghost.dev</a>.
        </p>
      </article>
    </>
  );
}
