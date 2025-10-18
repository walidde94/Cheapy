"""Embeddings-based recommendation service leveraging TF-IDF semantics."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Iterable, Sequence

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import linear_kernel
from sqlmodel import Session, select

from ..models.offer import Offer


@dataclass
class Recommendation:
    offer: Offer
    score: float


@dataclass
class RecommendationService:
    """Train and serve offer recommendations using TF-IDF embeddings."""

    vectorizer: TfidfVectorizer | None = None
    offer_matrix: Any = None
    offer_ids: list[int] = field(default_factory=list)

    def refresh(self, session: Session) -> None:
        """Retrain the vectorizer from the latest offers."""
        offers: Sequence[Offer] = session.exec(select(Offer)).all()
        if not offers:
            self.vectorizer = None
            self.offer_matrix = None
            self.offer_ids = []
            return

        corpus: list[str] = []
        offer_ids: list[int] = []
        for offer in offers:
            if offer.id is None:
                continue
            corpus.append(self._build_offer_corpus_row(offer))
            offer_ids.append(offer.id)

        if not corpus:
            self.vectorizer = None
            self.offer_matrix = None
            self.offer_ids = []
            return

        vectorizer = TfidfVectorizer(stop_words="english")
        matrix = vectorizer.fit_transform(corpus)

        self.vectorizer = vectorizer
        self.offer_matrix = matrix
        self.offer_ids = offer_ids

    def recommend(self, session: Session, query: str, limit: int = 10) -> list[Recommendation]:
        """Return the top offers for the shopper query."""
        if not query:
            return []

        if not self.vectorizer or self.offer_matrix is None:
            self.refresh(session)

        if not self.vectorizer or self.offer_matrix is None:
            return []

        query_vector = self.vectorizer.transform([query])
        similarity_scores = linear_kernel(query_vector, self.offer_matrix).flatten()

        recommendations: list[Recommendation] = []
        for offer_id, score in sorted(zip(self.offer_ids, similarity_scores), key=lambda item: item[1], reverse=True)[:limit]:
            offer = session.get(Offer, offer_id)
            if offer:
                recommendations.append(Recommendation(offer=offer, score=float(score)))
        return recommendations

    @staticmethod
    def _build_offer_corpus_row(offer: Offer) -> str:
        metadata_parts: Iterable[str] = [f"{key}:{value}" for key, value in (offer.metadata or {}).items()]
        merchant_name = offer.merchant.name if offer.merchant else ""
        return " ".join(filter(None, [offer.title, offer.description or "", merchant_name, " ".join(metadata_parts)]))


def get_recommendation_service() -> RecommendationService:
    """Return a singleton-like recommendation service instance."""
    if not hasattr(get_recommendation_service, "_instance"):
        get_recommendation_service._instance = RecommendationService()  # type: ignore[attr-defined]
    return get_recommendation_service._instance  # type: ignore[attr-defined]
