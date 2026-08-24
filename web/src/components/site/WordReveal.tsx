'use client';

import { useEffect, useRef } from 'react';

type Props = {
  text: string;
  className?: string;
  delay?: number;
  stagger?: number;
  as?: keyof React.JSX.IntrinsicElements;
  italicWords?: string[];
};

/**
 * Splits a string into spans per word and animates them upward
 * into view when the wrapper enters the viewport. Each word is
 * wrapped in a clipping container so the rise feels like a
 * curtain lift.
 */
export default function WordReveal({
  text,
  className = '',
  delay = 0,
  stagger = 70,
  as = 'span',
  italicWords = [],
}: Props) {
  const ref = useRef<HTMLElement | null>(null);

  useEffect(() => {
    const el = ref.current;
    if (!el) return;
    const wordEls = Array.from(el.querySelectorAll<HTMLElement>('.word'));

    const reduce = window.matchMedia?.('(prefers-reduced-motion: reduce)').matches;
    if (reduce) return; // leave words in their default visible state

    const DURATION = 1000; // keep in sync with the .word transition in globals.css
    let done = false;
    let revealedTimer = 0;

    const reveal = () => {
      if (done) return; // run once (observer OR safety net, not both)
      done = true;
      wordEls.forEach((w, i) => {
        const inner = w.querySelector('span') as HTMLElement | null;
        if (inner) inner.style.transitionDelay = `${delay + i * stagger}ms`;
        w.classList.add('in');
      });
      // Once the whole line has settled, drop the clip so italic flourishes
      // and punctuation are never cut off at rest.
      const total = delay + Math.max(0, wordEls.length - 1) * stagger + DURATION + 80;
      revealedTimer = window.setTimeout(() => el.classList.add('revealed'), total);
    };

    // el.classList.add('armed'); // clip + hide until the observer fires - DISABLED

    const io = new IntersectionObserver(
      (entries) => {
        if (entries.some((e) => e.isIntersecting)) {
          reveal();
          io.disconnect();
        }
      },
      { threshold: 0, rootMargin: '0px 0px 80px 0px' }
    );
    io.observe(el);

    // Safety net: if the observer never fires (headless screenshot,
    // print, slow client), reveal anyway after a comfortable beat.
    const safety = window.setTimeout(reveal, 500);

    return () => {
      io.disconnect();
      window.clearTimeout(safety);
      window.clearTimeout(revealedTimer);
    };
  }, [delay, stagger, text]);

  const Tag = as as 'span';
  const italicSet = new Set(italicWords.map((w) => w.toLowerCase()));

  return (
    <Tag ref={ref as never} className={`words ${className}`}>
      {text.split(' ').map((w, i) => (
        <span key={`${w}-${i}`} className="word">
          <span style={{ fontStyle: italicSet.has(w.toLowerCase()) ? 'italic' : undefined }}>
            {w}
          </span>
        </span>
      ))}
    </Tag>
  );
}
