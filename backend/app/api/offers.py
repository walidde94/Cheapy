"""Offer management and recommendation endpoints."""

from __future__ import annotations

from datetime import datetime
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from sqlmodel import Session, select

from ..db import get_session
from ..models.offer import BillingLedger, Merchant, Offer, OfferCreate, OfferRead, OfferUpdate
from ..services.recommendation import Recommendation, get_recommendation_service

router = APIRouter(prefix="/offers", tags=["offers"])
SessionDep = Annotated[Session, Depends(get_session)]


@router.post("", response_model=OfferRead, status_code=status.HTTP_201_CREATED)
def create_offer(offer_in: OfferCreate, session: SessionDep) -> OfferRead:
    merchant = session.get(Merchant, offer_in.merchant_id)
    if not merchant:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail="Merchant does not exist")

    offer = Offer.from_orm(offer_in)
    offer.created_at = datetime.utcnow()
    offer.updated_at = datetime.utcnow()

    session.add(offer)
    session.commit()
    session.refresh(offer)

    get_recommendation_service().refresh(session)
    return OfferRead.from_orm(offer)


@router.put("/{offer_id}", response_model=OfferRead)
def update_offer(offer_id: int, offer_in: OfferUpdate, session: SessionDep) -> OfferRead:
    offer = session.get(Offer, offer_id)
    if not offer:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Offer not found")

    offer_data = offer_in.dict(exclude_unset=True)
    if "metadata" in offer_data and offer_data["metadata"] is None:
        offer_data["metadata"] = {}
    for key, value in offer_data.items():
        setattr(offer, key, value)
    offer.updated_at = datetime.utcnow()

    session.add(offer)
    session.commit()
    session.refresh(offer)

    get_recommendation_service().refresh(session)
    return OfferRead.from_orm(offer)


@router.get("", response_model=list[OfferRead])
def list_offers(session: SessionDep) -> list[OfferRead]:
    offers = session.exec(select(Offer)).all()
    return [OfferRead.from_orm(offer) for offer in offers]


@router.get("/recommendations", response_model=list[OfferRead])
def recommend_offers(query: str, limit: int = 10, session: SessionDep) -> list[OfferRead]:
    service = get_recommendation_service()
    recommendations: list[Recommendation] = service.recommend(session, query, limit=limit)
    return [OfferRead.from_orm(rec.offer) for rec in recommendations]


@router.get("/merchants/{merchant_id}/billing", response_model=BillingLedger)
def get_billing(merchant_id: int, session: SessionDep) -> BillingLedger:
    ledger = session.exec(select(BillingLedger).where(BillingLedger.merchant_id == merchant_id)).first()
    if not ledger:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Ledger not found")
    return ledger
