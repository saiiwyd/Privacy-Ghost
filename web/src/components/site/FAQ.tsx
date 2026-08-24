'use client';

import { useState } from 'react';

type Item = { q: string; a: string };

export default function FAQ({ items }: { items: Item[] }) {
  const [open, setOpen] = useState<number | null>(0);
  return (
    <div className="faq-list">
      {items.map((item, i) => {
        const isOpen = open === i;
        return (
          <div key={i} className={`faq-item ${isOpen ? 'open' : ''}`}>
            <button
              className="faq-row"
              onClick={() => setOpen(isOpen ? null : i)}
              aria-expanded={isOpen}
            >
              <span>{item.q}</span>
              <span className="faq-sign" aria-hidden="true">+</span>
            </button>
            <div className="faq-body">
              <p>{item.a}</p>
            </div>
          </div>
        );
      })}
    </div>
  );
}
