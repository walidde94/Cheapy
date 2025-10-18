"""Click tracking endpoints."""

from __future__ import annotations

from datetime import datetime
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from sqlmodel import Session, select

from ..db import get_session
from ..models.offer import BillingLedger, ClickCreate, ClickEvent, Offer

router = APIRouter(prefix="/clicks", tags=["clicks"])
SessionDep = Annotated[Session, Depends(get_session)]


@router.post("", response_model=ClickEvent, status_code=status.HTTP_201_CREATED)
def register_click(click_in: ClickCreate, session: SessionDep) -> ClickEvent:
    offer = session.get(Offer, click_in.offer_id)
    if not offer:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Offer not found")

    click_event = ClickEvent.from_orm(click_in)
    click_event.occurred_at = datetime.utcnow()

    session.add(click_event)

    ledger = session.exec(select(BillingLedger).where(BillingLedger.merchant_id == offer.merchant_id)).first()
    if not ledger:
        ledger = BillingLedger(merchant_id=offer.merchant_id, total_spend=0.0)
        session.add(ledger)
        session.flush()

    ledger.total_spend += click_event.cost_per_click
    ledger.last_updated = datetime.utcnow()

    session.add(ledger)
    session.commit()
    session.refresh(click_event)

    return click_event
