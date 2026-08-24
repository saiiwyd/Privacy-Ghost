type Props = { items: string[] };

export default function Marquee({ items }: Props) {
  // duplicate the list so the seamless loop has content to scroll into
  const loop = [...items, ...items];
  return (
    <div className="marquee" aria-hidden="true">
      <div className="marquee-track">
        {loop.map((label, i) => (
          <span key={i} className="marquee-item">{label}</span>
        ))}
      </div>
    </div>
  );
}
