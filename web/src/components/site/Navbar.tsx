'use client';

import Link from 'next/link';
import Image from 'next/image';
import { useEffect, useState } from 'react';
import AnimatedLink from './AnimatedLink';

const NAV = [
  { href: '/docs/killswitch', label: 'Killswitch' },
  { href: '/features', label: 'Features' },
  { href: '/cases', label: 'Cases' },
  { href: '/blog', label: 'Field Notes' },
  { href: '/about', label: 'About' },
];

export default function Navbar() {
  const [scrolled, setScrolled] = useState(false);

  useEffect(() => {
    const onScroll = () => setScrolled(window.scrollY > 40);
    onScroll();
    window.addEventListener('scroll', onScroll, { passive: true });
    return () => window.removeEventListener('scroll', onScroll);
  }, []);

  return (
    <header className={`nav ${scrolled ? 'nav-scrolled' : ''}`}>
      <Link href="/" className="nav-mark" aria-label="Privacy Ghost — home">
        <Image
          src="/codesaurus-logo-clean.png"
          alt="codesaurus"
          width={260}
          height={88}
          className="nav-mark-img"
          priority
        />
      </Link>

      <nav className="nav-links" aria-label="Primary">
        {NAV.map((item) => (
          <AnimatedLink key={item.href} href={item.href} label={item.label} />
        ))}
      </nav>

      <div className="nav-actions">
        <Link href="/pricing" className="btn btn-ghost" aria-label="See pricing">
          Pricing
        </Link>
        <Link href="/#download" className="btn btn-accent">
          Get Privacy Ghost
          <svg width="12" height="12" viewBox="0 0 12 12" aria-hidden="true">
            <path d="M2 6h7m-2.5-2.5L9 6 6.5 8.5" stroke="currentColor" strokeWidth="1.4" strokeLinecap="round" strokeLinejoin="round" fill="none" />
          </svg>
        </Link>
      </div>
    </header>
  );
}
