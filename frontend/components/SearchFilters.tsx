import { FormEvent, useState } from 'react';

export interface Filters {
  minPrice?: number;
  maxPrice?: number;
  availability?: string;
}

interface Props {
  initialQuery: string;
  onSearch: (query: string, filters: Filters) => void;
}

export default function SearchFilters({ initialQuery, onSearch }: Props) {
  const [query, setQuery] = useState(initialQuery);
  const [minPrice, setMinPrice] = useState('');
  const [maxPrice, setMaxPrice] = useState('');
  const [availability, setAvailability] = useState('');

  const handleSubmit = (event: FormEvent<HTMLFormElement>) => {
    event.preventDefault();
    onSearch(query, {
      minPrice: minPrice ? Number(minPrice) : undefined,
      maxPrice: maxPrice ? Number(maxPrice) : undefined,
      availability: availability || undefined
    });
  };

  return (
    <form onSubmit={handleSubmit} style={{ display: 'grid', gap: '1rem', marginBottom: '2rem' }}>
      <div>
        <label htmlFor="search-query">What are you shopping for?</label>
        <input
          id="search-query"
          type="text"
          value={query}
          onChange={(event) => setQuery(event.target.value)}
          placeholder="Search deals, products, categories..."
          style={{ width: '100%', padding: '0.75rem', marginTop: '0.25rem' }}
        />
      </div>
      <div style={{ display: 'flex', gap: '1rem', flexWrap: 'wrap' }}>
        <div>
          <label htmlFor="min-price">Min price</label>
          <input
            id="min-price"
            type="number"
            value={minPrice}
            onChange={(event) => setMinPrice(event.target.value)}
            style={{ width: '100%', padding: '0.5rem', marginTop: '0.25rem' }}
          />
        </div>
        <div>
          <label htmlFor="max-price">Max price</label>
          <input
            id="max-price"
            type="number"
            value={maxPrice}
            onChange={(event) => setMaxPrice(event.target.value)}
            style={{ width: '100%', padding: '0.5rem', marginTop: '0.25rem' }}
          />
        </div>
        <div>
          <label htmlFor="availability">Availability</label>
          <select
            id="availability"
            value={availability}
            onChange={(event) => setAvailability(event.target.value)}
            style={{ width: '100%', padding: '0.5rem', marginTop: '0.25rem' }}
          >
            <option value="">All</option>
            <option value="in_stock">In stock</option>
            <option value="limited">Limited</option>
            <option value="out_of_stock">Out of stock</option>
          </select>
        </div>
      </div>
      <button type="submit" style={{ padding: '0.75rem 1.5rem', background: '#2563eb', color: '#fff', border: 'none', borderRadius: '0.5rem' }}>
        Search
      </button>
    </form>
  );
}
