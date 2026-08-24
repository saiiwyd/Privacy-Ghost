'use client';

import { ReactNode, useEffect, useRef } from 'react';

type Props = {
  children: ReactNode;
  className?: string;
  delay?: number;
  threshold?: number;
};

export default function ScrollReveal({ children, className = '', delay = 0, threshold = 0.15 }: Props) {
  const ref = useRef<HTMLDivElement>(null);

  useEffect(() => {
    const el = ref.current;
    if (!el) return;
    const reduce = window.matchMedia?.('(prefers-reduced-motion: reduce)').matches;
    if (reduce) return; // keep default visible state
    // el.classList.add('armed'); // DISABLED - always show content
    const io = new IntersectionObserver(
      (entries) => {
        if (entries.some((e) => e.isIntersecting)) {
          window.setTimeout(() => el.classList.add('in'), delay);
          io.disconnect();
        }
      },
      { threshold, rootMargin: '0px 0px 80px 0px' }
    );
    io.observe(el);
    // Safety: force reveal after a beat in case the observer never fires.
    const safety = window.setTimeout(() => el.classList.add('in'), 500);
    return () => {
      io.disconnect();
      window.clearTimeout(safety);
    };
  }, [delay, threshold]);

  return (
    <div ref={ref} className={`reveal ${className}`}>
      {children}
    </div>
  );
}
