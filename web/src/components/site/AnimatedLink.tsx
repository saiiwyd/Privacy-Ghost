'use client';

import Link from 'next/link';
import { ReactNode } from 'react';

type Props = {
  href: string;
  label: string;
  external?: boolean;
  className?: string;
  children?: ReactNode;
};

/**
 * Renders a link whose individual letters slide upward on hover,
 * revealing accent-colored copies underneath. Spaces between
 * words are preserved as small gap rows so each word travels
 * together.
 */
export default function AnimatedLink({ href, label, external, className = '' }: Props) {
  const words = label.split(' ');

  const inner = (
    <>
      {words.map((word, wi) => (
        <span key={wi} className="alink-row" aria-hidden="true">
          {Array.from(word).map((ch, ci) => (
            <span
              key={ci}
              className="alink-letter"
              data-ch={ch}
              style={{ transitionDelay: `${ci * 22}ms` }}
            >
              {ch}
            </span>
          ))}
        </span>
      ))}
      <span className="sr-only" style={{ position: 'absolute', width: 1, height: 1, padding: 0, margin: -1, overflow: 'hidden', clip: 'rect(0,0,0,0)', whiteSpace: 'nowrap', border: 0 }}>
        {label}
      </span>
    </>
  );

  if (external) {
    return (
      <a
        href={href}
        className={`alink ${className}`}
        target="_blank"
        rel="noopener noreferrer"
      >
        {inner}
      </a>
    );
  }

  return (
    <Link href={href} className={`alink ${className}`}>
      {inner}
    </Link>
  );
}
