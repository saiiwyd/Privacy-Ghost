type Props = { className?: string; flip?: boolean };

/**
 * Stylized dragon glyph — sinuous body with a forked tail flick,
 * spikes along the spine, and a small horned head. Decorative
 * only; rendered at low opacity in the builtby section.
 */
export default function DragonGlyph({ className = '', flip = false }: Props) {
  return (
    <svg
      className={className}
      viewBox="0 0 100 44"
      fill="none"
      aria-hidden="true"
      style={{ transform: flip ? 'scaleX(-1)' : undefined }}
    >
      {/* main sinuous body */}
      <path
        d="M6 26 Q 20 8, 36 26 T 66 26 Q 76 26, 84 20"
        stroke="currentColor"
        strokeWidth="1.6"
        strokeLinecap="round"
        fill="none"
      />
      {/* tail fork */}
      <path
        d="M82 21 L 92 16 M 82 21 L 90 26 M 86 18 L 96 14"
        stroke="currentColor"
        strokeWidth="1.2"
        strokeLinecap="round"
      />
      {/* head dot + horns */}
      <circle cx="7" cy="26" r="2.4" fill="currentColor" />
      <path
        d="M5 23 L 3 17 M 9 23 L 11 17"
        stroke="currentColor"
        strokeWidth="1.1"
        strokeLinecap="round"
      />
      {/* spine spikes */}
      <path
        d="M18 16 L 18 11 M 32 26 L 32 31 M 46 18 L 46 13 M 58 26 L 58 31"
        stroke="currentColor"
        strokeWidth="1"
        strokeLinecap="round"
      />
      {/* breath wisp */}
      <path
        d="M2 26 Q -2 28, 1 32"
        stroke="currentColor"
        strokeWidth="1"
        strokeLinecap="round"
        opacity="0.7"
      />
    </svg>
  );
}
