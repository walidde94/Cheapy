import Link from 'next/link';
import { MouseEvent } from 'react';

import type { Offer } from '../lib/api';

interface Props {
  offer: Offer;
  onClick: (offer: Offer) => Promise<void>;
}

export default function OfferCard({ offer, onClick }: Props) {
  const handleClick = async (event: MouseEvent<HTMLAnchorElement>) => {
    event.preventDefault();
    await onClick(offer);
    window.location.href = offer.url;
  };

  return (
    <article style={{ background: '#fff', borderRadius: '0.75rem', padding: '1.5rem', boxShadow: '0 1px 4px rgba(15, 23, 42, 0.1)' }}>
      <header style={{ marginBottom: '1rem' }}>
        <h3 style={{ margin: 0 }}>{offer.title}</h3>
        <p style={{ margin: '0.25rem 0', color: '#475569' }}>{offer.description}</p>
      </header>
      <dl style={{ display: 'grid', gridTemplateColumns: 'auto 1fr', gap: '0.25rem 0.75rem', margin: 0 }}>
        <dt>Price</dt>
        <dd style={{ margin: 0 }}>
          {offer.currency} {offer.price.toFixed(2)}
        </dd>
        <dt>Availability</dt>
        <dd style={{ margin: 0 }}>{offer.availability}</dd>
      </dl>
      <footer style={{ marginTop: '1.5rem' }}>
        <Link href={offer.url} onClick={handleClick} style={{ color: '#2563eb', fontWeight: 600 }}>
          View offer ↗
        </Link>
      </footer>
    </article>
  );
}
