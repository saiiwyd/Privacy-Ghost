const BROKERS = [
  'Spotify', 'Whitepages', 'BeenVerified', 'Spokeo', 'PeopleFinder',
  'InstantCheckmate', 'TruePeopleSearch', 'Radaris', 'MyLife', 'Intelius',
  'PublicRecords', 'FastPeopleSearch', 'Pipl', 'ZabaSearch', 'PeekYou',
  'USSearch', 'Acxiom', 'Epsilon', 'Oracle', 'CoreLogic',
];

/**
 * Continuous marquee strip pinned under the hero. The broker
 * list scrolls right-to-left at a steady pace through a fixed
 * viewport — masked at both ends so items fade rather than
 * jam against the pill border.
 */
export default function BrokerTicker() {
  const loop = [...BROKERS, ...BROKERS];
  return (
    <div className="broker-ticker" aria-hidden="true">
      <span className="broker-ticker-label">Purging</span>
      <div className="broker-ticker-viewport">
        <div className="broker-ticker-track">
          {loop.map((name, i) => (
            <span key={i} className="broker-ticker-item">{name}</span>
          ))}
        </div>
      </div>
      <span className="broker-ticker-status">
        <span className="broker-ticker-dot" />
        live
      </span>
    </div>
  );
}
