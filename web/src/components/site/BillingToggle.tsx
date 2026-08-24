'use client';

import { useState } from 'react';

type Tier = {
  name: string;
  blurb: string;
  monthly: number;
  yearly: number;
  features: string[];
  flag?: string;
  featured?: boolean;
  cta: string;
};

export default function BillingToggle({ tiers }: { tiers: Tier[] }) {
  const [yearly, setYearly] = useState(false);

  return (
    <div>
      <div className="billing-toggle" role="tablist" aria-label="Billing cycle">
        <button
          role="tab"
          aria-selected={!yearly}
          className={yearly ? '' : 'active'}
          onClick={() => setYearly(false)}
        >
          Monthly
        </button>
        <button
          role="tab"
          aria-selected={yearly}
          className={yearly ? 'active' : ''}
          onClick={() => setYearly(true)}
        >
          Yearly · −20%
        </button>
      </div>

      <div className="pricing">
        {tiers.map((t) => {
          const price = yearly ? t.yearly : t.monthly;
          return (
            <div key={t.name} className={`tier ${t.featured ? 'tier-feature' : ''}`}>
              {t.flag && <span className="tier-feature-flag">{t.flag}</span>}
              <div className="tier-head">
                <span className="tier-name">{t.name}</span>
                <span className="tier-price">
                  ${price}<small>/{yearly ? 'yr' : 'mo'}</small>
                </span>
              </div>
              <p className="tier-desc">{t.blurb}</p>
              <ul className="tier-list">
                {t.features.map((f) => (<li key={f}>{f}</li>))}
              </ul>
              <a href="/contact" className={`btn ${t.featured ? 'btn-accent' : 'btn-outline'}`}>
                {t.cta}
              </a>
            </div>
          );
        })}
      </div>
    </div>
  );
}
