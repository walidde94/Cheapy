import { useRouter } from 'next/router';
import useSWR from 'swr';

import OfferCard from '../../components/OfferCard';
import { fetchRecommendations, trackClick } from '../../lib/api';

export default function OfferDetailPage() {
  const router = useRouter();
  const offerId = Number(router.query.id);
  const query = typeof router.query.query === 'string' ? router.query.query : '';

  const { data: offers } = useSWR(query ? ['recommendations', query] : null, () => fetchRecommendations(query));
  const offer = offers?.find((item) => item.id === offerId);

  if (!offer) {
    return <main>{query ? <p>Loading offer details...</p> : <p>Offer not found.</p>}</main>;
  }

  const handleClick = async () => {
    const cpc = typeof offer.metadata?.cpc === 'number' ? offer.metadata.cpc : 0.75;
    await trackClick(offer.id, query, cpc);
    window.location.href = offer.url;
  };

  return (
    <main>
      <h1>{offer.title}</h1>
      <OfferCard offer={offer} onClick={async () => handleClick()} />
      <button onClick={handleClick} style={{ marginTop: '1rem', padding: '0.75rem 1.5rem' }}>
        Go to merchant site
      </button>
    </main>
  );
}
