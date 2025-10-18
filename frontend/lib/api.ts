import axios from 'axios';

const apiClient = axios.create({
  baseURL: process.env.NEXT_PUBLIC_API_BASE_URL || 'http://localhost:8000'
});

export interface Offer {
  id: number;
  title: string;
  description?: string;
  price: number;
  currency: string;
  availability: string;
  url: string;
  metadata: Record<string, unknown>;
  merchant_id: number;
}

export interface SearchFilters {
  minPrice?: number;
  maxPrice?: number;
  availability?: string;
}

export async function fetchRecommendations(query: string, limit = 10): Promise<Offer[]> {
  const response = await apiClient.get<Offer[]>('/offers/recommendations', { params: { query, limit } });
  return response.data;
}

export async function trackClick(offerId: number, shopperQuery: string, cpc: number): Promise<void> {
  await apiClient.post('/clicks', {
    offer_id: offerId,
    shopper_query: shopperQuery,
    cost_per_click: cpc
  });
}

export default apiClient;
