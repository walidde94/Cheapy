import { useCallback, useMemo, useState } from 'react';
import useSWR from 'swr';

import OfferList from '../components/OfferList';
import SearchFilters, { Filters } from '../components/SearchFilters';
import { Offer, fetchRecommendations, trackClick } from '../lib/api';

export default function HomePage() {
  const [query, setQuery] = useState('laptop');
  const [filters, setFilters] = useState<Filters>({});

  const { data: offers, isLoading } = useSWR(['recommendations', query], () => fetchRecommendations(query));

  const filteredOffers = useMemo(() => {
    if (!offers) {
      return [] as Offer[];
    }

    return offers.filter((offer) => {
      const passesMin = filters.minPrice === undefined || offer.price >= filters.minPrice;
      const passesMax = filters.maxPrice === undefined || offer.price <= filters.maxPrice;
      const passesAvailability = !filters.availability || offer.availability === filters.availability;
      return passesMin && passesMax && passesAvailability;
    });
  }, [filters, offers]);

  const handleSearch = useCallback((nextQuery: string, nextFilters: Filters) => {
    setQuery(nextQuery);
    setFilters(nextFilters);
  }, []);

  const handleOfferClick = useCallback(
    async (offer: Offer) => {
      const cpc = typeof offer.metadata?.cpc === 'number' ? offer.metadata.cpc : 0.75;
      await trackClick(offer.id, query, cpc);
    },
    [query]
  );

  return (
    <main>
      <h1 style={{ fontSize: '2rem', marginBottom: '1.5rem' }}>Find the best deals from trusted sellers</h1>
      <SearchFilters initialQuery={query} onSearch={handleSearch} />
      {isLoading && <p>Loading recommendations...</p>}
      {!isLoading && <OfferList offers={filteredOffers} onClick={handleOfferClick} />}
    </main>
  );
}
