'use client';

import { useEffect, useState } from 'react';

type Letter = {
  num: string;
  art: string;
  name: string;
  status: string;
  state: 'delivered' | 'confirmed' | 'pending';
};

const LETTERS: Letter[] = [
  { num: '01', art: 'Art. 17',    name: 'Spotify AB',     status: 'delivered · purge 30d', state: 'delivered' },
  { num: '02', art: '§1798.105',  name: 'BeenVerified',   status: 'confirmed · cleared',   state: 'confirmed' },
  { num: '03', art: 'Art. 17',    name: 'Whitepages',     status: 'queued · awaiting auth',state: 'pending'   },
  { num: '04', art: 'Art. 17',    name: 'Spokeo',         status: 'delivered · purge 30d', state: 'delivered' },
  { num: '05', art: '§1798.105',  name: 'PeopleFinder',   status: 'appeal · open 14d',     state: 'pending'   },
  { num: '06', art: 'Art. 17',    name: 'Radaris',        status: 'confirmed · cleared',   state: 'confirmed' },
];

const STATE_STYLE: Record<Letter['state'], { border: string; bg: string; color: string; dot: string; glow: string }> = {
  delivered: {
    border: 'var(--accent-soft)',
    bg: 'var(--accent-soft)',
    color: 'var(--accent)',
    dot: 'var(--accent)',
    glow: 'var(--accent-glow)',
  },
  confirmed: {
    border: 'rgba(107, 212, 155, 0.30)',
    bg: 'rgba(107, 212, 155, 0.12)',
    color: '#9FD8B5',
    dot: '#9FD8B5',
    glow: 'rgba(107, 212, 155, 0.5)',
  },
  pending: {
    border: 'var(--hair-strong)',
    bg: 'transparent',
    color: 'var(--mute)',
    dot: 'var(--mute)',
    glow: 'transparent',
  },
};

const INTERVAL_MS = 3400;

/**
 * Auto-advancing letter deck. Cards slide in from below and out
 * to the left like pages turning. Hovering pauses the cycle.
 */
export default function HeroLetterStack() {
  const [topIdx, setTopIdx] = useState(0);
  const [paused, setPaused] = useState(false);

  useEffect(() => {
    if (paused) return;
    const reduce = window.matchMedia?.('(prefers-reduced-motion: reduce)').matches;
    if (reduce) return;
    const t = window.setInterval(() => {
      setTopIdx((i) => (i + 1) % LETTERS.length);
    }, INTERVAL_MS);
    return () => window.clearInterval(t);
  }, [paused]);

  const advance = () => setTopIdx((i) => (i + 1) % LETTERS.length);

  // Compute each card's slot relative to the current top index.
  // 0 = active up front. 1 = next in line. 2 = further back.
  // The previous card (the one that just left) is rendered at
  // slot -1 so its exit animation can play.
  return (
    <div
      className="letter-stack"
      onMouseEnter={() => setPaused(true)}
      onMouseLeave={() => setPaused(false)}
    >
      {LETTERS.map((letter, i) => {
        const len = LETTERS.length;
        let slot = (i - topIdx + len) % len;
        // remap the highest slot to -1 so it animates out left
        if (slot === len - 1) slot = -1;

        const tint = STATE_STYLE[letter.state];

        // visual parameters per slot
        let translateX = 0;
        let translateY = 0;
        let scale = 1;
        let rotate = 0;
        let opacity = 0;
        let zIndex = 1;

        if (slot === 0) {
          // active card — straight, front and centre (no funky tilt)
          translateX = 0; translateY = 0; scale = 1; rotate = 0; opacity = 1; zIndex = 10;
        } else if (slot === 1) {
          // next in line — peeks below, slightly smaller, clean stack
          translateX = 0; translateY = 18; scale = 0.965; rotate = 0; opacity = 0.7; zIndex = 9;
        } else if (slot === 2) {
          translateX = 0; translateY = 36; scale = 0.93; rotate = 0; opacity = 0.4; zIndex = 8;
        } else if (slot === -1) {
          // outgoing — glide out to the left with a faint lift
          translateX = -420; translateY = -8; scale = 0.97; rotate = -3; opacity = 0; zIndex = 11;
        } else {
          // hidden, parked below for the next entrance
          translateX = 0; translateY = 64; scale = 0.9; rotate = 0; opacity = 0; zIndex = 1;
        }

        const isTop = slot === 0;
        return (
          <div
            key={letter.num}
            role={isTop ? 'button' : undefined}
            tabIndex={isTop ? 0 : -1}
            aria-label={isTop ? `Letter ${letter.num} — ${letter.name}. Tap for the next one.` : undefined}
            className={`letter-card letter-card-auto ${isTop ? 'is-top' : ''}`}
            style={{
              transform: `translate(calc(-50% + ${translateX}px), calc(-50% + ${translateY}px)) rotate(${rotate}deg) scale(${scale})`,
              opacity,
              zIndex,
              transition: 'transform 720ms cubic-bezier(0.22, 1, 0.36, 1), opacity 600ms ease',
              pointerEvents: isTop ? 'auto' : 'none',
            }}
            onClick={isTop ? advance : undefined}
            onKeyDown={isTop ? (e) => { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); advance(); } } : undefined}
          >
            <div className="letter-card-head">
              <span>Letter · <strong>{letter.num}</strong></span>
              <span>{letter.art}</span>
            </div>
            <div className="letter-card-name">{letter.name}</div>
            <div className="letter-card-line" />
            <div className="letter-card-line" />
            <span
              className="letter-card-state"
              style={{
                borderColor: tint.border,
                background: tint.bg,
                color: tint.color,
              }}
            >
              <span
                className="letter-card-state-dot"
                style={{
                  background: tint.dot,
                  boxShadow: tint.glow === 'transparent' ? 'none' : `0 0 8px ${tint.glow}`,
                }}
              />
              {letter.status}
            </span>
          </div>
        );
      })}

    </div>
  );
}
