"""Celery tasks used to refresh recommendation models."""

from __future__ import annotations

from celery import Celery
from sqlalchemy import func
from sqlmodel import Session, select

from ..db import get_engine
from ..models.offer import Offer
from .recommendation import get_recommendation_service

celery_app = Celery(
    "cheapy_tasks",
    broker="redis://localhost:6379/0",
    backend="redis://localhost:6379/0",
)


@celery_app.task(name="cheapy.refresh_recommendations")
def refresh_recommendations_task() -> int:
    """Rebuild the recommendation model using the latest offers."""
    engine = get_engine()
    with Session(engine) as session:
        offer_count = session.exec(select(func.count(Offer.id))).one()
        get_recommendation_service().refresh(session)
    return int(offer_count)
