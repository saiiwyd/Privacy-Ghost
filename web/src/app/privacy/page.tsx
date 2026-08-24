import type { Metadata } from 'next';
import WordReveal from '@/components/site/WordReveal';

export const metadata: Metadata = {
  title: 'Privacy policy — Privacy Ghost',
  description: 'What we collect, what we don’t, and how to make us delete it.',
};

export default function PrivacyPolicyPage() {
  return (
    <>
      <section className="post-hero container">
        <div className="post-meta">
          <span>Effective: 2026-01-15</span>
          <span>Version 1.2</span>
        </div>
        <h1 className="headline">
          <WordReveal text="Privacy policy." italicWords={["policy."]} stagger={50} />
        </h1>
        <p className="lede" style={{ marginTop: 24, maxWidth: 720 }}>
          The short version: most of what Privacy Ghost does runs on your
          machine, so most of what people usually call &quot;our data on
          your service&quot; doesn&apos;t apply.
        </p>
      </section>

      <article className="post-content">
        <h2>What we collect</h2>
        <p>
          When you visit this website, our static host (currently Vercel)
          receives standard request logs: IP address, user agent,
          timestamp, requested path. Logs are retained for 14 days and
          then deleted. We do not attach any cookies, identifiers, or
          third-party tracking pixels to this site.
        </p>
        <p>
          When you contact us via the form on the Contact page, you
          provide a name, an email, a topic, and a message. That email
          lands in our inbox (Fastmail) and stays there until either of
          us deletes it.
        </p>
        <p>
          When you subscribe to Pro or Family, our payment processor
          (Stripe) handles your card. We see a subscription status, a
          plan tier, and a renewal date — never your card details.
        </p>

        <h2>What we don&apos;t collect</h2>
        <ul>
          <li>The list of brokers you have contacted.</li>
          <li>The contents of any deletion letter you have drafted or sent.</li>
          <li>The result of your local Wi-Fi audit.</li>
          <li>Your local agent&apos;s receipt ledger.</li>
          <li>Any device identifier from the network you scan.</li>
        </ul>
        <p>
          These artifacts live on your disk only. We do not, and have
          never, retrieved them from any of our infrastructure because
          they have never been on our infrastructure.
        </p>

        <h2>Your rights</h2>
        <p>
          If you are in the EU, UK, or California: you have the right to
          a copy of your data, the right to deletion, the right to
          rectification, and the right to portability. Write to{' '}
          <a href="mailto:hello@privacyghost.dev">hello@privacyghost.dev</a>{' '}
          with your request. We confirm receipt within 5 business days
          and resolve within 30.
        </p>

        <h2>How long we keep things</h2>
        <ul>
          <li>Site request logs: 14 days.</li>
          <li>Contact form / email: as long as the conversation is open, plus 24 months.</li>
          <li>Stripe billing records: as long as legally required (typically 7 years for tax).</li>
        </ul>

        <h2>Changes</h2>
        <p>
          We&apos;ll post the previous version in the public repo when we
          change anything, and the change log lives there. If a change
          materially expands what we collect, we&apos;ll email Pro and
          Family subscribers before it takes effect.
        </p>

        <h2>Contact</h2>
        <p>
          For privacy questions:{' '}
          <a href="mailto:hello@privacyghost.dev">hello@privacyghost.dev</a>.
          For security disclosures:{' '}
          <a href="mailto:security@privacyghost.dev">security@privacyghost.dev</a>.
        </p>
      </article>
    </>
  );
}
