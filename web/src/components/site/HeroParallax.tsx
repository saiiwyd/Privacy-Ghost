'use client';

import { useEffect, useRef } from 'react';

/**
 * Drives subtle scroll-linked parallax for the hero. Two glow
 * blobs and the trace card translate at different speeds.
 * Cheap: rAF + transform3d, no layout reads other than scrollY.
 */
export default function HeroParallax({ children }: { children: React.ReactNode }) {
  const root = useRef<HTMLDivElement>(null);

  useEffect(() => {
    const el = root.current;
    if (!el) return;
    const reduce = window.matchMedia?.('(prefers-reduced-motion: reduce)').matches;
    if (reduce) return;

    const slow = el.querySelectorAll<HTMLElement>('[data-parallax]');
    let raf = 0;
    const apply = () => {
      const y = window.scrollY;
      slow.forEach((node) => {
        const rate = Number(node.dataset.parallax ?? '0.2');
        node.style.transform = `translate3d(0, ${y * rate}px, 0)`;
      });
      raf = 0;
    };
    const onScroll = () => {
      if (raf) return;
      raf = requestAnimationFrame(apply);
    };
    apply();
    window.addEventListener('scroll', onScroll, { passive: true });
    return () => window.removeEventListener('scroll', onScroll);
  }, []);

  return <div ref={root} style={{ display: 'contents' }}>{children}</div>;
}
