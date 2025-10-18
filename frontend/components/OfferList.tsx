import type { Offer } from '../lib/api';
import OfferCard from './OfferCard';

interface Props {
  offers: Offer[];
  onClick: (offer: Offer) => Promise<void>;
}

export default function OfferList({ offers, onClick }: Props) {
  if (!offers.length) {
    return <p>No offers match your current filters. Try broadening your search.</p>;
  }

  return (
    <section style={{ display: 'grid', gap: '1.25rem' }}>
      {offers.map((offer) => (
        <OfferCard key={offer.id} offer={offer} onClick={onClick} />
      ))}
    </section>
  );
}
