import type { Metadata } from 'next';
import Link from 'next/link';
import WordReveal from '@/components/site/WordReveal';
import BillingToggle from '@/components/site/BillingToggle';
import FAQ from '@/components/site/FAQ';

export const metadata: Metadata = {
  title: 'Pricing — Privacy Ghost',
  description: 'Solo is free forever. Pro is for households. Family covers up to five.',
};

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
      'Local receipt ledger',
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
      'Email support, 2 business days',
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

const faqs = [
  {
    q: 'Why is Solo free?',
    a: 'Because the law gives you the right to delete yourself from a broker, and we don’t think a tool that helps you exercise a statutory right should cost money to start. We can afford the development because Pro subscribers carry the project.',
  },
  {
    q: 'Do you store payment data?',
    a: 'Stripe handles billing. We see a subscription status (active or not), the plan tier, and the renewal date. We never see the card number. If you cancel, your local agent keeps working — it just stops getting access to the Pro endpoints.',
  },
  {
    q: 'What happens if I downgrade?',
    a: 'You keep your local ledger, your local audit history, and everything you have already sent. New live sends fall back to the Solo limit (25 per year). The dry-run preview always works, regardless of plan.',
  },
  {
    q: 'Is there a non-profit / journalist plan?',
    a: 'Yes. Write to us from a verifiable org address and we will comp Pro for the year. We do this for journalists, survivor-advocate organizations, and small clinics. The form is on the Contact page.',
  },
  {
    q: 'Can I get a refund?',
    a: 'Within 30 days, no questions, no friction. See the refund policy for the longer version.',
  },
];

export default function PricingPage() {
  return (
    <>
      <section className="hero hero-compact">
        <div className="hero-grain" />
        <div className="hero-inner">
          <div>
            <span className="eyebrow">Pricing</span>
            <h1 className="hero-display" style={{ marginTop: 14 }}>
              <WordReveal text="Honest" italicWords={["Honest"]} stagger={70} /><br />
              <WordReveal text="plans." stagger={70} delay={140} />
            </h1>
          </div>
          <div className="hero-side">
            <p className="lede">
              No drip pattern. No &quot;starting at&quot; footnotes. The
              prices on this page are the prices you pay.
            </p>
          </div>
        </div>
      </section>

      <section className="section container">
        <BillingToggle tiers={tiers} />
        <p className="evidence center" style={{ marginTop: 28 }}>
          All plans run locally. Cancel anytime. Free tier does not expire.
        </p>
      </section>

      <section className="section container hairline-top">
        <div className="section-head">
          <span className="eyebrow">FAQ</span>
          <h2 className="headline">
            <WordReveal text="Sensible questions." italicWords={["questions."]} stagger={55} />
          </h2>
        </div>
        <FAQ items={faqs} />
      </section>

      <section className="cta-banner">
        <h2 className="cta-banner-headline">
          <WordReveal text="Start free." italicWords={["free."]} stagger={70} />
        </h2>
        <p className="cta-banner-sub">
          The Solo plan is free forever. Run the audit, send your first
          batch of letters, decide later if you want Pro.
        </p>
        <Link href="/#download" className="btn btn-accent">Download Privacy Ghost</Link>
      </section>
    </>
  );
}
