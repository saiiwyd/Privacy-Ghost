import Link from 'next/link';
import Image from 'next/image';

export default function Footer() {
  return (
    <footer className="footer">
      <div className="container">
        <div className="footer-grid">
          <div className="footer-block">
            <div style={{ display: 'flex', alignItems: 'center', gap: 12, marginBottom: 18 }}>
              <Image src="/codesaurus-logo-clean.png" alt="" width={44} height={44} style={{ objectFit: 'contain', opacity: 0.85 }} />
              <span style={{ fontFamily: 'var(--sans)', fontSize: 14, fontWeight: 600, color: 'var(--fg)' }}>Privacy Ghost</span>
            </div>
            <p>
              A zero-knowledge privacy suite for citizens. Open source.
              Local-first. Stores nothing remotely.
            </p>
            <div style={{ display: 'flex', gap: 10, marginTop: 22 }}>
              <a className="btn btn-ghost" href="https://github.com" target="_blank" rel="noopener noreferrer">
                GitHub
              </a>
              <a className="btn btn-outline" href="mailto:hello@privacyghost.dev">
                hello@privacyghost.dev
              </a>
            </div>
          </div>

          <div className="footer-block">
            <div className="footer-block-label">Product</div>
            <ul>
              <li><Link href="/features">Features</Link></li>
              <li><Link href="/features#scan">Local Wi-Fi audit</Link></li>
              <li><Link href="/features#broker">Broker deletion</Link></li>
              <li><Link href="/features#killswitch">Kill switch</Link></li>
              <li><Link href="/pricing">Pricing</Link></li>
            </ul>
          </div>

          <div className="footer-block">
            <div className="footer-block-label">Company</div>
            <ul>
              <li><Link href="/about">About</Link></li>
              <li><Link href="/cases">Cases</Link></li>
              <li><Link href="/blog">Field Notes</Link></li>
              <li><Link href="/contact">Contact</Link></li>
              <li><Link href="/docs/trust">Trust center</Link></li>
            </ul>
          </div>

          <div className="footer-block">
            <div className="footer-block-label">Legal</div>
            <ul>
              <li><Link href="/privacy">Privacy policy</Link></li>
              <li><Link href="/terms">Terms of use</Link></li>
              <li><Link href="/refund">Refund policy</Link></li>
              <li><a href="https://github.com/privacyghost/privacy-ghost/blob/main/docs/THREAT_MODEL.md" target="_blank" rel="noopener noreferrer">Threat model</a></li>
            </ul>
          </div>
        </div>

        <div className="footer-bottom">
          <div className="footer-bottom-meta">
            <span>© {new Date().getFullYear()} Privacy Ghost</span>
            <span>·</span>
            <span>MIT licensed</span>
            <span>·</span>
            <span>v0.1 · field-tested</span>
          </div>
          <div className="footer-bottom-meta">
            <a href="https://github.com" target="_blank" rel="noopener noreferrer">GitHub</a>
            <a href="https://news.ycombinator.com" target="_blank" rel="noopener noreferrer">HN</a>
            <a href="https://bsky.app" target="_blank" rel="noopener noreferrer">Bluesky</a>
            <a href="https://mastodon.social" target="_blank" rel="noopener noreferrer">Mastodon</a>
          </div>
        </div>
      </div>
    </footer>
  );
}
